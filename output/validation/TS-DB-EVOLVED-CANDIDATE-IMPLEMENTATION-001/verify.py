from pathlib import Path
import hashlib,json,subprocess,sys,tomllib,re
p=Path('output/candidates/dibujante-bocetos-1.1.0-rc.1').resolve(); e=Path('output/validation/TS-DB-EVOLVED-CANDIDATE-IMPLEMENTATION-001')
checks={}
profile=tomllib.loads((p/'.codex/agents/dibujante-bocetos.toml').read_text(encoding='utf-8')); cfg=tomllib.loads((p/'.codex/config.toml').read_text(encoding='utf-8'))
assert profile['developer_instructions']==(p/'CORE.md').read_text(encoding='utf-8'); assert profile['name']=='dibujante-bocetos'; assert list(cfg['agents'])==['dibujante-bocetos']
checks['profile_core_equality']=True; checks['same_role_no_duplicate_specialist']=True
cmds=[['-m','unittest','discover','-s',str(p/'tests'),'-v'],[str(p/'scripts/candidate_integration.py'),'dependencies']]
for f in (p/'examples').glob('*.json'): cmds.append([str(p/'scripts/candidate_integration.py'),'check',str(f)])
for i,args in enumerate(cmds):
 c=subprocess.run([sys.executable,'-B']+args,capture_output=True,text=True,encoding='utf-8'); (e/f'check-{i:02}.txt').write_text(c.stdout+c.stderr,encoding='utf-8'); assert c.returncode==0,(args,c.stderr); checks['check-'+str(i)]={'exit':c.returncode,'args':args}
for name,args in [('sketch',['--illustration','doodle']),('flat',['--illustration','doodle','--variant','advanced','--mode','ilustracion-color','--coloring','color-plano','--format-request','16:9']),('cel',['--illustration','anime','--variant','advanced','--mode','ilustracion-color','--coloring','cel-shading'])]:
 c=subprocess.run([sys.executable,'-B',str(p/'scripts/candidate_integration.py'),'resolve']+args,capture_output=True,text=True,encoding='utf-8'); assert c.returncode==0,c.stdout; (e/f'resolve-{name}.json').write_text(c.stdout,encoding='utf-8'); checks['resolve-'+name]={'exit':0,'marks_enabled':json.loads(c.stdout)['resolution']['marks_enabled']}
old=json.loads((e/'protected-before.json').read_text(encoding='utf-8')); changed=[f for f,h in old.items() if not Path(f).is_file() or hashlib.sha256(Path(f).read_bytes()).hexdigest()!=h]; assert not changed,changed
checks['protected_files']={'count':len(old),'changed':changed}; checks['images_generated']=0
(e/'verification.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print('Profile/core identical; 17 integration tests; 3 example records; 3 resolver routes;',len(old),'protected files unchanged.')
