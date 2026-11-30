"""Compose and validate flat-color results without changing protected pixels."""
from dataclasses import asdict, dataclass
import hashlib
import io
import json
import re

import numpy as np
from PIL import Image

from .flat_color_regions import MAX_BYTES, MAX_PIXELS, MAX_REGIONS, REGION_VERSION, RegionMap, RegionOptions, build_regions
from .flat_color_reference import ALGORITHM_CONFIG, ColorProposal, ReferenceOptions, propose_colors


@dataclass(frozen=True)
class RegionDecision:
    region_id: str
    color: str | None
    status: str


@dataclass(frozen=True)
class FlatColorResult:
    composite_png: bytes
    fills_png: bytes
    fills_svg: bytes
    report: dict
    result_hash: str


def analyze_flat_color(sketch_bytes, reference_bytes, region_options, reference_options):
    return propose_colors(build_regions(sketch_bytes, region_options), reference_bytes, reference_options)


def _decisions(regions, decisions):
    if not isinstance(decisions, (list, tuple)) or len(decisions) != len(regions.regions): raise ValueError('Every region requires a decision')
    expected={region.id for region in regions.regions}; found={}
    for decision in decisions:
        if not isinstance(decision, RegionDecision) or not isinstance(decision.region_id, str) or decision.region_id not in expected or decision.region_id in found or decision.status not in ('confirmed','locked'):
            raise ValueError('Invalid, duplicate or unconfirmed region decision')
        if decision.status == 'confirmed' and (not isinstance(decision.color,str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', decision.color)):
            raise ValueError('Invalid fill color')
        if decision.status == 'locked' and decision.color is not None: raise ValueError('Locked regions must not specify a fill color')
        found[decision.region_id]=decision
    if set(found) != expected: raise ValueError('Every region requires a decision')
    if any(not region.editable_area and found[region.id].status != 'locked' for region in regions.regions):
        raise ValueError('Regions without editable pixels must be locked')
    return found


def validate_flat_color(regions: RegionMap, decisions, composite_rgba, fills_rgba):
    found=_decisions(regions,decisions); source=regions.source_rgba
    if not isinstance(composite_rgba,np.ndarray) or not isinstance(fills_rgba,np.ndarray) or composite_rgba.shape != source.shape or fills_rgba.shape != source.shape or composite_rgba.dtype != np.uint8 or fills_rgba.dtype != np.uint8:
        raise ValueError('Invalid result dimensions or type')
    rgb = source[:, :, :3]
    protected = (rgb[:, :, 0] > rgb[:, :, 1]) & (rgb[:, :, 2] > rgb[:, :, 1])
    permission = (source[:, :, 3] == 255) & (rgb.min(axis=2) >= 240) & (np.ptp(rgb, axis=2) <= 8) & ~protected & regions.editable
    allowed=np.zeros(regions.labels.shape,dtype=bool)
    for index,region in enumerate(regions.regions,1):
        decision=found[region.id]; x0,y0,x1,y1=region.bbox; mask=regions.labels[y0:y1,x0:x1] == index
        if decision.status == 'confirmed':
            allowed[y0:y1,x0:x1] |= mask & permission[y0:y1,x0:x1]
            color=np.array([int(decision.color[i:i+2],16) for i in (1,3,5)]+[255],dtype=np.uint8)
            if np.any(composite_rgba[y0:y1,x0:x1][mask] != color) or np.any(fills_rgba[y0:y1,x0:x1][mask] != color): raise ValueError('Confirmed region is not a flat fill')
    changed=np.any(composite_rgba != source,axis=2)
    protected_changed=int(np.count_nonzero(changed & protected))
    outside_changed=int(np.count_nonzero(changed & ~allowed))
    if protected_changed or outside_changed or np.any(fills_rgba[~allowed] != 0) or np.any(composite_rgba[:,:,3] != source[:,:,3]):
        raise ValueError('Protected pixels or pixels outside the allowed region changed')
    return {'protected_pixels_changed':protected_changed,'outside_allowed_pixels_changed':outside_changed,'confirmed_regions':sum(d.status=='confirmed' for d in found.values()),'locked_regions':sum(d.status=='locked' for d in found.values()),'version':1}


def _png(array):
    output=io.BytesIO();Image.fromarray(array,mode='RGBA').save(output,format='PNG');return output.getvalue()


def _rectangles(mask, x_offset, y_offset):
    # Merge identical runs on consecutive rows; exact pixel coverage retains tiny islands and holes.
    active={}; rectangles=[]
    for y,row in enumerate(mask):
        changes=np.flatnonzero(np.diff(np.pad(row.astype(np.int8),(1,1))))
        runs={(int(a),int(b)) for a,b in zip(changes[::2],changes[1::2])}
        for run,start in list(active.items()):
            if run not in runs: rectangles.append((run[0]+x_offset,start+y_offset,run[1]+x_offset,y+y_offset));del active[run]
        for run in runs:
            if run not in active: active[run]=y
    for run,start in active.items(): rectangles.append((run[0]+x_offset,start+y_offset,run[1]+x_offset,len(mask)+y_offset))
    return sorted(rectangles,key=lambda r:(r[1],r[0],r[3],r[2]))


def render_flat_color(proposal: ColorProposal, decisions, *, expected_proposal_hash: str) -> FlatColorResult:
    if not isinstance(proposal,ColorProposal) or not isinstance(expected_proposal_hash, str) or not re.fullmatch(r'[0-9a-f]{64}', expected_proposal_hash) or expected_proposal_hash != proposal.proposal_hash: raise ValueError('The proposal is invalid or stale')
    regions=proposal.regions; found=_decisions(regions,decisions); composite=regions.source_rgba.copy();fills=np.zeros_like(composite)
    height,width=regions.labels.shape
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{width}px" height="{height}px" viewBox="0 0 {width} {height}">']
    for index,region in enumerate(regions.regions,1):
        decision=found[region.id]
        if decision.status == 'locked': continue
        x0,y0,x1,y1=region.bbox; mask=regions.labels[y0:y1,x0:x1] == index
        color=np.array([int(decision.color[i:i+2],16) for i in (1,3,5)]+[255],dtype=np.uint8)
        composite[y0:y1,x0:x1][mask]=color;fills[y0:y1,x0:x1][mask]=color
        commands=[f'M {x} {y} L {right} {y} L {right} {bottom} L {x} {bottom} Z' for x,y,right,bottom in _rectangles(mask,x0,y0)]
        if commands: parts.append(f'<path fill="{decision.color.lower()}" stroke="none" fill-rule="evenodd" d="{" ".join(commands)}"/>')
    parts.append('</svg>');report=validate_flat_color(regions,decisions,composite,fills)
    report.update({'proposal_hash':proposal.proposal_hash,'source_sha256':regions.source_sha256,'reference_sha256':proposal.reference_sha256,'algorithm_version':proposal.algorithm_version,
                   'segmentation_hash':regions.segmentation_hash,'region_algorithm_version':REGION_VERSION,
                   'width':width,'height':height,'reference_to_sketch':proposal.transform,'edge_support':proposal.edge_support,
                   'options':asdict(proposal.options),'barriers':regions.barriers,'configuration':dict(ALGORITHM_CONFIG),
                   'limits':{'image_bytes':MAX_BYTES,'image_pixels':MAX_PIXELS,'regions':MAX_REGIONS,'options_bytes':1024*1024,'decisions_bytes':2*1024*1024,
                             'barriers':4096,'points_per_barrier':2048,'barrier_points':100_000},
                   'ineffective_barrier_indices':regions.ineffective_barrier_indices,
                   'regions':[asdict(region) for region in regions.regions],
                   'assignments':[asdict(assignment) for assignment in proposal.assignments],
                   'decisions':[{'region_id':region.id,'color':found[region.id].color.lower() if found[region.id].color else None,'status':found[region.id].status} for region in regions.regions]})
    composite_png=_png(composite);fills_png=_png(fills);fills_svg=''.join(parts).encode('utf-8')
    digest=hashlib.sha256(composite.tobytes()+fills.tobytes()+fills_svg+json.dumps(report,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    report['result_hash'] = digest
    return FlatColorResult(composite_png,fills_png,fills_svg,report,digest)
