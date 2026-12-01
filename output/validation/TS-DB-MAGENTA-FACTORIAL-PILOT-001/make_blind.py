from prepare import *
from PIL import Image
rows=json.loads((O/'frozen/matrix.json').read_text());random.Random(2026120102).shuffle(rows)
manifest=[];key=[]
for i,row in enumerate(rows,1):
 id=row['id'];f=O/'calls'/id;p=f/'preservation.json'
 if not p.exists():continue
 d=json.loads(p.read_text());source=f/d['original'];blind=f'B{i:02d}';dest=O/'blind'/(blind+source.suffix);dest.write_bytes(source.read_bytes())
 im=Image.open(source).convert('RGB');im.thumbnail((512,512),Image.Resampling.LANCZOS);im.save(O/'blind'/(blind+'-512.png'))
 manifest.append({'id':blind,'subject':row['subject'],'variant':row['variant'],'image':dest.name,'view512':blind+'-512.png','sha256':sha(dest)})
 key.append({'blind_id':blind,'request_id':id,'condition':row['condition']})
dump(O/'blind/manifest.json',manifest);dump(O/'blinding-key-private.json',key)
(O/'blind/rubrics.md').write_bytes((O/'frozen/rubrics.md').read_bytes());(O/'blind/essential-features.json').write_bytes((O/'frozen/essential-features.json').read_bytes())
print('Blind first originals',len(manifest))
