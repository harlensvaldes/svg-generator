from pathlib import Path
import json, hashlib, subprocess
R=Path.cwd(); O=Path(__file__).parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def put(n,v): (O/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
skill=R/'.agents/skills/trazostudio-magenta'
expected=json.loads((R/'output/validation/TS-DB-MAGENTA-TEST-001/skill-hashes-before.json').read_text())
actual={str(p.relative_to(skill)).replace('\\','/'):sha(p) for p in skill.rglob('*') if p.is_file()}
assert actual==expected
put('skill-hashes-before.json',actual)
paths=list((R/'output/baselines').rglob('*'))+list(skill.rglob('*'))+list((R/'svg_generator').rglob('*.py'))+[R/'.codex/agents/dibujante-bocetos.toml']
put('protected-before.json',{str(p.relative_to(R)).replace('\\','/'):sha(p) for p in paths if p.is_file()})
(O/'git-before.txt').write_text(subprocess.run(['git','status','--porcelain=v1'],capture_output=True,text=True).stdout,encoding='utf-8')
session=Path('C:/Users/cvaldes/.codex/sessions/2026/12/01/rollout-2026-12-01T08-57-31-01a2309b-df39-7c02-843d-72ec39ccc44b.jsonl')
lines=session.read_text(encoding='utf-8').splitlines()
requests=[]
for i,n in enumerate([110,190,272,322,389,442],1):
 row=json.loads(lines[n-1]); text=row['payload']['content'][0]['text']
 clean=text
 for phrase in ['despues colorealo.','Después coloréala.','Después coloréalo.']: clean=clean.replace(phrase,'')
 requests.append({'id':f'DB-{i:03}','original':text,'without_coloring':clean,'source_line':n,'source_session':session.name})
put('requests.json',requests)
put('methodology-before-generation.json',{
 'date':'2026-12-01','timezone':'Europe/Paris','design':'6 subjects x 2 independently prompted variants; descriptive paired comparison, no causal attribution',
 'specialized_skill':'trazostudio-magenta only; no formatos-boceto or specialist instructions',
 'controls':'1:1, same subject/style/requested pose and expression per pair; defaults from skill when absent; no seed exposed',
 'visual_rubric':['subject/style','framing/pose/expression','magenta ink','white interiors','no fills','hollow pupils/nostrils','mouth/teeth/tongue','contour continuity','margins/extremities','density/separation','basic uniform width','advanced width hierarchy'],
 'ratings':'PASS all applicable visual checks; FAIL observed defect; NO VERIFICADO uninspectable; NO APLICA absent organ/object. RGB exact separately, never inferred visually.',
 'prompt_audit':'common template fully substituted + only selected variant; subject preserves original request; prompt omissions distinct from generated noncompliance',
 'corrections':'inspect each candidate, identify specific defects; at most 2 additional generator calls per request; retain all; stop blocked operation without evasion; select final available candidate with reasons',
 'technical':'existing convert_image, exact options from SKETCH-EXTRACTION-BASELINE-001; no tuning, no original transformations; real diagnostic mask; 8-connected components; RGB counts not semantic fill detection',
 'comparison':'basic vs historical delivered BASIC + historical extraction evidence; basic vs advanced per subject. Distinctness requires visible width hierarchy AND richer readable structure; path counts descriptive only.',
 'autocorrection_effect':'paired observed defects before/after, disclose regressions; no correction means not measured',
 'limitations':'probabilistic generator; model/seed/version not assumed; no VideoScribe certification; architect and Owner pending'})
print('Skill hashes match 5/5; pre-generation criteria saved; requests recovered.')
