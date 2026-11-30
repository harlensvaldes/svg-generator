"""Inspect a source pair without modifying either input.

Default: legacy topology diagnostic. --engine: implemented transfer, explicit
programmatic test decisions, exact output hashes, and repeated measurements.
Optional PNG/SVG inspection files belong in a separate --artifacts directory.
"""
import argparse
from collections import Counter
from dataclasses import asdict
import gc
import hashlib
import io
import json
from pathlib import Path
import platform
import sys
import time
import tracemalloc

import numpy as np
from PIL import Image, ImageDraw, __version__ as pillow_version
import scipy
import skimage
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from svg_generator.image import decode_rgba, magenta_ink_mask
from svg_generator.flat_color import RegionDecision, analyze_flat_color, render_flat_color
from svg_generator.flat_color_regions import RegionOptions
from svg_generator.flat_color_reference import ReferenceOptions, _reference_rgb, _warp


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode('utf-8')


def sha256(value):
    return hashlib.sha256(value).hexdigest()


def synthetic_pair():
    """Exactly 4 Mpx, two known flat interiors and unchanged magenta geometry."""
    sketch = Image.new('RGB', (2000, 2000), 'white')
    draw = ImageDraw.Draw(sketch)
    draw.rectangle((100, 100, 1900, 1900), outline='#ff00ff', width=4)
    draw.line((1000, 100, 1000, 1900), fill='#ff00ff', width=4)
    reference = Image.new('RGB', sketch.size, 'white')
    draw = ImageDraw.Draw(reference)
    draw.rectangle((100, 100, 1000, 1900), fill='#ee5533', outline='black', width=4)
    draw.rectangle((1000, 100, 1900, 1900), fill='#3366dd', outline='black', width=4)
    def png(image):
        output = io.BytesIO(); image.save(output, format='PNG'); return output.getvalue()
    return png(sketch), png(reference)


def save_engine_artifacts(proposal, result, reference, output):
    output.mkdir(parents=True, exist_ok=True)
    (output / 'composite.png').write_bytes(result.composite_png)
    (output / 'fills.png').write_bytes(result.fills_png)
    (output / 'fills.svg').write_bytes(result.fills_svg)
    (output / 'report.json').write_bytes(canonical(result.report))
    labels = proposal.regions.labels
    colors = np.stack(((labels * 73) % 192 + 32, (labels * 113) % 192 + 32, (labels * 151) % 192 + 32), axis=2).astype(np.uint8)
    colors[labels == 0] = 255
    Image.fromarray(colors).save(output / 'regions.png')
    rgb = _reference_rgb(reference)
    matrix = proposal.transform; scale, tx, ty = matrix[0][0], matrix[0][2], matrix[1][2]
    aligned = np.stack([_warp(rgb[:, :, c], scale, tx, ty, labels.shape) for c in range(3)], axis=2)
    valid = _warp(np.ones(rgb.shape[:2], dtype=np.uint8), scale, tx, ty, labels.shape).astype(bool)
    aligned[~valid] = 255
    Image.fromarray(aligned).save(output / 'aligned-reference.png')
    Image.blend(Image.fromarray(proposal.regions.source_rgba[:, :, :3]), Image.fromarray(aligned), .5).save(output / 'registered-overlay.png')


def engine_probe(sketch_path, reference_path, output, *, repeat=2, synthetic=False, artifacts=None):
    if synthetic:
        sketch_bytes, reference_bytes = synthetic_pair()
        inputs = {'kind':'synthetic', 'recipe':'synthetic_pair() in experiments/flat-color-probe.py; 2000 x 2000 RGB; two enclosed interiors'}
    else:
        sketch_bytes, reference_bytes = sketch_path.read_bytes(), reference_path.read_bytes()
        inputs = {'kind':'user-supplied', 'sketch':sketch_path.name, 'reference':reference_path.name}
    source_hashes = (sha256(sketch_bytes), sha256(reference_bytes))
    runs = []
    for run in range(repeat):
        gc.collect(); tracemalloc.start(); started = time.perf_counter()
        proposal = analyze_flat_color(sketch_bytes, reference_bytes, RegionOptions(), ReferenceOptions())
        analyzed = time.perf_counter()
        # These are programmatic test decisions, never human or aesthetic approval.
        decisions = [RegionDecision(a.region_id, a.color, 'confirmed') if a.status == 'proposed' and a.color is not None
                     else RegionDecision(a.region_id, None, 'locked') for a in proposal.assignments]
        result = render_flat_color(proposal, decisions, expected_proposal_hash=proposal.proposal_hash)
        rendered = time.perf_counter()
        composite = decode_rgba(result.composite_png, 4_000_000)
        fills = decode_rgba(result.fills_png, 4_000_000)
        fingerprints = {'source_sha256':proposal.regions.source_sha256, 'reference_sha256':proposal.reference_sha256,
                        'segmentation_hash':proposal.regions.segmentation_hash, 'proposal_hash':proposal.proposal_hash,
                        'result_hash':result.result_hash, 'map_uint32_le_sha256':sha256(proposal.regions.labels.astype('<u4').tobytes()),
                        'topology_uint32_le_sha256':sha256(proposal.regions.topology_labels.astype('<u4').tobytes()),
                        'assignments_json_sha256':sha256(canonical([asdict(a) for a in proposal.assignments])),
                        'decisions_json_sha256':sha256(canonical([asdict(d) for d in decisions])),
                        'composite_rgba_sha256':sha256(composite.tobytes()), 'fills_rgba_sha256':sha256(fills.tobytes()),
                        'fills_svg_sha256':sha256(result.fills_svg), 'normalized_report_sha256':sha256(canonical(result.report))}
        _, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
        runs.append({'run':run+1, 'analysis_seconds':round(analyzed-started,6), 'render_seconds':round(rendered-analyzed,6),
                     'total_with_verification_seconds':round(time.perf_counter()-started,6), 'tracemalloc_peak_bytes':peak,
                     'fingerprints':fingerprints})
        print(json.dumps({'run':run+1,'reference':inputs.get('reference','synthetic-4m'),'analysis_seconds':runs[-1]['analysis_seconds'],
                          'render_seconds':runs[-1]['render_seconds'],'tracemalloc_peak_bytes':peak}),flush=True)
        if run == 0:
            rgb = proposal.regions.source_rgba[:, :, :3]
            ink = magenta_ink_mask(rgb,proposal.regions.source_rgba[:, :, 3])
            evidence = {'version':1, 'mode':'implemented-engine', 'inputs':inputs, 'source_sha256':source_hashes[0], 'reference_sha256':source_hashes[1],
                        'algorithm_version':proposal.algorithm_version,'configuration':result.report['configuration'],'options':result.report['options'],
                        'sketch_size':[composite.shape[1],composite.shape[0]], 'reference_to_sketch':proposal.transform,'edge_support':proposal.edge_support,
                        'region_count':len(proposal.regions.regions),'regions':[asdict(r) for r in proposal.regions.regions],
                        'proposal_status_counts':dict(Counter(a.status for a in proposal.assignments)),
                        'review_reason_counts':dict(Counter(reason for a in proposal.assignments for reason in a.reasons)),
                        'assignments':[asdict(a) for a in proposal.assignments], 'test_decision_policy':'Confirm proposed colors; lock every review region. Programmatic test decisions, not human or aesthetic approval.',
                        'test_decisions':[asdict(d) for d in decisions],
                        'integrity':{key:result.report[key] for key in ('protected_pixels_changed','outside_allowed_pixels_changed','confirmed_regions','locked_regions')},
                        'source_pixel_counts':{'protected':int(proposal.regions.protected.sum()), 'protected_outside_trace_mask':int((proposal.regions.protected & ~ink).sum()),
                                               'editable':int(proposal.regions.editable.sum()), 'topology_interior_not_editable':int(((proposal.regions.topology_labels > 0) & ~proposal.regions.editable).sum())},
                        'runtime_versions':{'python':platform.python_version(),'numpy':np.__version__,'pillow':pillow_version,'scipy':scipy.__version__,'scikit_image':skimage.__version__},
                        'limitations':['Geometric edge support does not certify semantic alignment or appropriate colors.',
                                       'The strict magenta/white permission policy retains original pale halos and noise; these are not repaired.',
                                       'Locked review regions retain the original pixels. This is a pipeline integrity test, not a finished color illustration.',
                                       'tracemalloc reports traced allocations, not process RSS or a hard memory guarantee.'],
                        'artifacts_directory':str(artifacts) if artifacts else None}
            if artifacts: save_engine_artifacts(proposal,result,reference_bytes,artifacts)
        del proposal, result, decisions, composite, fills
    evidence['runs'] = runs
    evidence['repeatable'] = all(run['fingerprints'] == runs[0]['fingerprints'] for run in runs)
    evidence['input_bytes_unchanged'] = synthetic or source_hashes == (sha256(sketch_path.read_bytes()),sha256(reference_path.read_bytes()))
    output.mkdir(parents=True,exist_ok=True)
    (output / 'engine-metrics.json').write_text(json.dumps(evidence,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8', newline='\n')
    if not evidence['repeatable'] or not evidence['input_bytes_unchanged']: raise RuntimeError('Determinism or input integrity check failed')
    return evidence


def inspect(sketch_path, reference_path, output):
    started = time.perf_counter()
    tracemalloc.start()
    sketch_bytes = sketch_path.read_bytes()
    reference_bytes = reference_path.read_bytes()
    sketch = decode_rgba(sketch_bytes, 4_000_000)
    reference = decode_rgba(reference_bytes, 4_000_000)
    rgb = sketch[:, :, :3]
    ink = magenta_ink_mask(rgb, sketch[:, :, 3])
    protected = (rgb[:, :, 0] > rgb[:, :, 1]) & (rgb[:, :, 2] > rgb[:, :, 1])
    labels, count = ndimage.label(~ink, structure=ndimage.generate_binary_structure(2, 1))
    areas = np.bincount(labels.ravel())
    edge_labels = np.unique(np.concatenate((labels[0], labels[-1], labels[:, 0], labels[:, -1])))
    interior = [i for i in range(1, count + 1) if i not in set(edge_labels)]
    visual = np.full_like(rgb, 255)
    visual[ink] = (220, 40, 170)
    for i in interior:
        visual[labels == i] = ((i * 73) % 192 + 32, (i * 113) % 192 + 32, (i * 151) % 192 + 32)
    output.mkdir(parents=True, exist_ok=True)
    Image.fromarray(visual).save(output / 'topology.png')
    edge_support = None
    if sketch.shape == reference.shape:
        gray = np.asarray(Image.fromarray(reference[:, :, :3]).convert('L'), dtype=np.float32)
        edges = np.hypot(ndimage.sobel(gray, axis=0), ndimage.sobel(gray, axis=1)) >= 80
        distance = ndimage.distance_transform_edt(~edges)
        edge_support = float((distance[ink] <= 8).mean()) if ink.any() else None
        overlay = Image.blend(Image.fromarray(sketch[:, :, :3]), Image.fromarray(reference[:, :, :3]), .5)
        overlay.save(output / 'unregistered-overlay.png')
    _, peak = tracemalloc.get_traced_memory()
    report = {'sketch_sha256': hashlib.sha256(sketch_bytes).hexdigest(),
              'reference_sha256': hashlib.sha256(reference_bytes).hexdigest(),
              'sketch_size': list(sketch.shape[:2][::-1]), 'reference_size': list(reference.shape[:2][::-1]),
              'identity_edge_support_8px': edge_support, 'ink_pixels': int(ink.sum()), 'protected_pixels': int(protected.sum()),
              'faint_protected_outside_trace_mask': int((protected & ~ink).sum()),
              'interior_components': len(interior), 'interior_components_at_least_25': sum(int(areas[i] >= 25) for i in interior),
              'largest_interior_areas': sorted((int(areas[i]) for i in interior), reverse=True)[:20],
              'elapsed_seconds': round(time.perf_counter() - started, 3), 'tracemalloc_peak_bytes': peak,
              'caveat': 'Diagnostic only: equal dimensions do not establish alignment; tracing mask is not the final protection mask.'}
    (output / 'metrics.json').write_text(json.dumps(report, indent=2), encoding='utf-8', newline='\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sketch', type=Path)
    parser.add_argument('reference', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--engine',action='store_true',help='Run the implemented transfer, render, and repeatability checks.')
    parser.add_argument('--repeat',type=int,default=2)
    parser.add_argument('--synthetic-4m',action='store_true',help='Use deterministic synthetic input bytes instead of reading the two image paths.')
    parser.add_argument('--artifacts',type=Path,help='Optional separate folder for PNG/SVG/report inspection artifacts.')
    args = parser.parse_args()
    if not 1 <= args.repeat <= 10: parser.error('--repeat must be between 1 and 10')
    if args.synthetic_4m and not args.engine: parser.error('--synthetic-4m requires --engine')
    if args.engine: engine_probe(args.sketch,args.reference,args.output,repeat=args.repeat,synthetic=args.synthetic_4m,artifacts=args.artifacts)
    else: inspect(args.sketch, args.reference, args.output)
