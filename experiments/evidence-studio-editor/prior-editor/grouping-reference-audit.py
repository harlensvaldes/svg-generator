"""Exploratory reference measurements; does not implement automatic grouping."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from time import perf_counter
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image
from scipy import ndimage

from svg_generator import TraceOptions, convert_image
from svg_generator.image import prepare_image


def measure(path, output, index):
    data = path.read_bytes()
    row = {'file': path.name, 'source_sha256': hashlib.sha256(data).hexdigest()}
    try:
        options = TraceOptions(ink_mode='magenta', stroke_color='#000000', simplify_tolerance=3,
                               pupils='trace', preprocessing='none', stroke_order='proximity')
        prepared = prepare_image(data, options)
        row['size'] = [prepared.width, prepared.height]
        row['ink_pixels'] = int(prepared.mask.sum())
        labels, count = ndimage.label(prepared.mask, structure=np.ones((3, 3), bool))
        sizes = np.bincount(labels.ravel())[1:]
        row['ink_components_8_connected'] = count
        row['largest_ink_component_fraction'] = float(sizes.max() / sizes.sum()) if len(sizes) else 0
        white_labels, _ = ndimage.label(~prepared.mask)
        white_sizes = np.bincount(white_labels.ravel())
        border = np.unique(np.concatenate((white_labels[0], white_labels[-1], white_labels[:, 0], white_labels[:, -1])))
        minimum = max(16, round(prepared.width * prepared.height * .00001))
        closed = white_sizes.copy()
        closed[0] = 0
        closed[border] = 0
        row['enclosed_white_regions_min_pixels'] = minimum
        row['enclosed_white_regions'] = int(np.count_nonzero(closed >= minimum))
        row['largest_enclosed_white_fraction'] = float(closed.max() / closed.sum()) if closed.sum() else 0
        times, results = [], []
        for _ in range(2):
            start = perf_counter()
            results.append(convert_image(data, options, _prepared=prepared))
            times.append(round((perf_counter() - start) * 1000, 2))
        first, second = results
        row['convert_ms'] = times
        row['repeated_svg_identical'] = first.svg == second.svg
        row['repeated_geometry_identical'] = first.strokes == second.strokes
        row['stroke_count'] = len(first.strokes)
        row['svg_sha256'] = hashlib.sha256(first.svg.encode()).hexdigest()
        lengths = np.array([stroke.length for stroke in first.strokes])
        row['stroke_length_quantiles_px'] = [round(float(x), 2) for x in np.quantile(lengths, [0, .25, .5, .75, 1])]
        row['closed_strokes'] = sum(stroke.closed for stroke in first.strokes)
        xs = [point[0] for stroke in first.strokes for point in stroke.points]
        ys = [point[1] for stroke in first.strokes for point in stroke.points]
        diagonal = float(np.hypot(max(xs) - min(xs), max(ys) - min(ys)))
        row['short_candidates_existing_order_rule'] = sum(
            stroke.length < max(diagonal * .015, (stroke.source_width or stroke.width) * 2.5)
            for stroke in first.strokes)
        row['strokes_spanning_over_half_figure_height'] = sum(
            max(point[1] for point in stroke.points) - min(point[1] for point in stroke.points) > (max(ys) - min(ys)) * .5
            for stroke in first.strokes)
        root = ET.fromstring(first.svg)
        paths = root.findall('{*}path')
        row['stroke_only_svg'] = bool(paths) and all(
            p.get('fill') == 'none' and p.get('stroke-width') and p.get('stroke') == '#000000' for p in paths)
        row['unique_stroke_ids'] = len({p.get('id') for p in paths}) == len(paths)
        row['correct_canvas'] = root.get('viewBox') == f'0 0 {prepared.width} {prepared.height}'
        row['warnings'] = list(first.warnings)
        row['status'] = 'PASS' if all(row[key] for key in (
            'repeated_svg_identical', 'repeated_geometry_identical', 'stroke_only_svg', 'unique_stroke_ids', 'correct_canvas')) else 'FAIL'
        (output / f'{index:02d}.svg').write_text(first.svg, encoding='utf-8')
    except Exception as error:
        row.update(status='ERROR', error=f'{type(error).__name__}: {error}')
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = []
    for index, path in enumerate(sorted(args.source.glob('*.png')), 1):
        row = measure(path, args.output, index)
        rows.append(row)
        print(json.dumps({k: row[k] for k in ('file', 'status', 'stroke_count', 'largest_ink_component_fraction', 'enclosed_white_regions', 'error') if k in row}), flush=True)
        (args.output / 'results.json').write_text(json.dumps(rows, indent=2, default=lambda value: value.item()), encoding='utf-8')
    print(json.dumps({'files': len(rows), 'outcomes': dict(Counter(row['status'] for row in rows))}), flush=True)


if __name__ == '__main__':
    main()
