"""Deterministic registration and flat-color suggestions for sketch regions."""
from dataclasses import asdict, dataclass
import hashlib
import json
import math

import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.registration import phase_cross_correlation

from .flat_color_regions import MAX_BYTES, MAX_PIXELS, RegionMap
from .image import decode_rgba, magenta_ink_mask

ALGORITHM_VERSION = 'flat-reference-v2'
ALGORITHM_CONFIG = {
    'connectivity': 4, 'white_minimum': 240, 'white_channel_range': 8,
    'protection': 'R > G and B > G', 'interior_distance': 3,
    'minimum_samples': 16, 'minimum_coverage': .80, 'minimum_dominance': .65,
    'minimum_margin': .20, 'minimum_edge_support': .70, 'edge_distance': 8,
    'dark_luminance': 48, 'dark_boundary_distance': 4,
    'dark_exclusion': 'heuristic; extensive black interiors are retained',
    'palette_method': 'median-cut; no dithering; row-major reference pixels',
    'palette_tie': 'RGB lexicographic', 'barrier_distance': 'four-connected shortest path; region ID tie',
    'registration_tie': 'least abs(log(scale)) + abs(tx)/width + abs(ty)/height, then lexicographic',
    'sampling': 'nearest neighbor; sketch topology is unchanged',
}


@dataclass(frozen=True)
class ReferenceOptions:
    palette_size: int = 12
    reference_to_sketch: tuple | None = None


@dataclass(frozen=True)
class RegionProposal:
    region_id: str
    color: str | None
    status: str
    candidates: tuple
    coverage: float
    dominance: float
    margin: float
    reasons: tuple
    interior_samples: int = 0
    valid_samples: int = 0
    excluded_dark_samples: int = 0
    samples_used: int = 0


@dataclass(frozen=True)
class ColorProposal:
    regions: RegionMap
    reference_sha256: str
    transform: tuple
    assignments: tuple
    proposal_hash: str
    algorithm_version: str
    options: ReferenceOptions
    edge_support: float


def _reference_rgb(raw):
    if not isinstance(raw, bytes) or len(raw) > MAX_BYTES: raise ValueError('Invalid reference')
    try: rgba = decode_rgba(raw, MAX_PIXELS)
    except Exception as error: raise ValueError('Invalid reference image') from error
    alpha = rgba[:,:,3:4].astype(np.uint16)
    return ((rgba[:,:,:3].astype(np.uint16)*alpha + 255*(255-alpha) + 127)//255).astype(np.uint8)


def _validate_transform(matrix, width, height):
    if not isinstance(matrix, (tuple, list)) or len(matrix) != 2 or any(
        not isinstance(row, (tuple, list)) or len(row) != 3 or any(
            isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value)
            for value in row) for row in matrix
    ): raise ValueError('Invalid transform')
    try: value = np.asarray(matrix, dtype=np.float64)
    except (ValueError, TypeError) as error: raise ValueError('Invalid transform') from error
    if value.shape != (2,3) or not np.isfinite(value).all(): raise ValueError('Invalid transform')
    scale = value[0,0]
    if not .25 <= scale <= 4 or value[0,1] != 0 or value[1,0] != 0 or value[1,1] != scale or abs(value[0,2]) > 2*width or abs(value[1,2]) > 2*height:
        raise ValueError('Transform must be uniform scale and translation within limits')
    return (float(scale),float(value[0,2]),float(value[1,2]))


def _edges(rgb):
    gray = np.asarray(Image.fromarray(rgb).convert('L'), dtype=np.float32)
    return np.hypot(ndimage.sobel(gray, axis=0), ndimage.sobel(gray, axis=1)) >= 80


def _warp(array, scale, tx, ty, shape):
    # output sketch coordinates -> source reference coordinates; never alter sketch geometry.
    matrix = np.diag((1/scale, 1/scale)); offset = (-ty/scale, -tx/scale)
    return ndimage.affine_transform(array, matrix, offset=offset, output_shape=shape, order=0, mode='constant', cval=0, prefilter=False)


def _registration(sketch_ink, reference_edges, manual):
    height, width = sketch_ink.shape
    def evaluate(transform):
        scale, tx, ty = transform
        warped = _warp(reference_edges.astype(np.uint8), scale, tx, ty, (height,width)).astype(bool)
        if not warped.any() or not sketch_ink.any(): return 0.0
        distance = ndimage.distance_transform_edt(~warped)
        return float(np.mean(distance[sketch_ink] <= 8))
    if manual is not None:
        transform = _validate_transform(manual, width, height)
        return transform, evaluate(transform)
    rh, rw = reference_edges.shape; candidates = [(1., 0., 0.)]
    if abs((rw/rh)/(width/height)-1) <= .02:
        scale = min(width/rw,height/rh)
        if .25 <= scale <= 4: candidates.append((scale,(width-rw*scale)/2,(height-rh*scale)/2))
    for scale,tx,ty in list(candidates):
        warped = _warp(reference_edges.astype(np.uint8),scale,tx,ty,(height,width)).astype(bool)
        if warped.any() and sketch_ink.any():
            shift, _, _ = phase_cross_correlation(sketch_ink.astype(np.float32),warped.astype(np.float32),upsample_factor=1,normalization=None)
            proposed=(scale,tx+float(shift[1]),ty+float(shift[0]))
            if abs(proposed[1]) <= 2*width and abs(proposed[2]) <= 2*height: candidates.append(proposed)
    ranked = [(evaluate(t),t) for t in candidates]
    score, transform = min(ranked, key=lambda item: (-item[0],abs(math.log(item[1][0]))+abs(item[1][1])/width+abs(item[1][2])/height,item[1]))
    return transform, score


def propose_colors(regions: RegionMap, reference_bytes: bytes, options: ReferenceOptions) -> ColorProposal:
    if not isinstance(regions, RegionMap) or not isinstance(options, ReferenceOptions) or isinstance(options.palette_size, bool) or not isinstance(options.palette_size, int) or not 2 <= options.palette_size <= 32:
        raise ValueError('Invalid reference options')
    rgb = _reference_rgb(reference_bytes); shape = regions.labels.shape
    ink = magenta_ink_mask(regions.source_rgba[:,:,:3], regions.source_rgba[:,:,3])
    transform, support = _registration(ink, _edges(rgb), options.reference_to_sketch)
    scale, tx, ty = transform
    quantized = Image.fromarray(rgb).quantize(colors=options.palette_size, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    palette = np.asarray(quantized.getpalette(), dtype=np.uint8).reshape(-1,3)
    indices = _warp(np.asarray(quantized), scale, tx, ty, shape)
    valid = _warp(np.ones(rgb.shape[:2], dtype=np.uint8),scale,tx,ty,shape).astype(bool)
    luminance = np.dot(rgb.astype(np.float32),np.array([.299,.587,.114],dtype=np.float32))
    dark = luminance < 48
    dark_border_distance = ndimage.distance_transform_edt(np.pad(dark, 1, constant_values=False))[1:-1,1:-1]
    excluded = _warp((dark & (dark_border_distance <= 4)).astype(np.uint8),scale,tx,ty,shape).astype(bool)
    assignments=[]
    for n,region in enumerate(regions.regions,1):
        x0,y0,x1,y1=region.bbox
        topology = regions.topology_labels if regions.topology_labels is not None else regions.labels
        mask=topology[y0:y1,x0:x1]==n
        interior=(ndimage.distance_transform_edt(np.pad(mask,1,constant_values=False))[1:-1,1:-1] > 3) & regions.editable[y0:y1,x0:x1]
        denominator=int(interior.sum()); usable=interior & valid[y0:y1,x0:x1] & ~excluded[y0:y1,x0:x1]
        count=int(usable.sum()); coverage=count/denominator if denominator else 0.
        values=indices[y0:y1,x0:x1][usable]; histogram=np.bincount(values,minlength=len(palette)) if count else np.zeros(len(palette),dtype=int)
        ranked=sorted((int(histogram[i]),tuple(int(v) for v in palette[i])) for i in range(len(palette)) if histogram[i])
        ranked.sort(key=lambda item:(-item[0],item[1])); candidates=tuple(('#%02x%02x%02x'%color, amount/count) for amount,color in ranked[:5])
        dominance=ranked[0][0]/count if count else 0.; second=ranked[1][0]/count if len(ranked)>1 else 0.; margin=dominance-second
        reasons=[]
        if not region.editable_area: reasons.append('no_editable_pixels')
        if support < .70: reasons.append('insufficient_alignment')
        if count < 16: reasons.append('insufficient_samples')
        if coverage < .80: reasons.append('insufficient_coverage')
        if dominance < .65: reasons.append('ambiguous_color')
        if margin < .20: reasons.append('low_margin')
        valid_samples = int(np.count_nonzero(interior & valid[y0:y1,x0:x1]))
        assignments.append(RegionProposal(region.id,candidates[0][0] if candidates else None,'review' if reasons else 'proposed',candidates,coverage,dominance,margin,tuple(reasons),denominator,valid_samples,valid_samples-count,count))
    matrix=((scale,0.,tx),(0.,scale,ty)); reference_hash=hashlib.sha256(reference_bytes).hexdigest()
    normalized_options = ReferenceOptions(options.palette_size, None if options.reference_to_sketch is None else matrix)
    payload={'version':ALGORITHM_VERSION,'segmentation':regions.segmentation_hash,'reference':reference_hash,'options':asdict(normalized_options),'configuration':ALGORITHM_CONFIG,'transform':matrix,'support':support,'assignments':[asdict(a) for a in assignments]}
    digest=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
    return ColorProposal(regions,reference_hash,matrix,tuple(assignments),digest,ALGORITHM_VERSION,normalized_options,support)
