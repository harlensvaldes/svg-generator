from pathlib import Path
from PIL import Image
import json, hashlib, shutil, html
from collections import Counter
r=Path('output/validation/TS-DB-PROMPT-COMPOSITION-PILOT-001')
ids=['V21-02','V21-03','V21-05','A','B']; measurements=[]
for cid in ['A','B']:
 d=r/cid; rec=json.loads((r/'new-briefs'/f'{cid}.json').read_text(encoding='utf-8'))
 for name,obj in [('artistic-brief.json',rec['artistic_decisions']),('payload.json',rec['payload']),('obligations.json',rec)]: (d/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
 (d/'prompt.txt').write_text(rec['payload']['prompt'],encoding='utf-8')
for cid in ids:
 d=r/cid; im=Image.open(d/'original.png').convert('RGB'); counts=Counter(im.getdata()); mask=im.point(lambda v:v); coords=[(i%im.width,i//im.width) for i,(red,g,b) in enumerate(im.getdata()) if red>150 and b>150 and g<120]; x,y=zip(*coords)
 measurements.append({'id':cid,'dimensions':list(im.size),'sha256':hashlib.sha256((d/'original.png').read_bytes()).hexdigest(),'dominant_colors':[{'rgb':list(c),'pixels':n} for c,n in counts.most_common(5)],'exact_magenta_pixels':counts[(255,0,255)],'exact_white_pixels':counts[(255,255,255)],'diagnostic_magenta_bbox':[min(x),min(y),max(x),max(y)],'margins_px':[min(x),min(y),im.width-1-max(x),im.height-1-max(y)],'mask_definition':'R>150 B>150 G<120; diagnostic only, not extraction or acceptance threshold'})
 payload=json.loads((d/'payload.json').read_text(encoding='utf-8')); assert payload['prompt']==(d/'prompt.txt').read_text(encoding='utf-8'); assert set(payload)=={'prompt','transparent_background'}
 ledger=json.loads((r/'generation-ledger.json').read_text(encoding='utf-8')); assert payload==next(v['payload'] for v in ledger if v['id']==cid)
 assert hashlib.sha256(Path(next(v['source'] for v in ledger if v['id']==cid)).read_bytes()).hexdigest()==measurements[-1]['sha256']
(r/'measurements.json').write_text(json.dumps(measurements,indent=2),encoding='utf-8')
style='<style>body{font:18px system-ui;background:#f4f3f0;color:#242424;margin:32px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:24px}figure{margin:0;background:white;padding:16px}img{width:100%;height:auto}figcaption{padding:10px}h1{font-size:26px}</style>'
(r/'gallery-blind.html').write_text('<!doctype html><meta charset="utf-8"><title>Galería piloto</title>'+style+'<h1>Galería piloto — cinco originales</h1><p>Una generación por caso. Sin premisas ni evaluaciones.</p><main>'+''.join(f'<figure><img src="{cid}/original.png" alt="Caso {i+1}"><figcaption>Caso {i+1}</figcaption></figure>' for i,cid in enumerate(ids))+'</main>',encoding='utf-8')
(r/'historical').mkdir(exist_ok=True)
for cid in ids[:3]: shutil.copyfile(Path('output/experiments/doodle-direction-20261203/v2.1/evaluation-01')/f'{cid}.png',r/'historical'/f'{cid}.png')
(r/'comparison.html').write_text('<!doctype html><meta charset="utf-8"><title>Comparación</title>'+style+'<h1>Antecedente / piloto</h1>'+''.join(f'<h2>{cid}</h2><main><figure><img src="historical/{cid}.png"><figcaption>Antecedente V2.1</figcaption></figure><figure><img src="{cid}/original.png"><figcaption>Piloto</figcaption></figure></main>' for cid in ids[:3]),encoding='utf-8')
print(json.dumps(measurements,indent=2))

