"""Export observable native metadata and tool records, excluding private reasoning."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SESSION_DIR = Path(r'C:\Users\cvaldes\.codex\sessions\2026\12\01')
PARENT = '01a23222-fa51-75b2-a940-fe9b661d864f'

def sanitize(value):
    if isinstance(value, dict):
        if value.get('type') in ('image', 'input_image'):
            return {'type': value['type'], 'image_data': 'omitted; original artifact retained separately'}
        return {k: sanitize(v) for k,v in value.items() if k not in ('base_instructions',)}
    if isinstance(value, list):
        return [sanitize(v) for v in value]
    return value

metadata = []
out = ROOT / 'observable-logs'
out.mkdir(exist_ok=True)
for path in SESSION_DIR.glob('*.jsonl'):
    with path.open(encoding='utf-8') as f:
        first = json.loads(f.readline())
    meta = first.get('payload', {})
    if meta.get('parent_thread_id') != PARENT or not meta.get('agent_path'):
        continue
    name = meta['agent_path'].split('/')[-1]
    metadata.append({'source_file': path.name, **{k:meta.get(k) for k in ('id','timestamp','parent_thread_id','cwd','agent_path','agent_role','source','model_provider','history_mode')}})
    records=[]
    with path.open(encoding='utf-8') as f:
        for line in f:
            row=json.loads(line)
            if row.get('type') != 'response_item':
                continue
            p=row.get('payload', {})
            if p.get('type') in ('function_call','function_call_output','custom_tool_call','custom_tool_call_output') or (p.get('type')=='message' and (p.get('role')=='user' or p.get('channel') in ('final','commentary'))):
                records.append(sanitize(row))
    with (out / (name+'.jsonl')).open('w',encoding='utf-8') as f:
        for row in records:
            f.write(json.dumps(row,ensure_ascii=False)+'\n')
(ROOT/'native-runtime-metadata.json').write_text(json.dumps(metadata,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({'agents_exported':len(metadata),'names':[m['agent_path'] for m in metadata]}))
