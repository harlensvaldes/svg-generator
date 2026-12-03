"""Read-only product investigation; writes isolated experimental artifacts."""
import sys, io, json, hashlib
from pathlib import Path
from dataclasses import replace
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from svg_generator import TraceOptions, convert_image
from svg_generator.image import prepare_image
from svg_generator.color_regions import color_png, _color_selection
from svg_generator.svg import serialize

OUT = Path(__file__).resolve().parent
source = ROOT/'outputs/dragon-avanzado/dragon-plano-celshading.png'
data = source.read_bytes()
opts = TraceOptions(ink_mode='magenta', stroke_color='#000000')
p = prepare_image(data, opts)
fg, ink, *_ = _color_selection(p, 'auto')
Image.fromarray(p.mask.astype('uint8')*255).save(OUT/'mask.png')
Image.fromarray(fg.astype('uint8')*255).save(OUT/'foreground.png')
(OUT/'source.png').write_bytes(data)
for fill in (False, True):
    png, report = color_png(p, fill_under_ink=fill)
    (OUT/('color-fill.png' if fill else 'color.png')).write_bytes(png)
reports = {}
for name, prepared, options in [
    ('baseline', p, opts),
    ('no-simplify', p, replace(opts, simplify_tolerance=0)),
    ('mask-geometry', replace(p, gray=np.where(p.mask, 0, 255).astype('float32'), ink_luminance=0), opts),
]:
    r = convert_image(data, options, _prepared=prepared)
    (OUT/f'{name}.svg').write_text(r.svg, encoding='utf-8')
    reports[name] = r.report
    print(name, len(r.strokes), flush=True)
    if name == 'baseline':
        for extra in (1,2,3):
            widened=tuple(replace(s,width=s.width+extra) for s in r.strokes)
            (OUT/f'widen-{extra}.svg').write_text(serialize(widened,p.width,p.height,opts.simplify_tolerance),encoding='utf-8')

# Same magenta geometry, different surrounding color. Isolate luminance influence.
synthetic = {}
for name, rgb in [('yellow',(255,235,0)),('green',(55,190,40)),('cyan',(0,220,220)),('darkgreen',(0,90,25))]:
    im = Image.new('RGB',(180,120),rgb)
    d=ImageDraw.Draw(im)
    d.line([(20,60),(160,60)],fill=(255,0,255),width=7)
    buf=io.BytesIO(); im.save(buf,format='PNG'); raw=buf.getvalue()
    sp=prepare_image(raw,opts)
    r=convert_image(raw,opts,_prepared=sp)
    (OUT/f'synthetic-{name}.svg').write_text(r.svg,encoding='utf-8')
    fixed=convert_image(raw,opts,_prepared=replace(sp,gray=np.where(sp.mask,0,255).astype('float32'),ink_luminance=0))
    synthetic[name]={'mask_sha256':hashlib.sha256(sp.mask.tobytes()).hexdigest(),
        'mask_geometry_svg_sha256':hashlib.sha256(fixed.svg.encode()).hexdigest(),
        'widths':[s.width for s in r.strokes], 'start_end':[[s.start,s.end] for s in r.strokes]}

metadata={'source':source.relative_to(ROOT).as_posix(),'source_sha256':hashlib.sha256(data).hexdigest(),
    'options':reports['baseline']['options'],'reports':reports,'synthetic':synthetic,
    'scope':'Reproduction with default magenta options; live session settings unavailable.'}
(OUT/'generation.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
print(json.dumps(synthetic,indent=2))
