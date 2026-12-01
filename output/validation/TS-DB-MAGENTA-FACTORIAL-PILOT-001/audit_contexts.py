"""Read only the current pilot's isolated executor sessions, not unrelated transcripts."""
from prepare import *
import re
session_dir=Path('C:/Users/cvaldes/.codex/sessions/2026/12/01')
start=(O/'head-before.txt').stat().st_mtime;found=[]
def executable_js(code):
 # Exclude quoted diagnostics and comments when counting actual call expressions.
 out=[];i=0
 while i<len(code):
  if code.startswith('//',i):
   j=code.find('\n',i);i=len(code) if j<0 else j;continue
  if code.startswith('/*',i):
   j=code.find('*/',i+2);i=len(code) if j<0 else j+2;continue
  if code[i] in ['\"',"'",'`']:
   quote=code[i];out.append(' ');i+=1
   while i<len(code):
    if code[i]=='\\':i+=2;continue
    if code[i]==quote:i+=1;break
    i+=1
   continue
  out.append(code[i]);i+=1
 return ''.join(out)
for p in session_dir.glob('*.jsonl'):
 if p.stat().st_mtime<start:continue
 with p.open(encoding='utf-8') as stream:
  try:meta=json.loads(stream.readline()).get('payload',{})
  except Exception:continue
  path=meta.get('agent_path','')
  if not re.fullmatch('/root/fpp_gen_[0-9]{2}',path) and path not in ['/root/pilot_reviewer_a','/root/pilot_reviewer_b','/root/pilot_technical_review']:continue
  calls=[];reads=[];images=[];contexts=[];flags=[]
  for line_no,line in enumerate(stream,2):
   event=json.loads(line);q=event.get('payload',{})
   if event.get('type')=='turn_context':contexts.append({k:q.get(k) for k in ['model','reasoning_effort','effort','cwd']})
   if event.get('type')!='response_item' or q.get('type') not in ['function_call','custom_tool_call']:continue
   code=q.get('arguments',q.get('input',''));code=code if isinstance(code,str) else json.dumps(code)
   if re.search(r'await\s+tools\.image_gen__imagegen\s*\(',executable_js(code)):calls.append({'line':line_no,'call_id':q.get('call_id'),'code_sha256':hashlib.sha256(code.encode()).hexdigest()})
   if any(x in code for x in ['Get-Content','readFile','read_text','read_bytes','view_image']):
    reads.append({'line':line_no,'tool':q.get('name'),'code':code})
    forbidden=['diagnostic-human-only','violations-human-only','positive-basic-experimental-v2','dibujante-bocetos','formatos-boceto']
    if '/fpp_gen_' not in path:forbidden+=['blinding-key-private.json','frozen/matrix','/calls/','/prompts/','generator-index.json']
    for token in forbidden:
     if token in code:flags.append({'line':line_no,'token':token,'needs_review':True})
   if 'view_image' in code:images.append({'line':line_no,'code':code})
  found.append({'session_file':p.name,'session_id':meta.get('id'),'agent_path':path,'agent_role':meta.get('agent_role'),'source':meta.get('source'),'subagent_history_start_ordinal':meta.get('subagent_history_start_ordinal'),'cwd':meta.get('cwd'),'contexts':contexts[:2],'generator_calls':calls,'read_operations':reads,'image_inspections':images,'forbidden_input_flags':flags})
found.sort(key=lambda x:x['agent_path']);dump(O/'context-isolation-audit.json',found)
summary={'isolated_executor_sessions':sum('/fpp_gen_' in x['agent_path'] for x in found),'reviewer_sessions':sum('/fpp_gen_' not in x['agent_path'] for x in found),'observed_generator_invocations':sum(len(x['generator_calls']) for x in found),'per_pilot_context':{x['agent_path']:len(x['generator_calls']) for x in found},'forbidden_flags':sum(len(x['forbidden_input_flags']) for x in found),'scope':'Tool inputs and read operations of dedicated pilot sessions. Tool catalog names may be visible globally; not a claim about hidden internal image-model context.'}
dump(O/'context-audit-summary.json',summary);print(json.dumps(summary))
