"""Bounded, repeatable geometric zones; never semantic object recognition."""
import math
from numbers import Real
import re

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.segmentation import watershed

from .color_regions import _path_for_mask

GRID_LIMIT = 320
MARKER_LIMIT = 32
SAMPLE_LIMIT = 500000
ALGORITHM_VERSION = 1


def _strokes(items, width, height):
    if not isinstance(items, list) or not 1 <= len(items) <= 50000:
        raise ValueError('No hay trazos válidos para agrupar.')
    result, ids, samples = [], set(), 0
    for item in items:
        if not isinstance(item, dict):
            raise ValueError('Los trazos de análisis no son válidos.')
        identifier, points, weight = item.get('id'), item.get('points'), item.get('width')
        if (not isinstance(identifier, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}', identifier)
                or identifier in ids or not isinstance(points, list) or not points or len(points) > 2048
                or isinstance(weight, bool) or not isinstance(weight, Real) or not math.isfinite(weight) or not 0 < weight <= 1000):
            raise ValueError('Los trazos de análisis no son válidos.')
        samples += len(points)
        if samples > SAMPLE_LIMIT:
            raise ValueError('Hay demasiadas muestras de trazos.')
        for point in points:
            if (not isinstance(point, list) or len(point) != 2
                    or any(isinstance(v, bool) or not isinstance(v, Real) or not math.isfinite(v) for v in point)
                    or not 0 <= point[0] <= width or not 0 <= point[1] <= height):
                raise ValueError('Las coordenadas de los trazos no son válidas.')
        xy = np.round(np.asarray(points, dtype=float), 4)
        length = item.get('length', float(np.linalg.norm(np.diff(xy, axis=0), axis=1).sum()))
        if isinstance(length, bool) or not isinstance(length, Real) or not math.isfinite(length) or not 0 <= length <= 100000000:
            raise ValueError('La longitud del trazo no es válida.')
        ids.add(identifier)
        result.append(dict(id=identifier, xy=xy, width=float(weight), length=float(length), closed=item.get('closed') is True))
    return sorted(result, key=lambda s: s['id'])


def _partition(ink, rgb):
    padded = np.pad(ink, 3)
    closed = ndi.binary_closing(padded, structure=np.ones((3, 3), bool), iterations=2)
    foreground = ndi.binary_fill_holes(closed)[3:-3, 3:-3] | ink
    distance = ndi.distance_transform_edt(np.pad(foreground, 1))[1:-1, 1:-1]
    smooth = ndi.gaussian_filter(distance, .8)
    separation = max(4, round(math.hypot(*ink.shape) * .055))
    peaks = (smooth == ndi.maximum_filter(smooth, size=separation * 2 + 1)) & foreground
    peaks &= smooth >= max(.8, float(smooth.max()) * .16)
    plateaus, _ = ndi.label(peaks, structure=np.ones((3, 3), bool))
    candidates = []
    for plateau, bounds in enumerate(ndi.find_objects(plateaus), 1):
        if bounds is None:
            continue
        yy, xx = np.nonzero(plateaus[bounds] == plateau)
        yy, xx = yy + bounds[0].start, xx + bounds[1].start
        center = (float(yy.mean()), float(xx.mean()))
        chosen = min(zip(yy, xx), key=lambda p: ((p[0]-center[0])**2+(p[1]-center[1])**2, int(p[0]), int(p[1])))
        candidates.append((float(smooth[chosen]), int(chosen[0]), int(chosen[1])))
    components, _ = ndi.label(foreground, structure=np.ones((3, 3), bool))
    sizes = np.bincount(components.ravel())
    represented = {int(components[y, x]) for _, y, x in candidates}
    # Large ink-bounded interiors add useful seeds inside broad silhouettes
    # (wheels/windows, head/torso); narrow slits and tiny circles do not.
    interiors, _ = ndi.label(foreground & ~ndi.binary_dilation(ink), structure=np.ones((3, 3), bool))
    interior_sizes = np.bincount(interiors.ravel())
    for interior in range(1, len(interior_sizes)):
        if interior_sizes[interior] < max(24, int(foreground.sum() * .018)):
            continue
        region = interiors == interior
        local_distance = ndi.distance_transform_edt(region)
        y, x = np.unravel_index(int(local_distance.argmax()), ink.shape)
        candidates.append((float(smooth[y, x]), int(y), int(x)))
    for component in range(1, len(sizes)):
        if sizes[component] < max(8, int(foreground.sum() * .003)) or component in represented:
            continue
        values = np.where(components == component, smooth, -1)
        y, x = np.unravel_index(int(values.argmax()), values.shape)
        candidates.append((float(values[y, x]), int(y), int(x)))
    if not candidates:
        y, x = np.unravel_index(int(smooth.argmax()), smooth.shape)
        candidates = [(float(smooth[y, x]), int(y), int(x))]
    selected = []
    for score, y, x in sorted(candidates, key=lambda p: (-p[0], p[1], p[2])):
        if all(math.hypot(y-p[0], x-p[1]) >= separation * .75 or components[y, x] != components[p] for p in selected):
            selected.append((y, x))
        if len(selected) >= MARKER_LIMIT:
            break
    markers = np.zeros(ink.shape, np.int32)
    for index, (y, x) in enumerate(sorted(selected), 1):
        markers[y, x] = index
    gradient = np.sqrt(sum(ndi.sobel(rgb[..., c].astype(float), axis=axis)**2 for c in range(3) for axis in (0, 1)))
    gradient /= max(1., float(gradient.max()))
    elevation = -smooth + ink * max(1., float(smooth.max()) * .8) + gradient * float(smooth.max()) * .2
    labels = watershed(elevation, markers, mask=foreground)
    missing = foreground & (labels == 0)
    if missing.any():
        nearest = ndi.distance_transform_edt(labels == 0, return_distances=False, return_indices=True)
        labels[missing] = labels[nearest[0][missing], nearest[1][missing]]
    # Merge tiny basins using shared boundary, color support, distance and ID.
    minimum = max(12, int(foreground.sum() * .0075))
    for label in sorted(np.unique(labels[labels > 0]), key=lambda n: (int((labels == n).sum()), int(n))):
        region = labels == label
        if not region.any() or region.sum() >= minimum:
            continue
        neighbors, counts = np.unique(labels[ndi.binary_dilation(region) & ~region], return_counts=True)
        touches = {int(n): int(c) for n, c in zip(neighbors, counts) if n > 0}
        others = [int(n) for n in np.unique(labels) if n > 0 and n != label]
        if not others:
            continue
        y, x = np.nonzero(region)
        center, color = np.array([y.mean(), x.mean()]), rgb[region].mean(axis=0)
        def score(other):
            other_region = labels == other
            yy, xx = np.nonzero(other_region)
            return (-touches.get(other, 0), float(np.linalg.norm(color-rgb[other_region].mean(axis=0))),
                    float(np.linalg.norm(center-[yy.mean(), xx.mean()])), other)
        labels[region] = min(others, key=score)
    return labels, foreground, distance


def analyze_zones(rgb, ink_mask, strokes):
    if (not isinstance(rgb, np.ndarray) or rgb.ndim != 3 or rgb.shape[2] != 3
            or not isinstance(ink_mask, np.ndarray) or ink_mask.ndim != 2 or rgb.shape[:2] != ink_mask.shape
            or not 1 <= ink_mask.size <= 16000000 or not ink_mask.any()):
        raise ValueError('La imagen y la máscara no coinciden o no contienen tinta.')
    height, width = ink_mask.shape
    items = _strokes(strokes, width, height)
    factor = min(1., GRID_LIMIT / max(width, height))
    gw, gh = max(1, round(width * factor)), max(1, round(height * factor))
    ink = np.array(Image.fromarray(ink_mask.astype(np.uint8)*255).resize((gw, gh), Image.Resampling.BOX)) > 0
    colors = np.array(Image.fromarray(rgb.astype(np.uint8)).resize((gw, gh), Image.Resampling.BOX))
    labels, foreground, distance = _partition(ink, colors)
    nearest = ndi.distance_transform_edt(labels == 0, return_distances=False, return_indices=True)
    all_points = np.concatenate([s['xy'] for s in items])
    diagonal = max(1., float(np.linalg.norm(np.ptp(all_points, axis=0))))
    median_width = float(np.median([s['width'] for s in items]))
    assignments, used = {}, set()
    raw = {}
    for item in items:
        xy = item['xy']
        # Weight segment midpoints by arclength, not the supplied vertex count.
        # Browser samples native curves at uniform <=2px intervals (bounded).
        weights = np.linalg.norm(np.diff(xy, axis=0), axis=1)
        if weights.size and weights.sum() > 0:
            xy = (xy[:-1] + xy[1:]) * .5
        else:
            xy, weights = xy[:1], np.ones(1)
        x = np.clip((xy[:, 0]*gw/width).astype(int), 0, gw-1)
        y = np.clip((xy[:, 1]*gh/height).astype(int), 0, gh-1)
        samples = labels[y, x].copy()
        missing = samples == 0
        samples[missing] = labels[nearest[0, y[missing], x[missing]], nearest[1, y[missing], x[missing]]]
        winner = int(np.bincount(samples, weights=weights).argmax())
        exterior = float(np.average(distance[y, x] <= max(2.5, item['width'] * factor), weights=weights)) >= .6
        micro = item['length'] < max(2., diagonal * .006) and item['width'] < median_width * .65
        main = exterior or (item['width'] >= median_width * 1.25 and item['length'] >= diagonal * .015) or (item['closed'] and item['length'] >= diagonal * .04)
        raw[item['id']] = (winner, 'micro' if micro else 'main' if main else 'detail', exterior)
        used.add(winner)
    def spatial(label):
        y, x = np.nonzero(labels == label)
        return int(y.min()), int(x.min()), float(y.mean()), float(x.mean()), label
    zones = []
    mapping = {}
    for index, label in enumerate(sorted(used, key=spatial), 1):
        identifier = f'zone-{index:03d}'
        mapping[label] = identifier
        region = labels == label
        y, x = np.nonzero(region)
        zones.append(dict(id=identifier, name=f'Zona {index}', path=_path_for_mask(region),
                          bounds=[float(x.min()*width/gw), float(y.min()*height/gh),
                                  float((x.max()+1)*width/gw), float((y.max()+1)*height/gh)]))
    for identifier, (label, role, exterior) in raw.items():
        assignments[identifier] = dict(zone=mapping[label], **{'pass': role}, exterior=exterior)
    return dict(version=ALGORITHM_VERSION, grid=dict(width=gw, height=gh), zones=zones, assignments=assignments,
                metrics=dict(zones=len(zones), strokes=len(items), micro=sum(v['pass']=='micro' for v in assignments.values()),
                             exterior=sum(v['exterior'] for v in assignments.values())))
