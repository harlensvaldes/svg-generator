"""Classify existing centerlines near an estimated exterior silhouette."""

from dataclasses import replace
from math import ceil

import numpy as np
from scipy import ndimage
from skimage.measure import block_reduce
from skimage.morphology import disk


def _coalesce_short_runs(selected, points, min_length):
    """Suppress brief classification flips without removing any geometry."""
    if len(selected) < 3:
        return selected
    positions = np.asarray(points, dtype=float)
    cumulative = np.concatenate(([0.0], np.cumsum(np.linalg.norm(np.diff(positions, axis=0), axis=1))))
    changes = np.flatnonzero(selected[1:] != selected[:-1]) + 1
    boundaries = np.concatenate(([0], changes, [len(selected)]))
    stack = []
    for first, last in zip(boundaries[:-1], boundaries[1:]):
        stack.append((int(first), int(last), bool(selected[first])))
        while len(stack) >= 3:
            left, middle, right = stack[-3:]
            length = cumulative[middle[1] - 1] - cumulative[middle[0]]
            if left[2] != right[2] or length >= min_length:
                break
            stack[-3:] = [(left[0], right[1], left[2])]
    result = np.empty_like(selected)
    for first, last, value in stack:
        result[first:last] = value
    return result


def style_outer_strokes(strokes, mask, width):
    """Change widths near the silhouette without adding traced contours.

    This is a geometric approximation; open outlines and overlapping objects
    cannot always be distinguished from internal details.
    """
    scale = max(1, ceil(max(mask.shape) / 512))
    ink = block_reduce(mask, block_size=(scale, scale), func=np.max)
    closed = ndimage.binary_closing(np.pad(ink, 3), structure=disk(2))
    silhouette = ndimage.binary_fill_holes(closed)[3:-3, 3:-3] | ink
    labels, count = ndimage.label(silhouette, structure=np.ones((3, 3)))
    if not count:
        return strokes, {"status": "undetected", "outer_segments": 0}
    sizes = np.bincount(labels.ravel())
    largest = int(sizes[1:].max())
    keep = sizes >= max(16, largest * .01)
    keep[0] = False
    silhouette = keep[labels]
    if silhouette.sum() < max(64, ink.sum() * 1.4):
        return strokes, {"status": "undetected", "outer_segments": 0}
    # Distance to exterior, in analysis pixels. Offset accounts for pixel
    # quantization and the centerline's distance from the visible ink edge.
    distance = ndimage.distance_transform_edt(np.pad(silhouette, 1))[1:-1, 1:-1]
    output, outer_segments = [], 0
    for stroke in strokes:
        xy = np.asarray(stroke.points)
        xs = np.clip((xy[:, 0] / scale).astype(int), 0, ink.shape[1] - 1)
        ys = np.clip((xy[:, 1] / scale).astype(int), 0, ink.shape[0] - 1)
        selected = silhouette[ys, xs] & (distance[ys, xs] <= 1.5 + stroke.width / (2 * scale))
        if len(selected) >= 7:
            selected = ndimage.median_filter(selected.astype(np.uint8), size=7, mode="nearest").astype(bool)
        selected = _coalesce_short_runs(selected, stroke.points, max(2.0, scale * 4.0))
        start = 0
        for index in range(1, len(selected) + 1):
            if index < len(selected) and selected[index] == selected[start]:
                continue
            # Adjacent runs share a single endpoint; no geometry is retraced.
            end = min(index, len(selected) - 1)
            part = stroke.points[start:end + 1]
            if len(part) >= 2:
                exterior = bool(selected[start])
                output.append(replace(stroke, points=part, width=width if exterior else stroke.width,
                                      closed=stroke.closed and start == 0 and end == len(selected) - 1,
                                      outer=exterior))
                outer_segments += int(exterior)
            start = index
    return output, {"status": "estimated", "outer_segments": outer_segments, "analysis_scale": scale}
