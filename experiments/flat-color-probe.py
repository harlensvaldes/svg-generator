"""Inspect the source pair without modifying either input.

This diagnostic uses the existing tracing mask, not the new region contract.
Its output is evidence for designing and testing the upcoming implementation.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
import tracemalloc

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from svg_generator.image import decode_rgba, magenta_ink_mask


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
    (output / 'metrics.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sketch', type=Path)
    parser.add_argument('reference', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    inspect(args.sketch, args.reference, args.output)
