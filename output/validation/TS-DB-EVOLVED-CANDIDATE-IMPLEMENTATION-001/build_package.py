from pathlib import Path
import hashlib,json,shutil
root=Path.cwd(); p=root/'output/candidates/dibujante-bocetos-1.1.0-rc.1'; e=root/'output/validation/TS-DB-EVOLVED-CANDIDATE-IMPLEMENTATION-001'
protected={}
for base in ['.agents','.codex','svg_generator','src','scripts','tests','docs']:
 d=root/base
 if d.exists():
  for f in d.rglob('*'):
   if f.is_file() and '__pycache__' not in f.parts: protected[str(f.relative_to(root))]=hashlib.sha256(f.read_bytes()).hexdigest()
(e/'protected-before.json').write_text(json.dumps(protected,indent=2),encoding='utf-8')
lock=[]
for skill in ['estilos-ilustracion','estilos-coloreado','formatos-boceto','trazostudio-magenta','validacion-boceto','composicion-prompt-imagen']:
 src=root/'.agents/skills'/skill
 if skill=='composicion-prompt-imagen': src=root/'output/validation/TS-DB-PROMPT-COMPOSITION-IMPLEMENTATION-001'/skill
 dst=p/'.agents/skills'/skill
 shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc'),dirs_exist_ok=False)
 files={str(f.relative_to(src)).replace('\\','/'):hashlib.sha256(f.read_bytes()).hexdigest() for f in src.rglob('*') if f.is_file() and '__pycache__' not in f.parts and f.suffix!='.pyc'}
 import re
 version=re.search(r'version:\s*["\x27]?([^"\x27\s]+)',(src/'SKILL.md').read_text(encoding='utf-8')).group(1)
 lock.append({'name':skill,'version':version,'source':str(src.relative_to(root)).replace('\\','/'),'target':str(dst.relative_to(p)).replace('\\','/'),'source_files_sha256':files,'compatibility':'See docs/modes.md and CORE.md; immutable dependency except declared candidate catalog overlay'})
(p/'scripts').mkdir(exist_ok=True); (p/'docs').mkdir(exist_ok=True); (p/'tests').mkdir(exist_ok=True); (p/'.codex/agents').mkdir(parents=True,exist_ok=True)
shutil.copyfile(root/'scripts/resolve_style_catalogs.py',p/'scripts/resolve_style_catalogs.py')
shutil.copyfile(root/'docs/hito-3-catalogos-estilos.md',p/'docs/hito-3-catalogos-estilos.md')
shutil.copyfile(root/'output/experiments/doodle-direction-20261203/v2.1/candidate-consolidated.md',p/'docs/doodle-v2.1.md')
shutil.copyfile(root/'output/experiments/doodle-direction-20261203/v2.1/compact-marks-contract.md',p/'docs/marks-v2.1-experimental.md')
cat=p/'.agents/skills/estilos-ilustracion/catalogo.json'; c=json.loads(cat.read_text(encoding='utf-8')); c['version']='0.1.0-doodle-v2.1-rc.1'
for style in c['styles']:
 if style['id']=='doodle':
  style['guidance']='Use accepted Doodle V2.1 artistic direction: personality and intention before geometry; selective exaggeration, expressive simplicity and readable acting. Invent a specific comic premise only when humor is requested; preserve explicit constraints. No technical MARK permission follows from this style.'
  style['direction_reference']='docs/doodle-v2.1.md'
cat.write_text(json.dumps(c,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(p/'dependencies.lock.json').write_text(json.dumps({'candidate':'dibujante-bocetos 1.1.0-rc.1','dependencies':lock,'overlays':{'.agents/skills/estilos-ilustracion/catalogo.json':{'version':c['version'],'reason':'Accepted artistic direction only; no MARK activation','sha256':hashlib.sha256(cat.read_bytes()).hexdigest()}},'reused_resolver':{'path':'scripts/resolve_style_catalogs.py','source':'scripts/resolve_style_catalogs.py','sha256':hashlib.sha256((p/'scripts/resolve_style_catalogs.py').read_bytes()).hexdigest()}},ensure_ascii=False,indent=2),encoding='utf-8')
