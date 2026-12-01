"""Extract observable tool/vision evidence from this test's agent sessions only.

No private reasoning or account metadata is exported. This is a local test helper.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import re

OUT = Path(__file__).resolve().parent
SESSIONS = Path('C:/Users/cvaldes/.codex/sessions/2026/12/01')


def main():
    frozen = json.loads((OUT/'frozen.json').read_text(encoding='utf-8'))
    prompts = json.loads((OUT/'dispatch-prompts.json').read_text(encoding='utf-8'))
    reports = []
    trace_dir = OUT/'execution-traces'
    trace_dir.mkdir(exist_ok=True)
    for path in SESSIONS.glob('*.jsonl'):
        with path.open(encoding='utf-8') as stream:
            first = json.loads(next(stream))
        meta = first.get('payload',{})
        agent_path = meta.get('agent_path','')
        if not agent_path.startswith('/root/validation_g'):
            continue
        group = agent_path.rsplit('_',1)[1].upper()
        if group not in frozen['groups']:
            continue
        calls, outputs, views, messages = [], [], [], []
        task_seen = False
        encrypted_task = False
        for line_num, line in enumerate(path.open(encoding='utf-8'),1):
            row = json.loads(line)
            v = row.get('payload',{})
            kind = v.get('type')
            if row.get('type') == 'response_item' and kind in ('function_call','custom_tool_call'):
                calls.append({'line':line_num,'timestamp':row.get('timestamp'),
                              'name':v.get('name'),'call_id':v.get('call_id'),
                              'code_or_arguments':v.get('input',v.get('arguments'))})
            if row.get('type') == 'response_item' and kind in ('function_call_output','custom_tool_call_output'):
                raw = v.get('output')
                encoded = json.dumps(raw,ensure_ascii=False).encode('utf-8')
                outputs.append({'line':line_num,'call_id':v.get('call_id'),
                                'payload_sha256':hashlib.sha256(encoded).hexdigest(),
                                'payload_bytes':len(encoded),
                                'content_types':[c.get('type') for c in raw] if isinstance(raw,list) else []})
            if row.get('type') == 'event_msg' and kind == 'item_completed' and v.get('item',{}).get('type') == 'ImageView':
                item=v['item']
                views.append({'line':line_num,'timestamp':row.get('timestamp'),
                              'path':item.get('path'),'item_id':item.get('id')})
            if row.get('type') == 'response_item' and kind == 'message' and v.get('role') in ('user','developer'):
                text=''.join(c.get('text','') for c in v.get('content',[]))
                task_seen = task_seen or prompts[group] in text
                messages.append({'line':line_num,'role':v.get('role'),'chars':len(text),
                                 'sha256':hashlib.sha256(text.encode()).hexdigest(),
                                 'contains_frozen_dispatch':prompts[group] in text})
            if row.get('type') == 'response_item' and kind == 'agent_message':
                encrypted_task = encrypted_task or any(c.get('type') == 'encrypted_content' for c in v.get('content',[]))
        report={'group':group,'agent_path':agent_path,'agent_role':meta.get('agent_role'),
                'session_id':meta.get('id'),'started_utc':meta.get('timestamp'),
                'rollout_filename':path.name,'trace_snapshot_utc':datetime.now(timezone.utc).isoformat(),
                'frozen_dispatch_observed':task_seen,
                'dispatch_comparison_limit':'task payload encrypted in agent rollout' if encrypted_task and not task_seen else None,
                'messages_inventory':messages,
                'nested_tools_observed':sorted({name for call in calls for name in re.findall(r'tools\.(\w+)\s*\(',str(call['code_or_arguments']))}),
                'explicit_repository_path_in_tool_code':any('0.-REPOSITORIOS-DESARROLLO' in str(call['code_or_arguments']) for call in calls),
                'tool_calls':calls,'tool_outputs':outputs,'image_views':views}
        (trace_dir/f'{group}.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
        reports.append({'group':group,'session_id':meta.get('id'),'role':meta.get('agent_role'),
                        'tool_calls':len(calls),'image_views':len(views),
                        'frozen_dispatch_observed':task_seen})
    (OUT/'session-audit-summary.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
    print(json.dumps(sorted(reports,key=lambda r:r['group'])))


if __name__ == '__main__':
    main()
