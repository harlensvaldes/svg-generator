"""Polyline reduction and bounded, interpolating SVG curves."""

from math import dist, hypot

import numpy as np


def _reduced_indices(points, tolerance):
    keep = {0, len(points) - 1}
    pending = [(0, len(points) - 1)]
    array = np.asarray(points, dtype=float)
    while pending:
        first, last = pending.pop()
        if last - first < 2:
            continue
        a, b = array[first], array[last]
        delta = b - a
        square = float(delta @ delta)
        middle = array[first + 1:last]
        if square:
            factors = np.clip((middle - a) @ delta / square, 0, 1)
            errors = np.linalg.norm(middle - (a + factors[:, None] * delta), axis=1)
        else:
            errors = np.linalg.norm(middle - a, axis=1)
        pivot = int(np.argmax(errors))
        if errors[pivot] > tolerance:
            split = first + 1 + pivot
            keep.add(split)
            pending.extend(((first, split), (split, last)))
    if len(points) > 3 and points[0] == points[-1]:
        distinct = {tuple(array[i]) for i in keep}
        if len(distinct) < 3:
            first = array[0]
            opposite = int(np.argmax(np.linalg.norm(array - first, axis=1)))
            delta = array[opposite] - first
            perpendicular = np.abs((array[:, 0] - first[0]) * delta[1] - (array[:, 1] - first[1]) * delta[0])
            third = int(np.argmax(perpendicular))
            keep.update((opposite, third))
    return sorted(keep)


def _unit(delta):
    length = hypot(*delta)
    return (delta[0] / length, delta[1] / length) if length else (0.0, 0.0)


def _distance_to_polyline(point, vertices):
    best = float("inf")
    for a, b in zip(vertices, vertices[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        square = dx * dx + dy * dy
        t = max(0, min(1, ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / square)) if square else 0
        best = min(best, hypot(point[0] - a[0] - t * dx, point[1] - a[1] - t * dy))
    return best


def number(value):
    if value and abs(value) < 0.001:
        return f"{float(value):.9g}"
    rounded = round(float(value), 3)
    return f"{rounded:.3f}".rstrip("0").rstrip(".") if rounded else "0"


def _pair(point):
    return f"{number(point[0])} {number(point[1])}"


def path_data(points, tolerance, bounds=None):
    indices = _reduced_indices(points, tolerance)
    vertices = [points[index] for index in indices]
    closed = len(vertices) > 3 and vertices[0] == vertices[-1]
    tangents = []
    for index, point in enumerate(vertices):
        previous = vertices[index - 1] if index else (vertices[-2] if closed else point)
        following = vertices[index + 1] if index + 1 < len(vertices) else (vertices[1] if closed else point)
        incoming = _unit((point[0] - previous[0], point[1] - previous[1]))
        outgoing = _unit((following[0] - point[0], following[1] - point[1]))
        if incoming == (0, 0):
            tangent = outgoing
        elif outgoing == (0, 0):
            tangent = incoming
        elif sum(a * b for a, b in zip(incoming, outgoing)) < 0.25:
            tangent = (0.0, 0.0)
        else:
            tangent = _unit((incoming[0] + outgoing[0], incoming[1] + outgoing[1]))
        tangents.append(tangent)
    commands = [f"M {_pair(vertices[0])}"]
    for index, (a, b) in enumerate(zip(vertices, vertices[1:])):
        length = dist(a, b)
        c1 = tuple(a[k] + tangents[index][k] * length / 3 for k in (0, 1))
        c2 = tuple(b[k] - tangents[index + 1][k] * length / 3 for k in (0, 1))
        original = points[indices[index]:indices[index + 1] + 1]
        use_curve = tolerance > 0 and len(original) > 2
        if bounds is not None:
            left, top, right, bottom = bounds
            use_curve = use_curve and all(left <= p[0] <= right and top <= p[1] <= bottom for p in (c1, c2))
        if use_curve:
            for t in (0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875):
                s = 1 - t
                sample = tuple(s**3 * a[k] + 3*s*s*t*c1[k] + 3*s*t*t*c2[k] + t**3*b[k] for k in (0, 1))
                if _distance_to_polyline(sample, original) > tolerance:
                    use_curve = False
                    break
        if use_curve:
            commands.append(f"C {_pair(c1)} {_pair(c2)} {_pair(b)}")
        else:
            commands.append(f"L {_pair(b)}")
    return " ".join(commands)
