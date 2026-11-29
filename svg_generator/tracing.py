"""Topology-preserving skeleton graphs and locally estimated stroke widths."""

from collections import defaultdict
from math import dist

import numpy as np
from scipy.ndimage import binary_fill_holes, binary_opening, binary_propagation, distance_transform_edt, map_coordinates, median_filter
from skimage.morphology import disk, skeletonize

from .models import Stroke


def suppress_dark_fill_texture(prepared):
    """Suppress broad neutral dark-gray fills while retaining darker ink.

    This is optional: interior marks may be intentional, and the gray-fill
    estimate cannot distinguish them from texture with certainty.
    """
    radius = max(3, min(12, round(min(prepared.mask.shape) * 0.0075)))
    neutral = np.ptp(prepared.rgb, axis=2) < 35
    dark_gray = (prepared.gray >= 18) & (prepared.gray < 95) & neutral & (prepared.alpha > 0)
    seeds = binary_opening(dark_gray, structure=disk(radius))
    fill = binary_propagation(seeds, mask=dark_gray)
    filtered = prepared.mask & ~fill
    return filtered, int(np.count_nonzero(prepared.mask & fill))


def _graph(mask):
    skeleton = skeletonize(np.pad(mask, 1))[1:-1, 1:-1]
    pixels = set(zip(*np.nonzero(skeleton)))
    links = {p: set() for p in pixels}
    for y, x in pixels:
        for dy, dx in ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)):
            q = (y + dy, x + dx)
            if q not in pixels:
                continue
            if dy and dx and ((y, x + dx) in pixels or (y + dy, x) in pixels):
                continue
            links[(y, x)].add(q)
    return links


def _chains(links):
    used = set()
    paths = []

    def edge(a, b):
        return (a, b) if a < b else (b, a)

    def walk(a, b):
        path = [a, b]
        used.add(edge(a, b))
        while len(links[b]) == 2:
            nxt = next(p for p in links[b] if p != a)
            if edge(b, nxt) in used:
                break
            used.add(edge(b, nxt))
            path.append(nxt)
            a, b = b, nxt
        paths.append(path)

    for start in sorted(links):
        if not links[start]:
            paths.append([start])
        elif len(links[start]) != 2:
            for nxt in sorted(links[start]):
                if edge(start, nxt) not in used:
                    walk(start, nxt)
    for start in sorted(links):
        for nxt in sorted(links[start]):
            if edge(start, nxt) not in used:
                walk(start, nxt)
    return paths


def _collapse_junctions(links, mask):
    branches = {point for point, neighbors in links.items() if len(neighbors) > 2}
    seen = set()
    for seed in sorted(branches):
        if seed in seen:
            continue
        group, pending = set(), [seed]
        while pending:
            point = pending.pop()
            if point in group:
                continue
            group.add(point)
            pending.extend((links[point] & branches) - group)
        seen.update(group)
        if len(group) < 2:
            continue
        ys, xs = zip(*group)
        # Do not collapse a junction region surrounding an intentional hole.
        if not np.all(mask[min(ys):max(ys) + 1, min(xs):max(xs) + 1]):
            continue
        center = (sum(ys) / len(ys), sum(xs) / len(xs))
        representative = min(group, key=lambda p: (dist(p, center), p))
        outside = set().union(*(links[p] for p in group)) - group
        for point in outside:
            links[point].difference_update(group)
            links[point].add(representative)
        for point in group - {representative}:
            del links[point]
        links[representative] = outside
    return links


def _prune_spurs(links, distances):
    # Only remove a terminal branch contained within the junction's ink radius.
    # Isolated dots and separate components never meet this condition.
    for _ in range(3):
        remove = set()
        for path in _chains(links):
            if len(path) < 2:
                continue
            if len(links[path[-1]]) == 1:
                path = list(reversed(path))
            if len(links[path[0]]) != 1 or len(links[path[-1]]) < 3:
                continue
            length = sum(dist(a, b) for a, b in zip(path, path[1:]))
            if length <= min(3.5, float(distances[path[-1]]) + 0.75):
                remove.update(path[:-1])
        if not remove:
            break
        for point in remove:
            for neighbor in links[point]:
                if neighbor not in remove:
                    links[neighbor].discard(point)
        for point in remove:
            del links[point]
    return links


def _join_continuations(chains):
    endpoints = defaultdict(list)
    for index, path in enumerate(chains):
        if len(path) > 1 and path[0] != path[-1]:
            endpoints[path[0]].append((index, 0))
            endpoints[path[-1]].append((index, 1))
    pairs = {}
    for node, ends in endpoints.items():
        if len(ends) < 2:
            continue
        directions = {}
        for index, side in ends:
            path = chains[index] if side == 0 else list(reversed(chains[index]))
            other = path[min(5, len(path) - 1)]
            delta = np.asarray(other, dtype=float) - node
            norm = np.linalg.norm(delta)
            directions[(index, side)] = delta / norm if norm else np.zeros(2)
        candidates = []
        for i, left in enumerate(ends):
            for right in ends[i + 1:]:
                alignment = float(directions[left] @ directions[right])
                if alignment < -0.72 and left[0] != right[0]:
                    candidates.append((alignment, left, right))
        for _, left, right in sorted(candidates):
            if left not in pairs and right not in pairs:
                pairs[left], pairs[right] = right, left

    visited = set()
    joined = []
    starts = [(i, side) for i, path in enumerate(chains) for side in (0, 1)
              if (i, side) not in pairs and len(path) > 1]
    starts += [(i, 0) for i in range(len(chains))]
    for index, side in starts:
        if index in visited:
            continue
        result = []
        while index not in visited:
            visited.add(index)
            part = chains[index] if side == 0 else list(reversed(chains[index]))
            result.extend(part if not result else part[1:])
            following = pairs.get((index, 1 - side))
            if following is None:
                break
            index, side = following
        joined.append(result)
    return joined


def _widths(points, distances, strength, hole_distances=None):
    positions = np.asarray(points, dtype=float)
    count = len(points)
    fallback = np.array([max(1, 2 * distances[int(y - 0.5), int(x - 0.5)] - 1) for x, y in points])
    if count < 2:
        return fallback, points
    before = positions[np.maximum(0, np.arange(count) - 4)]
    after = positions[np.minimum(count - 1, np.arange(count) + 4)]
    if count > 8 and points[0] == points[-1]:
        before = positions[(np.arange(count) - 4) % (count - 1)]
        after = positions[(np.arange(count) + 4) % (count - 1)]
    tangent = after - before
    lengths = np.linalg.norm(tangent, axis=1)
    normal = np.column_stack((-tangent[:, 1], tangent[:, 0])) / np.maximum(lengths[:, None], 1e-9)
    result = np.empty(count)
    offsets = np.zeros(count)
    # Bounded chunks avoid allocating a path-length by image-width array.
    for start in range(0, count, 256):
        stop = min(start + 256, count)
        radius = float(np.max(fallback[start:stop])) + 3
        samples = np.arange(0, radius + 0.25, 0.25)
        sides = []
        found_sides = []
        for sign in (-1, 1):
            coords = positions[start:stop, None, :] - 0.5 + sign * normal[start:stop, None, :] * samples[None, :, None]
            values = map_coordinates(strength, [coords[..., 1], coords[..., 0]], order=1, mode="constant", cval=0)
            below = values < 0.5
            first = np.argmax(below, axis=1)
            found = np.any(below, axis=1)
            last = np.maximum(first - 1, 0)
            rows = np.arange(stop - start)
            previous, current = values[rows, last], values[rows, first]
            fraction = np.clip((previous - 0.5) / np.maximum(previous - current, 1e-9), 0, 1)
            sides.append(np.where(found, samples[last] + 0.25 * fraction, fallback[start:stop] / 2))
            found_sides.append(found)
        measured = sides[0] + sides[1]
        result[start:stop] = np.where(lengths[start:stop] > 0, measured, fallback[start:stop])
        offsets[start:stop] = np.where(found_sides[0] & found_sides[1], (sides[1] - sides[0]) / 2, 0)
    result = np.clip(result, 1, np.maximum(1, fallback * 1.6 + 1))
    result = median_filter(result, size=min(5, count if count % 2 else max(1, count - 1)), mode="nearest")
    offsets = np.clip(offsets, -1.5, 1.5)
    centers = positions + normal * offsets[:, None]
    local_radius = map_coordinates(distances, [centers[:, 1] - 0.5, centers[:, 0] - 0.5], order=1, mode="constant", cval=0)
    # A normal can cross a neighboring stroke at a junction. Inscribed radii
    # prevent that measurement from painting over nearby intentional holes.
    arc = np.concatenate(([0.0], np.cumsum(np.linalg.norm(np.diff(positions, axis=0), axis=1))))
    interior = (arc > np.maximum(4, result * 1.5)) & (arc[-1] - arc > np.maximum(4, result * 1.5))
    if points[0] == points[-1]:
        interior[:] = True
    result = np.where(interior, np.minimum(result, np.maximum(1, 2 * local_radius)), result)
    if hole_distances is not None:
        hole_radius = map_coordinates(hole_distances, [centers[:, 1] - 0.5, centers[:, 0] - 0.5], order=1, mode="constant", cval=0)
        result = np.minimum(result, np.maximum(1, 2 * hole_radius))
    result = median_filter(result, size=min(5, count if count % 2 else max(1, count - 1)), mode="nearest")
    return result, tuple(map(tuple, centers))


def extract_strokes(prepared, options):
    mask = prepared.mask
    distances = distance_transform_edt(np.pad(mask, 1))[1:-1, 1:-1]
    holes = binary_fill_holes(mask) & ~mask
    hole_distances = distance_transform_edt(~holes) if np.any(holes) else None
    strength = np.clip((255 - prepared.gray) / max(1, 255 - prepared.ink_luminance), 0, 1)
    strokes = []
    links = _prune_spurs(_collapse_junctions(_graph(mask), mask), distances)
    for chain in _join_continuations(_chains(links)):
        points = tuple((float(x) + 0.5, float(y) + 0.5) for y, x in chain)
        if len(points) == 1:
            x, y = points[0]
            detected = max(1, float(2 * distances[chain[0]] - 1))
            width = options.stroke_width or detected
            strokes.append(Stroke(((x - 0.025, y), (x + 0.025, y)), width, prepared.color,
                                  source_width=detected if options.stroke_order == "width" else None))
            continue
        widths, points = _widths(points, distances, strength, hole_distances)
        if options.stroke_width is not None:
            strokes.append(Stroke(points, options.stroke_width, prepared.color, points[0] == points[-1],
                                  source_width=float(np.median(widths)) if options.stroke_order == "width" else None))
            continue
        start = 0
        anchor = float(np.median(widths[:min(15, len(widths))]))
        travel = 0.0
        cuts = []
        low, high = np.percentile(widths, (10, 90))
        # Quantization at diagonal edges and butt caps is not a sustained
        # change of pen width. Only segment a genuinely varying profile.
        varying = high - low > max(1.5, float(np.median(widths)) * 0.4)
        if varying:
            for index in range(1, len(points) - 1):
                travel += dist(points[index - 1], points[index])
                candidate = float(np.median(widths[index:min(index + 5, len(widths))]))
                if (abs(candidate - anchor) > max(0.9, anchor * 0.28)
                        and travel >= 4 and index >= 4 and len(points) - index >= 5):
                    cuts.append(index)
                    start, travel = index, 0.0
                    anchor = candidate
        hole_caps = None
        if hole_distances is not None:
            coords = np.asarray(points)
            hole_caps = np.maximum(1, 2 * map_coordinates(hole_distances, [coords[:, 1] - 0.5, coords[:, 0] - 0.5], order=1, mode="constant", cval=0) - 0.5)
        boundaries = [0] + cuts + [len(points) - 1]
        for first, last in zip(boundaries, boundaries[1:]):
            part = points[first:last + 1]
            width = float(np.median(widths[first:last + 1]))
            if hole_caps is not None:
                width = min(width, float(np.percentile(hole_caps[first:last + 1], 25)))
            strokes.append(Stroke(part, max(1, width), prepared.color, part[0] == part[-1]))
    return strokes
