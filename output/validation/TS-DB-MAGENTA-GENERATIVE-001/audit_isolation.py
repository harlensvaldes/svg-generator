from pathlib import Path
import json
O=Path(__file__).parent
env=json.loads((O/'environment.json').read_text(encoding='utf-8'))
observations=[]
for agent in env['session_observations']:
 if agent.get('agent_path') not in ['/root/gen_12','/root/gen_34','/root/gen_56']: continue
 p=Path('C:/Users/cvaldes/.codex/sessions/2026/12/01')/agent['session_file']
 reads=[]; image_calls=[]
 for n,line in enumerate(p.open(encoding='utf-8'),1):
  r=json.loads(line); q=r.get('payload',{})
  if r.get('type')!='response_item' or q.get('type') not in ['function_call','custom_tool_call']: continue
  args=q.get('arguments',q.get('input',''))
  if not isinstance(args,str): args=json.dumps(args)
  if 'image_gen__imagegen(' in args: image_calls.append({'line':n,'call_id':q.get('call_id'),'code':args})
  if any(t in args for t in ['Get-Content','readFile','read_text','cat ']):
   reads.append({'line':n,'tool':q.get('name'),'code':args})
 observations.append({'agent':agent,'reads':reads,'image_call_code':image_calls,'audit':'Read code reviewed for forbidden specialist/format skills; catalog visibility is not preventable and is not a loaded skill.'})
(O/'isolation-audit.json').write_text(json.dumps(observations,ensure_ascii=False,indent=2),encoding='utf-8')
print([(r['agent']['agent_path'],len(r['reads']),len(r['image_call_code'])) for r in observations])
