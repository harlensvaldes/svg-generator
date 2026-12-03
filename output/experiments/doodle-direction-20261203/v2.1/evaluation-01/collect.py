from pathlib import Path
from collections import Counter
import hashlib, json, shutil
from PIL import Image

OUT = Path(__file__).resolve().parent
ledger = json.loads((OUT/'generation-ledger.json').read_text(encoding='utf-8'))
cases = json.loads((OUT/'cases.json').read_text(encoding='utf-8'))
assert len(ledger) == len(cases) == 6
assert [x['id'] for x in ledger] == [x['id'] for x in cases]
measurements, cards = [], []
for entry in ledger:
    source = Path(entry['source'])
    target = OUT / (entry['id']+'.png')
    if target.exists():
        assert target.read_bytes() == source.read_bytes()
    else:
        shutil.copyfile(source, target)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    assert digest == hashlib.sha256(source.read_bytes()).hexdigest()
    with Image.open(target) as im:
        rgba = im.convert('RGBA')
        rgb = rgba.convert('RGB')
        colors = Counter(rgb.getdata())
        mask = Image.new('L', im.size)
        mask.putdata([255 if r>150 and b>150 and g<150 else 0 for r,g,b in rgb.getdata()])
        bbox = mask.getbbox()
        measurements.append({'id':entry['id'], 'original':str(source), 'copy':target.name,
          'sha256':digest, 'size':list(im.size), 'source_mode':im.mode,
          'alpha_extrema':rgba.getchannel('A').getextrema(),
          'exact_magenta_pixels':colors[(255,0,255)], 'exact_white_pixels':colors[(255,255,255)],
          'top_rgb':colors.most_common(5), 'diagnostic_ink_bbox':bbox,
          'margins_ltrb':[bbox[0],bbox[1],im.width-bbox[2],im.height-bbox[3]] if bbox else None,
          'diagnostic_selector':'R>150 B>150 G<150; diagnostic only, not extraction or conformity threshold'})
    cards.append(f'<article><h2>{entry["id"]}</h2><a href="{target.name}"><img src="{target.name}" alt="{entry["id"]}"></a></article>')
(OUT/'measurements.json').write_text(json.dumps(measurements,indent=2),encoding='utf-8')
(OUT/'gallery-blind.html').write_text('<!doctype html><html lang="es"><meta charset="utf-8"><title>Doodle V2.1 — seis casos</title><style>body{font:16px system-ui;max-width:1300px;margin:30px auto;padding:16px;background:#f7f7f7;color:#222}main{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}article{padding:16px;background:white}img{width:100%;height:auto}h2{font-size:18px}@media(max-width:700px){main{grid-template-columns:1fr}}</style><h1>Doodle V2.1 — seis casos</h1><p>Originales de la primera y única generación de cada caso. Presentación sin premisas ni valoraciones.</p><main>'+''.join(cards)+'</main></html>',encoding='utf-8')
print(json.dumps({'originals_saved':len(measurements),'measurements':measurements},indent=2))
