"""Resolve the mandate's natural-language requests with the candidate and archive the contracts.

Case 9 reuses the existing karate-turtle derivative of TS-PUBLICATION-FORMATS-001 (no image is generated):
its ink envelope is measured; face and feet regions are declared from visual inspection of that file.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'candidate' / 'formatos-boceto'
sys.path.insert(0, str(SKILL / 'scripts'))
import resolve_format as rf  # noqa: E402

OUT = ROOT / 'examples'
FIXTURE = ROOT.parent / 'TS-PUBLICATION-FORMATS-001' / 'examples' / 'turtle-9x16.png'
FACE, FEET = [375, 360, 735, 700], [95, 1380, 921, 1532]  # declared regions on the 1026x1824 fixture
catalog, sources, caps = rf.load_assets()

REQUESTS = [
    ('Una tortuga karateka para YouTube Shorts', {}),
    ('Una jirafa para Instagram', {}),
    ('Un conejo cocinero para TikTok', {}),
    ('Una animación MP4 Full HD', {}),
    ('Una ilustración para una presentación 16:9', {}),
    ('Un personaje para YouTube Shorts en formato horizontal 1920×1080', {}),
    ('Una miniatura de YouTube', {}),
    ('Una ilustración con formato personalizado 7:5', dict(ratio='7:5')),
    ('Una tortuga karateka para YouTube Shorts (rostro dentro, pies fuera)', dict(file_format='mp4')),
    ('Una publicación para Mastodon', {}),
    ('Un vídeo 4K', {}),
    ('MP4 Full HD para YouTube', {}),
    ('Full HD vertical', {}),
    ('Un Reel de Instagram 1080x1080', {}),
]


def slug(text):
    return ''.join(c if c.isalnum() else '-' for c in rf.normalize(text)).strip('-')[:48]


def summary(c):
    comp = c['compliance']
    exp = c.get('export') or {}
    t, n = exp.get('target'), exp.get('achievable_now')
    return (c['resolution']['status'], c['resolution'].get('preset_id') or '—', (c.get('composition') or {}).get('aspect_ratio', '—'),
            f"{t['width']}×{t['height']} ({t['basis']})" if t else '—',
            (f"{n['width']}×{n['height']}" if n.get('width') else 'tamaño del boceto') if n else '—',
            comp['obligations']['status'], comp['environment']['status'], comp['data_verification']['status'],
            len(comp['composition_warnings']), len(comp['preferences']))


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    rows = []
    for i, (text, kw) in enumerate(REQUESTS, 1):
        c = rf.resolve(text, catalog, sources, caps, **kw)
        if i == 9:
            ink = np.array(Image.open(FIXTURE).convert('RGB')).astype(int)
            ys, xs = np.where(ink.sum(2) < 720)
            bbox = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
            rf.attach_composition(c, [ink.shape[1], ink.shape[0]], ink_bbox=bbox, essential={'rostro': FACE, 'pies': FEET})
        (OUT / f'{i:02d}-{slug(text)}.json').write_text(json.dumps(c, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
        rows.append((text,) + summary(c))
    lines = ['# Contratos resueltos (0.3.0-rc.1)', '', 'Generado por `tools/run_examples.py`; cada contrato completo está en su JSON.', '',
             '| # | Petición | Estado | Preset | Relación | Objetivo | Alcanzable hoy | Obligaciones | Entorno | Datos | Avisos | Prefs |',
             '|---|---|---|---|---|---|---|---|---|---|---|---|']
    lines += [f'| {i} | ' + ' | '.join(str(v) for v in r) + ' |' for i, r in enumerate(rows, 1)]
    nine = json.loads((OUT / f'09-{slug(REQUESTS[8][0])}.json').read_text(encoding='utf-8'))
    lines += ['', '## Caso 9: rostro dentro, pies fuera', '',
              f'Fixture existente `TS-PUBLICATION-FORMATS-001/examples/turtle-9x16.png` (1026×1824). Regiones declaradas: rostro {FACE}, pies {FEET}.', '']
    lines += [f"- `{w['id']}` ({w['severity']}): {w['detail']}" for w in nine['compliance']['composition_warnings']]
    lines += ['', f"Obligaciones: **{nine['compliance']['obligations']['status']}**, sin cambios por las advertencias.", '']
    (OUT / 'README.md').write_text('\n'.join(lines), encoding='utf-8')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
