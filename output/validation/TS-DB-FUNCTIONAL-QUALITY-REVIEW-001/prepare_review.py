"""Read historical evidence, normalize alleged failures; never rewrites the pilot."""
from pathlib import Path
import json,hashlib,subprocess,re
O=Path(__file__).resolve().parent;R=O.parents[2]
P=R/'output/validation/TS-DB-MAGENTA-FACTORIAL-PILOT-001'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def snapshot():
 files={}
 for name in ['svg_generator','studio','tests','.agents','.codex','output/baselines','output/imagegen','output/validation']:
  for p in (R/name).rglob('*'):
   if p.is_file() and O not in p.parents and '__pycache__' not in p.parts:files[p.relative_to(R).as_posix()]=sha(p)
 return files
def group(criterion,note):
 n=note.lower()
 if criterion=='colorable_regions':
  if any(k in n for k in ['ceja','banda','cuna','cuña']):return 'eyebrows'
  if any(k in n for k in ['mancha','manto','pelaje']):return 'coat_regions'
 if criterion=='artistic_fidelity' and any(k in n for k in ['fosa','nasal','nariz']):return 'nostrils'
 return criterion
if __name__=='__main__':
 assert not (O/'history-index.json').exists(),'Do not overwrite a prepared review'
 (O/'reviews').mkdir(exist_ok=True);(O/'gallery').mkdir(exist_ok=True)
 dump(O/'protected-before.json',snapshot());(O/'head-before.txt').write_text(subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True))
 a={x['id']:x for x in load(P/'reviews/reviewer-a.json')['images']};b={x['id']:x for x in load(P/'reviews/reviewer-b.json')['images']};adj={x['id']:x for x in load(P/'reviews/adjudication.json')['entries']};tech={x['id']:x for x in load(P/'reviews/technical-review.json')['entries']}
 rows=[x for x in load(P/'results-by-request.json') if x['evaluation']]
 extra={'B03':'nostrils','B04':'coat_regions','B07':'nostrils','B08':'pupils','B10':'line_width','B11':'line_width','B17':'nostrils','B23':'mouth_cavity','B24':'line_width'}
 inventory=[];index=[]
 for row in rows:
  id=row['id'];bid=row['blind_id'];events={}
  for reviewer,source in [('A',a[bid]),('B',b[bid])]:
   for criterion,v in source['criteria'].items():
    if not any(v.get(k)=='FAIL' for k in ['status','status_C0','status_C1']):continue
    g=group(criterion,v.get('note',''));events.setdefault(g,{'criterion_group':g,'historical_reports':[]})['historical_reports'].append({'reviewer':reviewer,'criterion':criterion,**v,'source_file':f'reviews/reviewer-{reviewer.lower()}.json','json_id':bid})
  if bid in adj:
   g=extra[bid];events.setdefault(g,{'criterion_group':g,'historical_reports':[]})['historical_reports'].append({'reviewer':'C-adjudication','criterion':g,'status_C0':adj[bid]['c0_graphic'],'status_C1':adj[bid]['c1_graphic'],'note':adj[bid]['reason'],'source_file':'reviews/adjudication.json','json_id':bid})
  pres=load(P/'calls'/id/'preservation.json');f=P/'processing'/id
  for n,(g,event) in enumerate(sorted(events.items()),1):
   event.update(defect_id=f'{id}-D{n:02d}',request_id=id,blind_id=bid,subject=row['subject'],variant=row['variant'],historical_final={'C0':row['evaluation']['c0_graphic'],'C1':row['evaluation']['c1_graphic']},source_original=str((P/'calls'/id/pres['original']).relative_to(R)),source_svg=str((f/'strokes.svg').relative_to(R)),source_preview=str((f/'strokes-preview.png').relative_to(R)))
   inventory.append(event)
  entry={'id':id,'blind_id':bid,'subject':row['subject'],'variant':row['variant'],'condition':row['condition'],'historical':row['evaluation'],'historical_A':{k:a[bid][k] for k in ['c0_graphic','c1_graphic','functional_graphic']},'historical_B':{k:b[bid][k] for k in ['c0_graphic','c1_graphic','functional_graphic']},'alleged_defect_ids':[v['defect_id'] for v in events.values()],'technical':row['technical'],'technical_review':tech[bid],'original':str((P/'calls'/id/pres['original']).relative_to(R)),'svg':str((f/'strokes.svg').relative_to(R)),'preview':str((f/'strokes-preview.png').relative_to(R)),'original_sha256':sha(P/'calls'/id/pres['original']),'svg_sha256':sha(f/'strokes.svg')}
  index.append(entry)
 dump(O/'historical-allegations.json',inventory);dump(O/'history-index.json',index)
 for subject in ['LION','DRUID','DALMATIAN']:
  dump(O/(subject.lower()+'-input.json'),{'source':'Only the22 archived originals/SVGs and historical evidence, no generation or engine rerun','images':[x for x in index if x['subject']==subject],'allegations':[x for x in inventory if x['subject']==subject]})
 print(json.dumps({'images':len(index),'historical_graphic_fail_images':sum(x['historical']['c1_graphic']=='FAIL' for x in index),'alleged_physical_groups':len(inventory),'protected_files':len(load(O/'protected-before.json'))}))
