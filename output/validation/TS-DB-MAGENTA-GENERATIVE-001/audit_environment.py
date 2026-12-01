from pathlib import Path
import json, hashlib, platform, sys
O=Path(__file__).parent
sessions=Path('C:/Users/cvaldes/.codex/sessions/2026/12/01')
found=[]
for p in sessions.glob('rollout-2026-12-01T11-2*.jsonl'):
 meta=None; contexts=[]
 for line in p.open(encoding='utf-8'):
  row=json.loads(line)
  if row.get('type')=='session_meta': meta=row['payload']
  if row.get('type')=='turn_context':
   c=row['payload']; contexts.append({k:c.get(k) for k in ['model','effort','reasoning_effort','cwd']})
 if meta: found.append({'session_file':p.name,'session_id':meta.get('id'),'agent_path':meta.get('agent_path'),'agent_role':meta.get('agent_role'),'source':meta.get('source'),'model_provider':meta.get('model_provider'),'cli_version':meta.get('cli_version'),'turn_contexts':contexts[:2]})
(O/'environment.json').write_text(json.dumps({'date':'2026-12-01','timezone':'Europe/Paris','python':sys.version,'platform':platform.platform(),'agents_requested':{'type':'default','fork_turns':'none','tasks':['gen_12','gen_34','gen_56']},'image_tool':{'name':'image_gen.imagegen','available_parameters':['prompt','transparent_background','referenced_image_paths','num_last_images_to_include'],'not_exposed':['model','seed','quality','size','steps','temperature'],'initial_arguments':'prompt + transparent_background:false; no references'},'session_observations':found},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(found,ensure_ascii=True)[:3500])
