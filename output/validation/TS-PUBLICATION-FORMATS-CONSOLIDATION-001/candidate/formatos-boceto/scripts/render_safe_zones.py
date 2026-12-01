"""Render the safe-zone library as simple SVG references (no images are generated).

    python render_safe_zones.py            # writes ../assets/safe-zones/<zone-id>.svg
Each file shows the canvas, the unsafe strips in red and the safe rectangle outlined:
green = organic, orange dashed = advertising reference only. Coordinates are normalised,
so the picture is valid at any resolution.
"""
import argparse
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from resolve_format import ASSETS, load_assets, parse_ratio  # noqa: E402

PANEL = 360


def canvas_ratio(zone, catalog):
    if zone.get('reference_canvas'):
        return zone['reference_canvas']['width'], zone['reference_canvas']['height']
    first = next((p for p in catalog['presets'] if p['id'] in zone.get('applies_to', [])), None)
    return parse_ratio(first['aspect_ratio']) if first else (1, 1)


def render(zone, catalog):
    rw, rh = canvas_ratio(zone, catalog)
    width = PANEL if rw <= rh else PANEL * 1.6
    height = round(width * rh / rw)
    width = round(width)
    top, bottom = 46, 70
    organic = zone['context'] == 'organic'
    colour = '#1b8a3b' if organic else '#d9780f'
    x0, y0, x1, y1 = zone['safe_rect']
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width + 20}" height="{height + top + bottom}" '
           f'viewBox="0 0 {width + 20} {height + top + bottom}" font-family="Arial, sans-serif" font-size="11">',
           f'<title>{escape(zone["id"])}</title>',
           f'<text x="10" y="18" font-size="13" font-weight="bold">{escape(zone["id"])}</text>',
           f'<text x="10" y="34" fill="#444">{zone["context"].upper()} · {escape(zone["basis"])}'
           f'{" · ADS ONLY, reference" if not organic else ""}</text>',
           f'<g transform="translate(10 {top})">',
           f'<rect width="{width}" height="{height}" fill="#fff" stroke="#888"/>']
    for strip in zone.get('unsafe', []):
        a, b, c, d = strip['rect']
        out.append(f'<rect x="{a * width:.1f}" y="{b * height:.1f}" width="{(c - a) * width:.1f}" height="{(d - b) * height:.1f}" '
                   f'fill="#d33" fill-opacity="0.18"/>')
    dash = '' if organic else ' stroke-dasharray="6 4"'
    out.append(f'<rect x="{x0 * width:.1f}" y="{y0 * height:.1f}" width="{(x1 - x0) * width:.1f}" height="{(y1 - y0) * height:.1f}" '
               f'fill="none" stroke="{colour}" stroke-width="2"{dash}/>')
    out.append('</g>')
    pct = f'safe rect x {x0:.1%}–{x1:.1%}, y {y0:.1%}–{y1:.1%}'
    out.append(f'<text x="10" y="{height + top + 18}" fill="#222">{escape(pct)}</text>')
    if zone.get('reference_canvas'):
        c = zone['reference_canvas']
        out.append(f'<text x="10" y="{height + top + 33}" fill="#555">stated on {c["width"]}×{c["height"]} px</text>')
    out.append(f'<text x="10" y="{height + top + 48}" fill="#555">red = unsafe; normalised coordinates, resolution independent</text>')
    out.append('</svg>')
    return '\n'.join(out) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog')
    parser.add_argument('--out', type=Path, default=ASSETS / 'safe-zones')
    args = parser.parse_args(argv)
    catalog = load_assets(args.catalog)[0]
    args.out.mkdir(parents=True, exist_ok=True)
    for zid, zone in catalog['safe_zone_library'].items():
        (args.out / f'{zid}.svg').write_text(render(zone, catalog), encoding='utf-8')
    print(f'{len(catalog["safe_zone_library"])} SVG files written to {args.out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
