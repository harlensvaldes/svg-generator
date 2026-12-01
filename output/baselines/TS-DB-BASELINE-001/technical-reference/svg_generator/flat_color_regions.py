"""Deterministic regions and immutable pixel permissions for flat color transfer."""
from dataclasses import dataclass
import hashlib
import json
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from skimage.measure import label as label_values

from .image import decode_rgba, magenta_ink_mask

MAX_BYTES = 12 * 1024 * 1024
MAX_PIXELS = 4_000_000
MAX_REGIONS = 65_535
STRUCTURE = ndimage.generate_binary_structure(2, 1)
REGION_VERSION = 'flat-regions-v4'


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
    editable_area: int = 0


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
    ineffective_barrier_indices: tuple = ()
    topology_labels: np.ndarray | None = None
    barriers: tuple = ()


def _interior_labels(background):
    labels, _ = ndimage.label(background, structure=STRUCTURE)
    edge = np.unique(np.concatenate((labels[0], labels[-1], labels[:, 0], labels[:, -1])))
    labels[np.isin(labels, edge)] = 0
    return labels


def _barrier_mask(barriers, width, height):
    if not isinstance(barriers, (tuple, list)) or len(barriers) > 4096:
        raise ValueError('Invalid barriers')
    normalized = []; count = 0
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
            # A valid fractional point at the last pixel must not round off-canvas.
            points.append((min(width - 1, round(x)), min(height - 1, round(y))))
        normalized.append(tuple(points))
    # Validate all metadata before allocating or rasterizing any barrier.
    if not normalized: return np.zeros((height, width), dtype=bool), (), None
    image = Image.new('I', (width, height)); draw = ImageDraw.Draw(image)
    for index, points in enumerate(normalized, 1): draw.line(points, fill=index, width=1)
    last = np.array(image, dtype=np.int32)
    image.paste(0, (0, 0, width, height))
    for index in range(len(normalized), 0, -1): draw.line(normalized[index - 1], fill=index, width=1)
    first = np.asarray(image, dtype=np.int32)
    unique = np.where(first == last, last, 0)
    return last > 0, tuple(normalized), unique


def _fill_barriers(labels, fillable):
    """Four-neighbor nearest component, with ties by reading-order region ID.

    A bounded array queue avoids millions of Python heap entries for wide barriers.
    Seeds sorted by label keep every breadth-first layer sorted by label too.
    """
    if not fillable.any(): return
    height, width = labels.shape
    sentinel = np.iinfo(np.int32).max
    neighbors = ndimage.minimum_filter(np.where(labels > 0, labels, sentinel), footprint=STRUCTURE,
                                       mode='constant', cval=sentinel)
    seeds = np.flatnonzero(fillable & (neighbors != sentinel))
    if not len(seeds): return
    values = neighbors.ravel()[seeds]
    seeds = seeds[np.argsort(values, kind='stable')]
    flat = labels.ravel(); permitted = fillable.ravel()
    flat[seeds] = neighbors.ravel()[seeds]
    queue = np.empty(int(fillable.sum()), dtype=np.intp)
    queue[:len(seeds)] = seeds; head = 0; tail = len(seeds)
    while head < tail:
        position = int(queue[head]); head += 1
        y, x = divmod(position, width); value = flat[position]
        for neighbor in (position-width if y else -1, position+width if y+1 < height else -1,
                         position-1 if x else -1, position+1 if x+1 < width else -1):
            if neighbor >= 0 and permitted[neighbor] and flat[neighbor] == 0:
                flat[neighbor] = value; queue[tail] = neighbor; tail += 1


def _ineffective_barriers(unique, components, count):
    """A barrier is useful if removing its exclusive pixels rejoins components.

    Label all exclusive polyline segments together, then inspect their neighbors;
    this avoids resegmenting the full image once per user barrier.
    """
    if not count: return ()
    segments = label_values(unique, connectivity=1, background=0)
    pairs = []
    for a, b in ((segments[:-1], components[1:]), (segments[1:], components[:-1]),
                 (segments[:, :-1], components[:, 1:]), (segments[:, 1:], components[:, :-1])):
        selected = (a > 0) & (b > 0)
        if selected.any(): pairs.append(np.column_stack((a[selected], b[selected])))
    effective = set()
    if pairs:
        touching = np.unique(np.concatenate(pairs), axis=0)
        ids, counts = np.unique(touching[:, 0], return_counts=True)
        joining = ids[counts > 1]
        owners = np.zeros(int(segments.max()) + 1, dtype=np.int32)
        occupied = segments > 0; owners[segments[occupied]] = unique[occupied]
        effective.update(int(owner) - 1 for owner in owners[joining])
    return tuple(index for index in range(count) if index not in effective)


def _allocate_barriers(components, fillable, exterior):
    if not fillable.any(): return components
    seeds = components.copy()
    while True:
        _fill_barriers(components, fillable)
        flat = components.ravel()
        occupied = np.flatnonzero((flat > 0) & (flat != exterior))
        first = np.full(exterior, flat.size, dtype=np.int64)
        np.minimum.at(first, flat[occupied], occupied)
        order = np.argsort(first[1:], kind='stable') + 1
        if np.array_equal(order, np.arange(1, exterior)): return components
        # Seam ownership can move an anchor before another component's anchor.
        # Reallocate using the resulting IDs so ties use the public region IDs.
        mapping = np.zeros(exterior + 1, dtype=np.int32)
        mapping[order] = np.arange(1, exterior); mapping[exterior] = exterior
        seeds = mapping[seeds]; components = seeds.copy()


def pixel_permissions(rgba):
    """Preserve ink and its fringe while permitting isolated near-white noise."""
    rgb = rgba[:,:,:3]
    ink = magenta_ink_mask(rgb, rgba[:,:,3])
    signed = rgb.astype(np.int16)
    chroma = np.maximum(signed[:,:,0]-signed[:,:,1], signed[:,:,2]-signed[:,:,1])
    magenta = (signed[:,:,0] > signed[:,:,1]) & (signed[:,:,2] > signed[:,:,1])
    close_to_ink = ndimage.binary_dilation(ink, structure=np.ones((5,5), dtype=bool))
    noise = magenta & (rgb.min(axis=2) >= 240) & (chroma <= 8) & ~close_to_ink
    protected = magenta & ~noise
    editable = (rgba[:,:,3] == 255) & (rgb.min(axis=2) >= 240) & ((signed.max(axis=2)-signed.min(axis=2)) <= 8) & ~protected
    return ink, protected, editable


def build_regions(sketch_bytes: bytes, options: RegionOptions) -> RegionMap:
    if not isinstance(sketch_bytes, bytes) or len(sketch_bytes) > MAX_BYTES or not isinstance(options, RegionOptions):
        raise ValueError('Invalid sketch or options')
    try: rgba = np.array(decode_rgba(sketch_bytes, MAX_PIXELS), copy=True)
    except Exception as error: raise ValueError('Invalid sketch image') from error
    if np.any(rgba[:,:,3] != 255): raise ValueError('The sketch must be opaque')
    ink, protected, editable = pixel_permissions(rgba)
    if not ink.any(): raise ValueError('The sketch must contain magenta ink')
    height, width = ink.shape; barriers, normalized, unique = _barrier_mask(options.barriers, width, height)
    # Close small gaps for topology only; preserve the original ink and pixels.
    existing_interiors = _interior_labels(~ink)
    closed = ndimage.binary_closing(ink, structure=np.ones((3, 3), dtype=bool), border_value=0)
    topology_ink = ink | (closed & (existing_interiors == 0) & ~barriers)
    original = _interior_labels(~topology_ink) if normalized else None
    components, _ = ndimage.label(~topology_ink & ~barriers, structure=STRUCTURE)
    edge = np.unique(np.concatenate((components[0], components[-1], components[:, 0], components[:, -1])))
    exterior = np.isin(components, edge) & (components > 0)
    interior = np.unique(components[(components > 0) & ~exterior])
    if len(interior) > MAX_REGIONS: raise ValueError('Too many color regions')
    # Keep exterior components as competing neighbors during seam allocation.
    # Otherwise a barrier extending out of an outline paints a spurious thin line.
    mapping = np.zeros(int(components.max()) + 1, dtype=np.int32)
    mapping[interior] = np.arange(1, len(interior) + 1)
    mapping[edge[edge > 0]] = len(interior) + 1
    components = mapping[components]
    if unique is not None: unique[topology_ink] = 0
    ineffective = _ineffective_barriers(unique, components, len(normalized))
    if original is not None and np.any(original > 0):
        surviving = np.unique(original[~barriers & (original > 0)])
        expected = np.unique(original[original > 0])
        if len(surviving) != len(expected): raise ValueError('A barrier covers an entire color region')
    components = _allocate_barriers(components, (barriers | (topology_ink & ~ink)) & ~ink, len(interior) + 1)
    components[components == len(interior) + 1] = 0
    flat = components.ravel(); occupied = np.flatnonzero(flat)
    first = np.full(int(components.max())+1, flat.size, dtype=np.int64)
    np.minimum.at(first, flat[occupied], occupied)
    anchors = sorted((int(first[label]), label) for label in range(1, len(first)) if first[label] < flat.size)
    mapping = np.zeros(int(components.max())+1, dtype=np.uint32)
    for i, (_, label) in enumerate(anchors, 1): mapping[label] = i
    topology_labels = mapping[components]; regions = []
    objects = ndimage.find_objects(topology_labels)
    counts = np.bincount(topology_labels.ravel())
    labels = np.where(editable, topology_labels, 0).astype(np.uint32)
    editable_counts = np.bincount(labels.ravel(), minlength=len(anchors) + 1)
    for i, (anchor, _) in enumerate(anchors, 1):
        yslice, xslice = objects[i-1]; area = int(counts[i]); regions.append(FlatRegion(f'r{i:06d}', area, (xslice.start, yslice.start, xslice.stop, yslice.stop), (anchor % width, anchor // width), area < 25, int(editable_counts[i])))
    editable = labels > 0
    sha = hashlib.sha256(sketch_bytes).hexdigest()
    payload = json.dumps({'version': REGION_VERSION, 'source': sha, 'barriers': normalized}, separators=(',', ':'), sort_keys=True).encode()
    for array in (rgba, labels, protected, editable, topology_labels): array.setflags(write=False)
    return RegionMap(rgba, labels, protected, editable, tuple(regions), sha, hashlib.sha256(payload).hexdigest(), bool(ineffective), ineffective, topology_labels, normalized)
