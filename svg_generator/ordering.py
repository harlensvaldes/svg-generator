"""Deterministic pen travel reduction; drawing geometry is retained."""

from dataclasses import replace
from math import dist


def _raster_key(stroke):
    return (min(p[1] for p in stroke.points), min(p[0] for p in stroke.points), stroke.start)


def pen_up_distance(strokes):
    return sum(dist(a.end, b.start) for a, b in zip(strokes, strokes[1:]))


def order_strokes(strokes):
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
    candidates = [_nearest_order(baseline, origin) for origin in origins]

    def score(candidate):
        jumps = [dist(a.end, b.start) for a, b in zip(candidate, candidate[1:])]
        return (max(jumps, default=0.0), sum(jumps))

    return min(candidates, key=score), baseline_distance


def _nearest_order(baseline, origin):
    remaining = list(enumerate(baseline))
    ordered = []
    current = origin
    while remaining:
        choices = []
        for slot, (original_index, stroke) in enumerate(remaining):
            if stroke.closed:
                ring = stroke.points[:-1]
                index = min(range(len(ring)), key=lambda i: (dist(current, ring[i]), ring[i], i))
                choices.append((dist(current, ring[index]), original_index, index, slot, False))
            else:
                choices.append((dist(current, stroke.start), original_index, 0, slot, False))
                choices.append((dist(current, stroke.end), original_index, 0, slot, True))
        _, _, index, slot, reverse = min(choices)
        _, stroke = remaining.pop(slot)
        if stroke.closed and index:
            ring = stroke.points[:-1]
            rotated = ring[index:] + ring[:index]
            stroke = replace(stroke, points=rotated + (rotated[0],))
        elif reverse:
            stroke = replace(stroke, points=tuple(reversed(stroke.points)))
        ordered.append(stroke)
        current = stroke.end
    return ordered
