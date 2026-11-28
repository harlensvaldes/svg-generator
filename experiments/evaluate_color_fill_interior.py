"""Compare the improved fill with the preserved earlier result on a new image."""
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from svg_generator import TraceOptions, convert_image

ROOT = Path('examples/referencias/estudio-parametros-mapache')


def main():
    data = (ROOT / 'trabajo-1024.png').read_bytes()
    reports = {}
    for fmt in ('png', 'svg'):
        result = convert_image(data, TraceOptions(layer='colors', color_format=fmt, color_fill_under_ink=True))
        payload = result.png if fmt == 'png' else result.svg.encode('utf-8')
        (ROOT / f'color-relleno-interior.{fmt}').write_bytes(payload)
        (ROOT / f'color-relleno-interior-{fmt}.json').write_text(json.dumps(result.report, ensure_ascii=False, indent=2), encoding='utf-8')
        reports[fmt] = {'bytes': len(payload), 'filled_pixels': result.report['colors']['filled_under_ink_pixels'],
                        'elapsed_ms': result.report['elapsed_ms']}
    source = np.asarray(Image.open(io.BytesIO(data)).convert('RGB')).astype(np.int16)
    r, g, b = source.transpose(2, 0, 1)
    orange = (r > 200) & (g > 75) & (g < 210) & (b < 65)
    orange[350:, :] = False
    orange[:, 400:] = False
    ring = ndimage.binary_dilation(orange, iterations=15) & ~orange
    ring[350:, :] = False
    ring[:, 400:] = False
    counts = {}
    for label, filename in [('previous', 'color-relleno-anterior.png'), ('interior', 'color-relleno-interior.png')]:
        rgba = np.asarray(Image.open(ROOT / filename).convert('RGBA'))
        light = rgba[:, :, :3] @ [0.299, 0.587, 0.114]
        counts[label] = int(np.count_nonzero(ring & (rgba[:, :, 3] > 0) & (light < 80)))
    report = {'ring_pixels': int(ring.sum()), 'dark_visible_pixels': counts, 'outputs': reports,
              'scope': 'Approximate orange-star ring only; not annotated ground truth.'}
    (ROOT / 'comparacion-relleno-interior.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
