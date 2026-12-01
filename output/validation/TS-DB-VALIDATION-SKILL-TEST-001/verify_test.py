"""Integrity and observable-execution checks for the test dossier, not product tests."""
from pathlib import Path
import hashlib
import json
import re
import subprocess

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    before=json.loads((OUT/'preservation-before.json').read_text(encoding='utf-8'))
    frozen=json.loads((OUT/'frozen.json').read_text(encoding='utf-8'))
    receipts=json.loads((OUT/'result-receipts.json').read_text(encoding='utf-8'))
    frozen_checks={
        'protocol':sha(OUT/'protocol.md')==frozen['protocol_sha256'],
        'dispatch_prompts':sha(OUT/'dispatch-prompts.json')==frozen['dispatch_prompts_sha256'],
        'source_map':sha(OUT/'private-source-map.json')==frozen['private_source_map_sha256'],
        'skill':all(sha(ROOT/'.agents/skills/validacion-boceto'/p)==h for p,h in frozen['skill'].items()),
    }
    changed=[p for p,h in before['files'].items() if not (ROOT/p).is_file() or sha(ROOT/p)!=h]
    unexpected=[]
    scope_files={p.relative_to(ROOT).as_posix() for p in ROOT.iterdir() if p.is_file()}
    for base in before['scope'][:-1]:
        scope_files.update(p.relative_to(ROOT).as_posix() for p in (ROOT/base).rglob('*') if p.is_file())
    for p in scope_files-before['files'].keys():
        if not p.startswith(OUT.relative_to(ROOT).as_posix()+'/'):
            unexpected.append(p)
    groups={}
    for group in frozen['groups']:
        run=OUT/'runs'/group
        if group not in receipts:
            groups[group]={'collected':False}
            continue
        receipt=receipts[group]
        altered=[p for p,h in receipt['files'].items() if not (run/p).is_file() or sha(run/p)!=h]
        manifest=json.loads((run/'input-manifest.json').read_text(encoding='utf-8'))
        input_altered=[p for p,h in manifest.items() if not (run/p).is_file() or sha(run/p)!=h]
        trace=json.loads((OUT/'execution-traces'/f'{group}.json').read_text(encoding='utf-8'))
        calls=trace['tool_calls']
        generation_calls=[c['line'] for c in calls if re.search(r'tools\.(?:image_gen__imagegen|\w*imagegen)\s*\(',str(c['code_or_arguments']))]
        outside_views=[v['path'] for v in trace['image_views'] if 'ts-vb-test-001-_m30n4am/'+group+'/' not in str(v['path']).replace('\\','/')]
        groups[group]={'collected':True,'archived_files_unchanged':not altered,'altered':altered,
                       'input_unchanged':not input_altered,'input_altered':input_altered,
                       'agent_role':trace['agent_role'],'session_id':trace['session_id'],
                       'tool_calls':len(calls),'image_views':len(trace['image_views']),
                       'generated_png_files':len(list((run/'results').rglob('*.png'))),
                       'image_generation_invocation_candidates':generation_calls,
                       'out_of_packet_image_views':outside_views}
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    diff=subprocess.run(['git','diff','--check'],cwd=ROOT,capture_output=True,text=True)
    result={'frozen_checks':frozen_checks,'preexisting_checked':len(before['files']),
            'changed_or_missing':changed,'unexpected_additions':sorted(unexpected),
            'baseline_files_checked':sum(p.startswith('output/baselines/') for p in before['files']),
            'head_before':before['head'],'head_after':head,
            'git_diff_check_exit':diff.returncode,'groups':groups,
            'limits':['No OS/ACL isolation of agents','No no-skill control; no causal attribution of benefit',
                      'Encrypted task payload cannot be compared in local child rollout',
                      'Vision events prove opening, not correctness of visual judgment']}
    ok=(all(frozen_checks.values()) and not changed and not unexpected and head==before['head']
        and diff.returncode==0 and len(receipts)==8 and all(g.get('collected') and g.get('archived_files_unchanged')
        and g.get('input_unchanged') and not g.get('image_generation_invocation_candidates')
        and not g.get('out_of_packet_image_views') for g in groups.values()))
    result['integrity_result']='PASS' if ok else 'FAIL_OR_INCOMPLETE'
    (OUT/'verification.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['integrity_result','preexisting_checked','changed_or_missing','baseline_files_checked','unexpected_additions']}))
    return 0 if ok else 1


if __name__=='__main__':
    raise SystemExit(main())
