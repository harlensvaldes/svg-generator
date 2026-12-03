from pathlib import Path
import json, hashlib, subprocess, re
from datetime import datetime,timezone
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
before=json.loads((OUT/'prestate.json').read_text(encoding='utf-8'))
changed=[];missing=[]
for rel,h in before['protected'].items():
 p=ROOT/rel
 if not p.exists():missing.append(rel)
 elif sha(p)!=h:changed.append(rel)
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
status=subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True)
sources=json.loads((OUT/'extraction-summary.json').read_text(encoding='utf-8'))
source_checks=[{'case':s['id'],'path':s['source'],'matches_extracted_source':sha(Path(s['source']))==s['source_sha256']} for s in sources]
links=[]
for doc in OUT.glob('*.md'):
 for target in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf-8')):
  if target.startswith(('https:','http:','#','plugin:','skill:')):continue
  target=target.strip('<>').split('#')[0]
  if not (doc.parent/target).exists():links.append({'document':doc.name,'target':target})
result={'utc':datetime.now(timezone.utc).isoformat(),'protected_files_checked':len(before['protected']),'changed':changed,'missing':missing,'git_head_before':before['git_head'],'git_head_after':head,'head_unchanged':head==before['git_head'],'originals':source_checks,'git_status_short':status,'broken_local_document_links':links,'scope_note':'Hashes cover pre-existing protected set; generated evidence is outside that set. No claims about unrelated untracked files.'}
(OUT/'preservation-check.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
manifest=[{'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='artifact-manifest.json']
(OUT/'artifact-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='git_status_short'},indent=2));print(status);print('Artifacts:',len(manifest))
if changed or missing or not result['head_unchanged'] or not all(c['matches_extracted_source'] for c in source_checks):raise SystemExit(1)
