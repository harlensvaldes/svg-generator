from pathlib import Path
import json
base=Path(__file__).resolve().parent
source=Path('C:/Users/cvaldes/.codex/sessions/2026/12/01/rollout-2026-12-01T16-15-00-01a2322c-6766-7e51-a506-789175131e9e.jsonl')
def sanitize(value):
    if isinstance(value,dict):
        if value.get('type') in ('image','input_image'):
            return {'type':value['type'],'image_data':'omitted; originals retained separately'}
        return {k:sanitize(v) for k,v in value.items() if k not in ('base_instructions',)}
    if isinstance(value,list):return [sanitize(v) for v in value]
    if isinstance(value,str) and value.startswith('data:'):return 'image data omitted; originals retained separately'
    return value
records=[]
with source.open(encoding='utf-8') as f:
    first=json.loads(next(f));meta=first['payload']
    for line in f:
        row=json.loads(line)
        if row.get('type')!='response_item':continue
        p=row.get('payload',{})
        if p.get('type') in ('function_call','function_call_output','custom_tool_call','custom_tool_call_output') or (p.get('type')=='message' and (p.get('role')=='user' or p.get('channel') in ('commentary','final'))):records.append(sanitize(row))
with (base/'observable-tools.jsonl').open('w',encoding='utf-8') as f:
    for r in records:f.write(json.dumps(r,ensure_ascii=False)+'\n')
(base/'native-metadata.json').write_text(json.dumps({k:meta.get(k) for k in ('id','timestamp','parent_thread_id','cwd','agent_path','agent_role','source','model_provider','history_mode')},indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({'records':len(records),'agent_path':meta.get('agent_path'),'source':source.name,'private_reasoning_exported':False}))
