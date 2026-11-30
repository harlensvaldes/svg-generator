"""Deterministic regions and immutable pixel permissions for flat color transfer."""
from dataclasses import dataclass
import hashlib
import heapq
import json
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from .image import decode_rgba, magenta_ink_mask

MAX_BYTES = 12 * 1024 * 1024
MAX_PIXELS = 4_000_000
MAX_REGIONS = 65_535
STRUCTURE = ndimage.generate_binary_structure(2, 1)


@dataclass(frozen=True)
class RegionOptions:
    barriers: tuple = ()


@dataclass(frozen=True)
class FlatRegion:
    id: str
    area: int
    bbox: tuple
    anchor: tuple
    tiny: bool


@dataclass(frozen=True)
class RegionMap:
    source_rgba: np.ndarray
    labels: np.ndarray
    protected: np.ndarray
    editable: np.ndarray
    regions: tuple
    source_sha256: str
    segmentation_hash: str
    ineffective_barriers: bool = False


def _interior_labels(background):
    labels, _ = ndimage.label(background, structure=STRUCTURE)
    edge = np.unique(np.concatenate((labels[0], labels[-1], labels[:, 0], labels[:, -1])))
    labels[np.isin(labels, edge)] = 0
    return labels


def _barrier_mask(barriers, width, height):
    if not isinstance(barriers, (tuple, list)) or len(barriers) > 4096:
        raise ValueError('Invalid barriers')
    image = Image.new('1', (width, height)); draw = ImageDraw.Draw(image); normalized = []; count = 0
    for line in barriers:
        if not isinstance(line, (tuple, list)) or not 2 <= len(line) <= 2048:
            raise ValueError('Invalid barrier')
        count += len(line)
        if count > 100_000: raise ValueError('Too many barrier points')
        points = []
        for point in line:
            if not isinstance(point, (tuple, list)) or len(point) != 2 or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in point):
                raise ValueError('Invalid barrier point')
            x, y = point
            if not 0 <= x < width or not 0 <= y < height: raise ValueError('Barrier outside image')
            points.append((round(x), round(y)))
        normalized.append(points); draw.line(points, fill=1, width=1)
    return np.asarray(image, dtype=bool), normalized


def _fill_barriers(labels, fillable):
    height, width = labels.shape; distance = np.full(labels.shape, np.iinfo(np.int32).max, dtype=np.int32); queue = []
    ys, xs = np.nonzero(fillable); seeds = []
    for y, x in zip(ys.tolist(), xs.tolist()):
        neighbors = [int(labels[ny, nx]) for ny, nx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)) if 0 <= ny < height and 0 <= nx < width and labels[ny,nx] > 0]
        if neighbors:
            seeds.append((min(neighbors), y, x))
    for label, y, x in seeds:
        labels[y,x] = label; distance[y,x] = 1; heapq.heappush(queue, (1,label,y,x))
    while queue:
        d, label, y, x = heapq.heappop(queue)
        if distance[y,x] != d or labels[y,x] != label: continue
        for ny,nx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
            if 0 <= ny < height and 0 <= nx < width and fillable[ny,nx] and (d+1 < distance[ny,nx] or (d+1 == distance[ny,nx] and label < labels[ny,nx])):
                distance[ny,nx] = d+1; labels[ny,nx] = label; heapq.heappush(queue, (d+1,label,ny,nx))


def build_regions(sketch_bytes: bytes, options: RegionOptions) -> RegionMap:
    if not isinstance(sketch_bytes, bytes) or len(sketch_bytes) > MAX_BYTES or not isinstance(options, RegionOptions):
        raise ValueError('Invalid sketch or options')
    try: rgba = np.array(decode_rgba(sketch_bytes, MAX_PIXELS), copy=True)
    except Exception as error: raise ValueError('Invalid sketch image') from error
    if np.any(rgba[:,:,3] != 255): raise ValueError('The sketch must be opaque')
    rgb = rgba[:,:,:3]; protected = (rgb[:,:,0] > rgb[:,:,1]) & (rgb[:,:,2] > rgb[:,:,1])
    ink = magenta_ink_mask(rgb, rgba[:,:,3])
    if not ink.any(): raise ValueError('The sketch must contain magenta ink')
    editable = (rgb.min(axis=2) >= 240) & ((rgb.max(axis=2).astype(np.int16)-rgb.min(axis=2)) <= 8) & ~protected
    height, width = ink.shape; barriers, normalized = _barrier_mask(options.barriers, width, height)
    original = _interior_labels(~ink); components = _interior_labels(~ink & ~barriers)
    count_before = len(np.unique(original)) - (1 if np.any(original == 0) else 0)
    count_after = len(np.unique(components)) - (1 if np.any(components == 0) else 0)
    if count_after > MAX_REGIONS: raise ValueError('Too many color regions')
    _fill_barriers(components, barriers & (original > 0))
    flat = components.ravel(); occupied = np.flatnonzero(flat)
    first = np.full(int(components.max())+1, flat.size, dtype=np.int64)
    np.minimum.at(first, flat[occupied], occupied)
    anchors = sorted((int(first[label]), label) for label in range(1, len(first)) if first[label] < flat.size)
    mapping = np.zeros(int(components.max())+1, dtype=np.uint32)
    for i, (_, label) in enumerate(anchors, 1): mapping[label] = i
    labels = mapping[components]; regions = []
    objects = ndimage.find_objects(labels)
    counts = np.bincount(labels.ravel())
    for i, (anchor, _) in enumerate(anchors, 1):
        yslice, xslice = objects[i-1]; area = int(counts[i]); regions.append(FlatRegion(f'r{i:06d}', area, (xslice.start, yslice.start, xslice.stop, yslice.stop), (anchor % width, anchor // width), area < 25))
    labels[~editable] = 0
    editable = labels > 0
    sha = hashlib.sha256(sketch_bytes).hexdigest()
    payload = json.dumps({'version': 1, 'source': sha, 'barriers': normalized}, separators=(',', ':'), sort_keys=True).encode()
    for array in (rgba, labels, protected, editable): array.setflags(write=False)
    return RegionMap(rgba, labels, protected, editable, tuple(regions), sha, hashlib.sha256(payload).hexdigest(), bool(normalized and count_after <= count_before))
