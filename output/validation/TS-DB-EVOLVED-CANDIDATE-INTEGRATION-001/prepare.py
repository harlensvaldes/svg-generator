from pathlib import Path
import hashlib,json,shutil,re,subprocess
root=Path.cwd(); e=root/'output/validation/TS-DB-EVOLVED-CANDIDATE-INTEGRATION-001'; candidate=root/'output/candidates/dibujante-bocetos-1.1.0-rc.1'
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
manifest=json.loads((candidate/'SHA256SUMS.json').read_text(encoding='utf-8')); assert all(sha(candidate/k)==v for k,v in manifest.items())
backup=e/'backup'; backup.mkdir(exist_ok=True)
# Preserve the actual installed drawing environment, not the historical pure 1.0.0 distribution.
lock=json.loads((candidate/'dependencies.lock.json').read_text(encoding='utf-8'))
backup_roots=['.codex','agents','docs/hito-3-catalogos-estilos.md','scripts/resolve_style_catalogs.py']+[d['target'] for d in lock['dependencies'] if (root/d['target']).exists()]
backup_files={}
for rel in backup_roots:
 source=root/rel
 for f in ([source] if source.is_file() else source.rglob('*')):
  if f.is_file() and '__pycache__' not in f.parts:
   name=f.relative_to(root).as_posix(); dst=backup/name; dst.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(f,dst); backup_files[name]=sha(f)
protected={}
for rel in ['.codex','.agents','agents','docs','scripts','tests','src','svg_generator']:
 d=root/rel
 if d.exists():
  for f in d.rglob('*'):
   if f.is_file() and '__pycache__' not in f.parts: protected[f.relative_to(root).as_posix()]=sha(f)
(e/'prestate.json').write_text(json.dumps({'actual_installation':'dibujante-bocetos base 1.0.0 plus experimental Hito 3; not pure historical 1.0.0','root':str(root),'backup_files':backup_files,'protected_files':protected,'candidate_manifest':manifest,'candidate_zip_sha256':sha(candidate.parent/(candidate.name+'.zip')),'versions':{d['name']:d['version'] for d in lock['dependencies'] if (root/d['target']).exists()},'shared_dependency_review':{'drawing_profile':'.codex/agents/dibujante-bocetos.toml','other_profile':'.codex/agents/organizador-trazos.toml','organizer_declared_skills':['inspeccion-trazos','organizador-estudio','validacion-secuencia'],'overlap_with_drawing_skills':[]}},ensure_ascii=False,indent=2),encoding='utf-8')
(e/'git-status-before.txt').write_text(subprocess.run(['git','status','--short'],capture_output=True,text=True).stdout,encoding='utf-8')
(e/'tracked-local-diff-before.patch').write_bytes(subprocess.run(['git','diff','--binary'],capture_output=True).stdout)
stage=e/'staged'; stage.mkdir(exist_ok=True)
def put(rel,data):
 f=stage/rel; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(data if isinstance(data,bytes) else data.encode('utf-8'))
def routes(s):
 for name in ['modes.md','record.md','doodle-v2.1.md','marks-v2.1-experimental.md']:
  s=s.replace('docs/'+name,'docs/dibujante-bocetos/'+name)
 return s
# Existing exact dependencies need no rewrite; install only missing files and the approved artistic overlay.
for dep in lock['dependencies']:
 for rel,h in dep['source_files_sha256'].items():
  name=dep['target']+'/'+rel; source=candidate/name; target=root/name
  if name=='.agents/skills/estilos-ilustracion/catalogo.json':
   put(name,routes(source.read_text(encoding='utf-8')))
  elif target.exists():
   assert sha(target)==sha(source), 'Unexpected local dependency drift: '+name
  else: put(name,source.read_bytes())
# Resolve only deployment paths and scope language; preserve the candidate's behavior/version.
core=routes((candidate/'CORE.md').read_text(encoding='utf-8'))
core=core.replace('— candidato aislado','— candidato integrado en TrazoStudio')
core=core.replace('Esta configuración solo se selecciona en el entorno candidato; nunca edites o reemplaces la configuración del proyecto padre.','Esta configuración es la predeterminada del proyecto principal por TS-DB-EVOLVED-CANDIDATE-INTEGRATION-001. La integración operativa no es promoción estable. Durante encargos no edites perfiles ni configuración.')
core=core.replace('La raíz del candidato es la carpeta que contiene este CORE.md y dependencies.lock.json. Usa rutas desde esa raíz (el lanzador la fija como cwd); no resuelvas dependencias contra el checkout padre ni contra un directorio global. Si el cwd difiere, localiza primero la raíz indicada por el Owner. No dependas de rutas de una máquina.','La raíz operativa es el proyecto principal de TrazoStudio, que contiene .codex/config.toml y agents/dibujante-bocetos/CORE.md. Usa esa raíz para scripts y .agents/skills. El lock está en agents/dibujante-bocetos/dependencies.lock.json. Si el cwd difiere, localiza la raíz del proyecto; no uses la distribución aislada ni rutas globales. El Owner no necesita indicar rutas ni activar un entorno especial.')
core=core.replace('El perfil/configuración del proyecto habitual','El perfil/configuración del proyecto habitual')
core=core.replace('`dependencies.lock.json`','`agents/dibujante-bocetos/dependencies.lock.json`')
core=core.replace('Este mandato de implementación y cualquier encargo «solo documental/sin imágenes» prohíben generar.','Cualquier encargo «solo documental/sin imágenes» prohíbe generar. La verificación de instalación tampoco autoriza imágenes.')
core=core.replace('En una sesión iniciada en la raíz candidata, el Owner puede pedir:','Desde una nueva conversación habitual de Codex en TrazoStudio, el Owner puede pedir:')
core=core.replace('La carga del candidato por sí sola tampoco autoriza una imagen.','La mera carga del perfil no autoriza una imagen; una petición natural de dibujo sí autoriza su generación ordinaria dentro de sus límites.')
put('agents/dibujante-bocetos/CORE.md',core)
put('.codex/agents/dibujante-bocetos.toml','name = "dibujante-bocetos"\ndescription = "Dibujante 1.1.0-rc.1 integrado en TrazoStudio; candidato en evaluación, no estable."\ndeveloper_instructions = '+json.dumps(core,ensure_ascii=False)+'\n')
for name in ['modes.md','record.md','doodle-v2.1.md','marks-v2.1-experimental.md']:
 put('docs/dibujante-bocetos/'+name,routes((candidate/'docs'/name).read_text(encoding='utf-8')))
script=(candidate/'scripts/candidate_integration.py').read_text(encoding='utf-8').replace("ROOT / 'dependencies.lock.json'","ROOT / 'agents/dibujante-bocetos/dependencies.lock.json'")
put('scripts/candidate_integration.py',routes(script))
put('tests/test_dibujante_candidate_integration.py',routes((candidate/'tests/test_integration.py').read_text(encoding='utf-8')))
for dep in lock['dependencies']: dep['compatibility']='Integrated paths: docs/dibujante-bocetos/modes.md and agents/dibujante-bocetos/CORE.md; no behavior change to immutable dependency'
catpath='.agents/skills/estilos-ilustracion/catalogo.json'; lock['overlays'][catpath]['sha256']=sha(stage/catpath); lock['overlays'][catpath]['reason']+='; relative direction path relocated to project docs'
for r in lock['integration_resources']:
 r['target']=routes(r['target']); f=stage/r['target'] if (stage/r['target']).exists() else root/r['target']; r['sha256']=sha(f)
lock['deployment']={'source_distribution':'dibujante-bocetos 1.1.0-rc.1','scope':'main TrazoStudio project; operational integration, not stable promotion'}
put('agents/dibujante-bocetos/dependencies.lock.json',json.dumps(lock,ensure_ascii=False,indent=2)+'\n')
changes=[]
for f in stage.rglob('*'):
 if f.is_file():
  rel=f.relative_to(stage).as_posix(); old=root/rel
  changes.append({'path':rel,'before_sha256':sha(old) if old.exists() else None,'after_sha256':sha(f),'action':'modified' if old.exists() else 'added'})
  if old.exists() and rel not in backup_files:
   dst=backup/rel; dst.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(old,dst)
(e/'changes.json').write_text(json.dumps(changes,indent=2),encoding='utf-8')
print('Backup:',len(backup_files),'files. Protected:',len(protected),'files. Planned:',len(changes),'files;',sum(c['action']=='modified' for c in changes),'modified.')
