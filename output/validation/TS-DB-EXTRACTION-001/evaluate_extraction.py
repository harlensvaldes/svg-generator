"""Observe the existing TrazoStudio pipeline; no alternative extraction."""
import csv
from dataclasses import asdict
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
import warnings
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from svg_generator import TraceOptions, convert_image
from svg_generator.image import prepare_image
from svg_generator.tracing import _graph

OUT = Path(__file__).resolve().parent
CONFIG = json.loads((OUT / 'configuration.json').read_text(encoding='utf-8'))
OPTIONS = TraceOptions(**CONFIG['options'])


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + '\n', encoding='utf-8')


def save_mask(path, array):
    Image.fromarray(np.where(array, 0, 255).astype(np.uint8)).save(path)


def rgb_distribution(raw, folder):
    with Image.open(io.BytesIO(raw)) as im:
        assert im.mode == 'RGB'
        rgb = np.asarray(im).copy()
    colors, counts = np.unique(rgb.reshape(-1, 3), axis=0, return_counts=True)
    order = np.argsort(-counts, kind='stable')
    total = rgb.shape[0] * rgb.shape[1]
    with (folder / 'rgb-distribution.csv').open('w', encoding='ascii', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['R', 'G', 'B', 'pixels', 'percent_of_image'])
        for i in order:
            writer.writerow([*map(int, colors[i]), int(counts[i]), float(counts[i] * 100 / total)])
    return {'width':rgb.shape[1], 'height':rgb.shape[0], 'aspect_ratio':rgb.shape[1]/rgb.shape[0],
            'unique_rgb_colors':len(colors), 'magenta_exact_pixels':int(np.all(rgb == (255,0,255), axis=2).sum()),
            'white_exact_pixels':int(np.all(rgb == (255,255,255), axis=2).sum()),
            'top_rgb_colors':[{'rgb':list(map(int, colors[i])), 'pixels':int(counts[i]),
                               'percent':float(counts[i]*100/total)} for i in order[:10]]}


def process(raw, run_dir):
    run_dir.mkdir()
    python_warnings = []
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        prepared = prepare_image(raw, OPTIONS)
        Image.fromarray(prepared.rgb).save(run_dir / 'prepared-rgb.png')
        Image.fromarray(np.clip(np.rint(prepared.gray), 0, 255).astype(np.uint8)).save(run_dir / 'prepared-gray.png')
        diagnostic = []
        started = time.perf_counter()
        result = convert_image(raw, OPTIONS, _diagnostic=lambda m: diagnostic.append(m.copy()))
        wall = time.perf_counter() - started
        assert len(diagnostic) == 1
        mask = diagnostic[0]
        assert np.array_equal(mask, prepared.mask), 'Unexpected difference between prepared and pipeline masks'
        save_mask(run_dir / 'ink-mask.png', mask)
        np.save(run_dir / 'ink-mask.npy', mask, allow_pickle=False)
        # Replay the engine's existing internal graph function, without changing
        # tracing or implementing another skeletonization method.
        graph = _graph(mask)
        skeleton = np.zeros_like(mask)
        if graph:
            yy, xx = zip(*graph)
            skeleton[yy, xx] = True
        save_mask(run_dir / 'raw-skeleton.png', skeleton)
        (run_dir / 'strokes.svg').write_bytes(result.svg.encode('utf-8'))
        write_json(run_dir / 'engine-report.json', result.report)
        python_warnings = [{'category':w.category.__name__, 'message':str(w.message),
                            'filename':w.filename, 'lineno':w.lineno} for w in caught]
    yy, xx = np.nonzero(mask)
    h, w = mask.shape
    x0, y0, x1, y1 = int(xx.min()), int(yy.min()), int(xx.max()+1), int(yy.max()+1)
    margins = {'top':y0, 'bottom':h-y1, 'left':x0, 'right':w-x1}
    _, components = ndimage.label(mask, structure=np.ones((3,3), dtype=bool))
    xml = ET.fromstring(result.svg)
    paths = list(xml.findall('{http://www.w3.org/2000/svg}path'))
    geometry = json.dumps([dict(sorted(p.attrib.items())) for p in paths], separators=(',',':'), sort_keys=True)
    metrics = {'mask_pixels':int(mask.sum()), 'mask_components_8_connected':int(components),
        'ink_bbox_half_open':[x0,y0,x1,y1], 'margins_pixels':margins,
        'margins_percent':{k:v*100/(h if k in ('top','bottom') else w) for k,v in margins.items()},
        'svg_paths':len(paths), 'stroke_objects':len(result.strokes), 'svg_dimensions':dict(xml.attrib),
        'svg_bytes':len(result.svg.encode('utf-8')), 'processing_wall_seconds':wall,
        'engine_elapsed_ms':result.report['elapsed_ms'],
        'mask_array_sha256':sha_bytes(mask.tobytes()), 'mask_png_sha256':sha_bytes((run_dir/'ink-mask.png').read_bytes()),
        'svg_sha256':sha_bytes(result.svg.encode('utf-8')), 'ordered_path_geometry_sha256':sha_bytes(geometry.encode()),
        'raw_skeleton_pixels':int(skeleton.sum()), 'raw_skeleton_status':'diagnostic replay of existing tracing._graph before junction collapse/pruning',
        'warnings':list(result.warnings), 'python_warnings':python_warnings, 'errors':[], 'execution':'PASS'}
    write_json(run_dir / 'metrics.json', metrics)
    return metrics, result.report


all_results = []
for entry in CONFIG['inputs']:
    folder = OUT / entry['id']
    folder.mkdir()
    raw = Path(entry['path']).read_bytes()
    assert sha_bytes(raw) == entry['sha256']
    # Preserve the frozen original byte for byte, without a Pillow save.
    (folder / 'original.png').write_bytes(raw)
    initial = rgb_distribution(raw, folder)
    runs, reports = [], []
    for repeat in (1, 2):
        try:
            metric, report = process(raw, folder / ('run-' + str(repeat)))
            runs.append(metric)
            reports.append(report)
        except Exception as error:
            (folder / ('run-' + str(repeat) + '-error.txt')).write_text(traceback.format_exc(), encoding='utf-8')
            runs.append({'execution':'FAIL', 'error':str(error)})
            reports.append({})
    repetition = {'status':'NO VERIFICADO'}
    if all(r.get('execution') == 'PASS' for r in runs):
        changed_report_fields = [k for k in sorted(set(reports[0]) | set(reports[1])) if reports[0].get(k) != reports[1].get(k)]
        repetition = {'mask_arrays_equal':runs[0]['mask_array_sha256']==runs[1]['mask_array_sha256'],
            'mask_png_bytes_equal':runs[0]['mask_png_sha256']==runs[1]['mask_png_sha256'],
            'svg_bytes_equal':runs[0]['svg_sha256']==runs[1]['svg_sha256'],
            'ordered_path_geometry_equal':runs[0]['ordered_path_geometry_sha256']==runs[1]['ordered_path_geometry_sha256'],
            'different_engine_report_fields':changed_report_fields}
        repetition['status'] = 'PASS' if all(repetition[k] for k in ['mask_arrays_equal','mask_png_bytes_equal','svg_bytes_equal','ordered_path_geometry_equal']) else 'DIFFERENT'
    record = {'id':entry['id'], 'input_sha256':entry['sha256'], 'original':initial, 'runs':runs, 'repeatability':repetition}
    write_json(folder / 'results.json', record)
    all_results.append(record)
    write_json(OUT / 'results.json', all_results)
    print(json.dumps({'id':entry['id'], 'original':initial, 'runs':runs, 'repeatability':repetition}), flush=True)

# Native SVG rasterization only: this does not participate in extraction.
chrome = Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
temporary = OUT / 'tmp'
temporary.mkdir()
render_results = []
for record in all_results:
    folder = OUT / record['id']
    svg = folder / 'run-1/strokes.svg'
    if not svg.exists():
        render_results.append({'id':record['id'], 'status':'BLOQUEADO', 'reason':'No SVG from run 1'})
        continue
    png = folder / 'svg-preview.png'
    try:
        with tempfile.TemporaryDirectory(prefix='chrome-', dir=temporary) as profile:
            assert Path(profile).resolve().is_relative_to(temporary.resolve())
            command = [str(chrome), '--headless=new', '--disable-gpu', '--no-first-run',
                '--no-default-browser-check', '--disable-background-networking', '--disable-extensions',
                '--disable-crash-reporter', '--hide-scrollbars', '--force-device-scale-factor=1',
                '--default-background-color=ffffffff', '--window-size=1254,1254',
                '--user-data-dir='+profile, '--screenshot='+str(png), svg.as_uri()]
            started = time.perf_counter()
            run = subprocess.run(command, cwd=ROOT, capture_output=True, timeout=60,
                                 creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            (folder / 'renderer.stdout.log').write_bytes(run.stdout)
            (folder / 'renderer.stderr.log').write_bytes(run.stderr)
            result = {'id':record['id'], 'command':command, 'returncode':run.returncode,
                      'seconds':time.perf_counter()-started, 'status':'PASS' if png.exists() and run.returncode==0 else 'BLOQUEADO'}
            if png.exists():
                with Image.open(png) as im:
                    result['dimensions'] = list(im.size)
                    assert im.size == (1254,1254)
            render_results.append(result)
    except Exception as error:
        render_results.append({'id':record['id'], 'status':'BLOQUEADO', 'reason':str(error)})
    write_json(OUT / 'rendering.json', render_results)
    print(json.dumps(render_results[-1]), flush=True)
print('EXTRACTION_AND_RENDERING_FINISHED', flush=True)
