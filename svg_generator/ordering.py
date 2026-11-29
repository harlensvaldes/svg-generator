"""Deterministic pen travel reduction; drawing geometry is retained."""

from dataclasses import replace
from math import dist

import numpy as np
from scipy.spatial import cKDTree


def _raster_key(stroke):
    return (min(p[1] for p in stroke.points), min(p[0] for p in stroke.points), stroke.start)


def pen_up_distance(strokes):
    return sum(dist(a.end, b.start) for a, b in zip(strokes, strokes[1:]))


def order_strokes(strokes, progress=None):
    baseline = sorted(strokes, key=_raster_key)
    baseline_distance = pen_up_distance(baseline)
    if not baseline:
        return [], 0.0
    endpoints = [p for stroke in baseline for p in (stroke.start, stroke.end)]
    # Different starting edges can avoid leaving an isolated region until the
    # very end, while every subsequent choice still uses the nearest endpoint.
    origins = list(dict.fromkeys(min(endpoints, key=key) for key in (
        lambda p: (p[1], p[0]), lambda p: (p[1], -p[0]),
        lambda p: (-p[1], p[0]), lambda p: (-p[1], -p[0]),
        lambda p: (p[0], p[1]), lambda p: (-p[0], p[1]),
    )))
    # For moderate drawings, also try starts distributed through the figure.
    # Bound extra searches on fragmented images, where each pass is expensive.
    if len(baseline) <= 1000:
        vertical = sorted(endpoints, key=lambda p: (p[1], p[0]))
        origins = list(dict.fromkeys(origins + [vertical[round((len(vertical) - 1) * q)]
                                              for q in (0.2, 0.4, 0.6, 0.8)]))
    candidates = [_nearest_order(baseline, origin, progress) for origin in origins]

    def score(candidate):
        jumps = [dist(a.end, b.start) for a, b in zip(candidate, candidate[1:])]
        return (max(jumps, default=0.0), sum(jumps))

    return min(candidates, key=score), baseline_distance


def order_standing_strokes(strokes, progress=None):
    """Order approximate vertical zones; this does not detect anatomy."""
    baseline = sorted(strokes, key=_raster_key)
    if not baseline:
        return [], 0.0
    low = min(p[1] for stroke in baseline for p in stroke.points)
    high = max(p[1] for stroke in baseline for p in stroke.points)
    height = max(high - low, 1e-9)
    groups = [[], [], []]
    for stroke in baseline:
        # The average of a stroke's bounding box avoids weighting densely
        # sampled portions more than the rest of the path.
        center = (min(p[1] for p in stroke.points) + max(p[1] for p in stroke.points)) / 2
        relative = (center - low) / height
        groups[0 if relative < .30 else 1 if relative < .68 else 2].append(stroke)
    ordered = []
    for group in groups:
        if not group:
            continue
        if not ordered:
            segment, _ = order_strokes(group, progress)
        else:
            segment = _nearest_order(group, ordered[-1].end, progress)
        ordered.extend(segment)
    return ordered, pen_up_distance(baseline)


def order_width_strokes(strokes, progress=None):
    """Draw substantial strokes by source width before short details."""
    if not strokes:
        return [], 0.0
    xs = [p[0] for s in strokes for p in s.points]
    ys = [p[1] for s in strokes for p in s.points]
    diagonal = dist((min(xs), min(ys)), (max(xs), max(ys)))
    main, details = [], []
    for stroke in strokes:
        width = stroke.source_width if stroke.source_width is not None else stroke.width
        # Short junction fragments and specks may be wide; defer them without
        # deleting them. Both terms scale with the drawing's own geometry.
        (details if stroke.length < max(diagonal * 0.015, width * 2.5) else main).append(stroke)
    if not main:
        return order_strokes(strokes, progress)
    widths = [s.source_width if s.source_width is not None else s.width for s in main]
    low, high = min(widths), max(widths)
    groups = [[], [], []]
    variation = high - low > max(0.5, float(np.median(widths)) * 0.15)
    for stroke, width in zip(main, widths):
        band = min(2, int(3 * (width - low) / (high - low))) if variation else 0
        groups[2 - band].append(stroke)
    groups.append(details)
    ordered = []
    for group in groups:
        if not group:
            continue
        if not ordered:
            segment, _ = order_strokes(group, progress)
        else:
            segment = _nearest_order(sorted(group, key=_raster_key), ordered[-1].end, progress)
        ordered.extend(segment)
    return ordered, pen_up_distance(sorted(strokes, key=_raster_key))


def _nearest_order(baseline, origin, progress=None):
    # Index every possible start of a closed ring and both ends of open paths.
    # Retired entries are ignored and the index is rebuilt as they accumulate.
    points, entries = [], []
    for original_index, stroke in enumerate(baseline):
        if stroke.closed:
            for index, point in enumerate(stroke.points[:-1]):
                points.append(point)
                entries.append((original_index, index, False))
        else:
            points.extend((stroke.start, stroke.end))
            entries.extend(((original_index, 0, False), (original_index, 0, True)))
    points = np.asarray(points, dtype=float)
    active = np.ones(len(baseline), dtype=bool)
    point_counts = np.bincount([entry[0] for entry in entries], minlength=len(baseline))
    retired = 0
    indices = np.arange(len(points))
    tree = cKDTree(points)
    ordered = []
    current = origin
    remaining = len(baseline)
    while remaining:
        if progress and len(ordered) % 128 == 0:
            progress()
        k = 1
        while True:
            distances, local = tree.query(current, k=k)
            local = np.atleast_1d(local)
            live = [int(indices[i]) for i in local if active[entries[int(indices[i])][0]]]
            if live:
                nearest = min(dist(current, points[i]) for i in live)
                # Include equal-distance candidates for the original stable tie break.
                local = tree.query_ball_point(current, np.nextafter(nearest, np.inf))
                live = [int(indices[i]) for i in local if active[entries[int(indices[i])][0]]]
                break
            k = min(len(indices), k * 2)
        def choice(i):
            original_index, index, reverse = entries[i]
            stroke = baseline[original_index]
            # Closed paths chose equal points by coordinate, then point index.
            ring_tie = tuple(points[i]) if stroke.closed else ()
            return (dist(current, points[i]), original_index, ring_tie, index, reverse)
        chosen = min(live, key=choice)
        original_index, index, reverse = entries[chosen]
        stroke = baseline[original_index]
        active[original_index] = False
        remaining -= 1
        retired += point_counts[original_index]
        if stroke.closed and index:
            ring = stroke.points[:-1]
            rotated = ring[index:] + ring[:index]
            stroke = replace(stroke, points=rotated + (rotated[0],))
        elif reverse:
            stroke = replace(stroke, points=tuple(reversed(stroke.points)))
        ordered.append(stroke)
        current = stroke.end
        if remaining and retired > len(indices) // 2:
            indices = np.array([i for i in indices if active[entries[i][0]]], dtype=int)
            tree = cKDTree(points[indices])
            retired = 0
    return ordered
