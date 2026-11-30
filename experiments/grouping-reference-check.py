"""Reproduce zoning on the 15 preserved references with native SVG samples.

Use --prepare then --serve to capture samples from a browser (StrokeSelection),
then --run. Evidence stays ignored under evidence-studio-editor/grouping-check.
The input SVGs are hash-checked conversions from the unchanged tracing engine.
"""
import argparse
import base64
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
import time
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from svg_generator import TraceOptions
from svg_generator.image import prepare_image
from svg_generator.grouping import analyze_zones

ROOT = Path(__file__).resolve().parent / 'evidence-studio-editor'
OUT = ROOT / 'grouping-check'


def prepare():
    OUT.mkdir(exist_ok=True)
    entries = json.loads((ROOT / 'reference-audit-input/results.json').read_text(encoding='utf-8'))
    for i, entry in enumerate(entries, 1):
        source = (ROOT / 'references' / entry['file']).read_bytes()
        svg = (ROOT / 'reference-audit-input' / f'{i:02}.svg').read_bytes()
        assert hashlib.sha256(source).hexdigest() == entry['source_sha256']
        # The baseline recorded serialized text before Windows CRLF expansion.
        assert hashlib.sha256(svg.replace(b'\r\n', b'\n')).hexdigest() == entry['svg_sha256']
        image = prepare_image(source, TraceOptions(ink_mode='magenta'))
        Image.fromarray(np.where(image.mask, 0, 255).astype(np.uint8)).save(OUT / f'{i:02}-mask.png')
        (OUT / f'{i:02}.svg').write_bytes(svg)
        entry['index'] = i
    (OUT / 'manifest.json').write_text(json.dumps(entries, ensure_ascii=False), encoding='utf-8')


def run():
    entries = json.loads((OUT / 'manifest.json').read_text(encoding='utf-8'))
    samples = json.loads((OUT / 'samples.json').read_text(encoding='utf-8'))
    report = []
    palette = ['#b79af3', '#75c8c0', '#e5b673', '#df91b6', '#8aafe7', '#c5c779']
    for entry in entries:
        i = entry['index']
        source = (ROOT / 'references' / entry['file']).read_bytes()
        image = prepare_image(source, TraceOptions(ink_mode='magenta'))
        geometry = samples[str(i)]
        elapsed, results = [], []
        for _ in range(2):
            start = time.perf_counter()
            results.append(analyze_zones(image.rgb, image.mask, geometry))
            elapsed.append(round((time.perf_counter()-start)*1000, 2))
        assert results[0] == results[1]
        result = results[0]
        assert len(result['assignments']) == entry['stroke_count'] == len(geometry)
        assert {s['id'] for s in geometry} == set(result['assignments'])
        assert 1 <= len(result['zones']) <= 32
        svg = ET.parse(OUT / f'{i:02}.svg').getroot()
        for n, zone in enumerate(result['zones']):
            ET.SubElement(svg, '{http://www.w3.org/2000/svg}path', {
                'd': zone['path'], 'fill': palette[n % len(palette)], 'fill-opacity': '.38',
                'fill-rule': 'evenodd', 'transform': f"scale({image.width/result['grid']['width']} {image.height/result['grid']['height']})"})
        ET.ElementTree(svg).write(OUT / f'{i:02}-zones.svg', encoding='unicode')
        (OUT / f'{i:02}-analysis.json').write_text(json.dumps(result), encoding='utf-8')
        record = dict(file=entry['file'], **result['metrics'], analysis_ms=elapsed,
                      identical=True, complete=True, samples=sum(len(s['points']) for s in geometry))
        report.append(record)
        print(json.dumps(record, ensure_ascii=True), flush=True)
    (OUT / 'results.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    cards = ''.join(f'<article><h2>{r["file"]}</h2><p>{r["zones"]} zones / {r["strokes"]} strokes / {r["micro"]} micro / {r["exterior"]} exterior</p><img src="{i:02}-zones.svg"></article>' for i, r in enumerate(report, 1))
    (OUT / 'index.html').write_text('<meta charset="utf-8"><style>body{background:#222;color:#eee;font:14px system-ui;display:grid;grid-template-columns:repeat(3,1fr);gap:18px}h2{font-size:14px}img{width:100%;height:460px;object-fit:contain;background:white}article{min-width:0}</style>'+cards, encoding='utf-8')


def serve():
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(ROOT), **kwargs)

        def do_POST(self):
            if self.path not in {'/samples','/export','/browser-report'}:
                return self.send_error(404)
            length = int(self.headers.get('Content-Length', 0))
            if not 0 < length <= 32 * 1024 * 1024:
                return self.send_error(413)
            data = json.loads(self.rfile.read(length))
            if self.path == '/export':
                (OUT / 'edited-export.zip').write_bytes(base64.b64decode(data.pop('archive'),validate=True))
                (OUT / 'expected-export.json').write_text(json.dumps(data),encoding='utf-8')
            else:
                name = 'samples.json' if self.path == '/samples' else 'browser-report.json'
                (OUT / name).write_text(json.dumps(data), encoding='utf-8')
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'ok')

        def log_message(self, *_):
            pass
    ThreadingHTTPServer(('127.0.0.1', 8769), Handler).serve_forever()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--serve', action='store_true')
    parser.add_argument('--run', action='store_true')
    parser.add_argument('--verify-export', action='store_true')
    args = parser.parse_args()
    if args.prepare:
        prepare()
    if args.run:
        run()
    if args.verify_export:
        expected=json.loads((OUT/'expected-export.json').read_text(encoding='utf-8'))
        with zipfile.ZipFile(OUT/'edited-export.zip') as archive:
            name=next(n for n in archive.namelist() if n.endswith('trazos.svg'))
            svg=ET.fromstring(archive.read(name))
            paths=svg.findall('{http://www.w3.org/2000/svg}path')
            assert [p.get('id') for p in paths] == expected['ids']
            assert len({p.get('id') for p in paths}) == len(paths)
            assert all(p.get('fill')=='none' for p in paths)
            assert svg.get('viewBox') == expected['viewBox']
            print(json.dumps(dict(zip_export='PASS',paths=len(paths),viewBox=svg.get('viewBox'))))
    if args.serve:
        serve()
