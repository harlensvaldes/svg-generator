from pathlib import Path
import json, hashlib, shutil, html
from collections import Counter
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
SOURCE = Path('C:/Users/cvaldes/.codex/generated_images/01a23c09-3ff0-72c1-9c2a-ed1473f9f2f3')
FILES = [
 'exec-937934ba-bad1-415c-8058-056438786c0f.png',
 'exec-dbcddfa5-b60c-467c-b9bc-6ef5f5ed889e.png',
 'exec-8cd35904-37ec-4ccf-8abe-4d2db3ca7f45.png',
 'exec-26c4c0fe-4107-47ad-b22f-a2216c970841.png',
 'exec-83505b22-82fa-41be-bd94-4eee077ae168.png',
 'exec-3a258da7-8d89-4a77-af09-e3692cd263de.png',
 'exec-459ff3f6-423f-4ba4-9265-19bcae525996.png',
 'exec-7cba22b6-430d-4c12-9ab8-ab59976c143a.png',
]
cases = json.loads((OUT/'cases.json').read_text(encoding='utf-8'))
records = []
sheet = Image.new('RGB', (840, 4*450), 'white')
faces = Image.new('RGB', (4*420, 2*440), 'white')
draw = ImageDraw.Draw(sheet)
face_draw = ImageDraw.Draw(faces)
sections = []
for i, (case, filename) in enumerate(zip(cases, FILES)):
    src = SOURCE/filename
    dst = OUT/(case['id']+'.png')
    shutil.copyfile(src, dst)
    digest = hashlib.sha256(dst.read_bytes()).hexdigest()
    assert digest == hashlib.sha256(src.read_bytes()).hexdigest()
    im = Image.open(dst).convert('RGBA')
    rgb = im.convert('RGB')
    counts = Counter(rgb.getdata())
    # Diagnostic color selector only; not the TrazoStudio extraction engine.
    mask = Image.new('L', im.size)
    mask.putdata([255 if r>150 and b>150 and g<150 else 0 for r,g,b in rgb.getdata()])
    bbox = mask.getbbox()
    box = (240,0,1000,550) if case['subject']=='boy' else (380,0,1254,900)
    box = (box[0],box[1], min(box[2],im.width), min(box[3],im.height))
    crop = rgb.crop(box)
    crop.save(OUT/(case['id']+'.face.png'))
    records.append({'id':case['id'], 'source':str(src), 'file':dst.name, 'sha256':digest,
      'width':im.width,'height':im.height, 'square':im.width==im.height,
      'alpha_extrema':im.getchannel('A').getextrema(), 'exact_magenta_pixels':counts[(255,0,255)],
      'exact_white_pixels':counts[(255,255,255)], 'most_common_rgb':counts.most_common(5),
      'diagnostic_ink_bbox':bbox, 'diagnostic_selector':'r>150 and b>150 and g<150; diagnostic only, not extraction or acceptance threshold',
      'margins_px':[bbox[0],bbox[1],im.width-bbox[2],im.height-bbox[3]],
      'face_crop_xyxy':box, 'crop_resampling':'none; exact native pixels', 'crop_parent_sha256':digest})
    thumb = rgb.copy(); thumb.thumbnail((410,410), Image.Resampling.LANCZOS)
    x=(i%2)*420; y=(i//2)*450
    draw.text((x+10,y+8), case['id'], fill='black')
    sheet.paste(thumb,(x+(420-thumb.width)//2,y+32))
    thumb=crop.copy(); thumb.thumbnail((410,400),Image.Resampling.LANCZOS)
    x=(i%4)*420; y=(i//4)*440
    face_draw.text((x+8,y+8),case['id'],fill='black')
    faces.paste(thumb,(x+5,y+32))
    sections.append('<article><h2>'+html.escape(case['id'])+'</h2><a href="'+dst.name+'"><img src="'+dst.name+'"></a><p><a href="'+case['id']+'.prompt.txt">Prompt exacto</a> · <a href="'+case['id']+'.face.png">Detalle facial</a></p></article>')
sheet.save(OUT/'comparison.png')
faces.save(OUT/'faces-comparison.png')
(OUT/'measurements.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
(OUT/'gallery.html').write_text('<!doctype html><html lang="es"><meta charset="utf-8"><title>Prueba Doodle</title><style>body{font:16px system-ui;max-width:1200px;margin:32px auto;padding:16px;color:#242424;background:#f5f5f5}main{display:grid;grid-template-columns:1fr 1fr;gap:20px}article{background:white;padding:16px;border:1px solid #ddd}h2{font-size:18px}img{width:100%;height:auto}a{color:#783071}@media(max-width:650px){main{grid-template-columns:1fr}}</style><h1>Doodle: perfil actual y propuesta</h1><p>Izquierda: actual. Derecha: candidato. Una generación por caso; prueba exploratoria. Perfil activo sin cambios.</p><p><a href="review.md">Lectura y límites</a> · <a href="candidate.md">Texto candidato</a></p><main>'+''.join(sections)+'</main></html>',encoding='utf-8')
source_hashes=json.loads((OUT/'source-hashes.json').read_text(encoding='utf-8'))
unchanged=all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==v for p,v in source_hashes.items())
assert unchanged
assert len(records)==8
print(json.dumps({'originals':len(records),'source_files_unchanged':unchanged,'measurements':[{'id':r['id'],'size':[r['width'],r['height']],'magenta':r['exact_magenta_pixels'],'white':r['exact_white_pixels'],'margins':r['margins_px']} for r in records]},indent=2))
