from pathlib import Path
import json, hashlib, datetime
r=Path('output/validation/TS-DB-PROMPT-COMPOSITION-PILOT-001'); r.mkdir(exist_ok=True,parents=True)
s=Path('output/validation/TS-DB-PROMPT-COMPOSITION-IMPLEMENTATION-001/composicion-prompt-imagen')
records=json.loads((s/'examples/records.json').read_text(encoding='utf-8'))
for rec in records:
 if rec['id'] not in ['V21-02','V21-03','V21-05']: continue
 cid=rec['id']; d=r/cid; d.mkdir(exist_ok=True)
 clauses={c['id']:c['text'] for c in rec['clauses']}
 clauses['frame']='Square 1:1, centered full body, all extremities inside generous white margins; no cropping.'
 if cid=='V21-03':
  clauses['technical']=clauses['technical'].replace('lines and the specified solid features','lines').replace('All other surfaces','All surfaces')+' No solid dots or filled features anywhere.'
  clauses['eyes']='Both visible eyes have separately closed outer contours enclosing white sclera, distinct closed white iris regions and distinct closed white pupil regions. Make these independently colorable structures large and separated enough to read clearly.'
 if cid=='V21-05': clauses['detail']='Use restrained proportions and facial acting.'
 if cid=='V21-02': clauses['detail']='Broad shapes with only essential internal lines; no clothing, costume or tutu.'
 prompt='\n\n'.join(clauses.values())
 rec['payload']={'prompt':prompt,'transparent_background':False}; rec['execution_authorized']=True
 rec['authorization_scope']='TS-DB-PROMPT-COMPOSITION-PILOT-001: one generation, V2.1 marks experimental only'
 for c in rec['clauses']: c['text']=clauses[c['id']]
 for name,obj in [('artistic-brief.json',rec['source_artistic_decisions']),('payload.json',rec['payload']),('obligations.json',rec)]: (d/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
 (d/'prompt.txt').write_text(prompt,encoding='utf-8')
 (d/'freeze.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in d.iterdir() if f.name!='freeze.json'}},indent=2),encoding='utf-8')
(r/'adjustments.md').write_text('Campaign-only edits: framing expressed once; eye gaze retained in acting; redundant generic detail removed for V21-05; costume restriction retained for hippo. V21-03 technical clause forbids every fill and never suggests authorized marks. Source frozen briefs unchanged. Historical package untouched. No universal length target.\n',encoding='utf-8')
print('Frozen 3 cases')
