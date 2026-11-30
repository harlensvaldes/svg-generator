"""Bounded, non-destructive edits of the ink mask in source pixel coordinates."""
import math

import numpy as np


def apply_mask_edits(mask, edits):
    height, width = mask.shape
    if not isinstance(edits, list) or len(edits) > 2000:
        raise ValueError('Las correcciones de tinta no son válidas.')
    point_count = 0
    for edit in edits:
        if not isinstance(edit, dict) or edit.get('mode') not in {'add', 'remove'}:
            raise ValueError('La operación de tinta no es válida.')
        size, points = edit.get('size'), edit.get('points')
        if (type(size) not in (float, int) or not math.isfinite(size) or not 1 <= size <= 256
                or not isinstance(points, list) or not points):
            raise ValueError('El pincel de tinta no es válido.')
        point_count += len(points)
        if point_count > 200000:
            raise ValueError('Hay demasiados puntos de corrección.')
        for point in points:
            if (not isinstance(point, list) or len(point) != 2
                    or any(type(v) not in (float, int) or not math.isfinite(v) for v in point)
                    or not 0 <= point[0] <= width or not 0 <= point[1] <= height):
                raise ValueError('Las coordenadas del pincel no son válidas.')
    result = mask.astype(bool, copy=True)
    for edit in edits:
        points, radius = edit['points'], edit['size'] / 2
        segments = zip(points, points[1:]) if len(points) > 1 else [(points[0], points[0])]
        for a, b in segments:
            dx, dy = b[0] - a[0], b[1] - a[1]
            length = dx * dx + dy * dy
            x0 = max(0, math.floor(min(a[0], b[0]) - radius))
            y0 = max(0, math.floor(min(a[1], b[1]) - radius))
            x1 = min(width, math.ceil(max(a[0], b[0]) + radius))
            y1 = min(height, math.ceil(max(a[1], b[1]) + radius))
            covered = False
            # Bound temporary allocations even for a long diagonal on a large image.
            for row in range(y0, y1, 64):
                stop = min(y1, row + 64)
                yy, xx = np.ogrid[row:stop, x0:x1]
                px, py = xx + .5 - a[0], yy + .5 - a[1]
                t = np.clip((px * dx + py * dy) / length, 0, 1) if length else 0
                inside = (px - t * dx) ** 2 + (py - t * dy) ** 2 <= radius * radius
                result[row:stop, x0:x1][inside] = edit['mode'] == 'add'
                covered = covered or bool(inside.any())
            if not covered:
                result[min(height - 1, math.floor(b[1])), min(width - 1, math.floor(b[0]))] = edit['mode'] == 'add'
    return result
