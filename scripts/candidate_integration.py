"""Candidate-only integration guards; no natural-language artist or image calls."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from resolve_style_catalogs import resolve

ROOT = Path(__file__).resolve().parents[1]
BASE = ['user', 'artistic-decisions', 'style', 'variant', 'format', 'ink',
        'surfaces', 'eyes', 'line-integrity', 'background', 'restrictions',
        'artistic-quality', 'master-detail', 'stroke-visibility']


def verify_dependencies():
    lock = json.loads((ROOT / 'agents/dibujante-bocetos/dependencies.lock.json').read_text(encoding='utf-8'))
    errors = []
    for dep in lock['dependencies']:
        for rel, expected in dep['source_files_sha256'].items():
            target = dep['target'] + '/' + rel
            expected = lock['overlays'].get(target, {}).get('sha256', expected)
            path = ROOT / target
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                errors.append(target)
    resolver = lock['reused_resolver']
    if hashlib.sha256((ROOT / resolver['path']).read_bytes()).hexdigest() != resolver['sha256']:
        errors.append(resolver['path'])
    for resource in lock.get('integration_resources', []):
        path = ROOT / resource['target']
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != resource['sha256']:
            errors.append(resource['target'])
    for relative, expected in lock.get('integration_files_sha256', {}).items():
        path = ROOT / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            errors.append(relative)
    return {'ok': not errors, 'mismatches': errors, 'candidate': lock['candidate'],
            'versions': {d['name']: d['version'] for d in lock['dependencies']}}


def resolve_request(*, illustration=None, variant='basic', mode='boceto',
                    coloring=None, format_request='1:1', humor_requested=False,
                    eye_representation=None, marks=None, mark_authorization=None,
                    operation='original'):
    if operation != 'original':
        raise ValueError('This candidate generates original illustrations; recoloring requires a separate preservation workflow; photo transformation is excluded.')
    styles = resolve(variant=variant, mode=mode, illustration=illustration, coloring=coloring)
    marks = marks or []
    if not isinstance(marks, list) or any(not isinstance(m, str) or not m.strip() for m in marks):
        raise ValueError('Marks must be explicit nonempty feature names.')
    eye = eye_representation or ('regions' if mode == 'boceto' else 'color-pupils')
    if eye not in ['regions', 'none', 'color-pupils', 'compact-pupils', 'dot-eyes']:
        raise ValueError('Unknown ocular representation.')
    if mode == 'boceto' and eye == 'color-pupils':
        raise ValueError('Dark pupil centers are incompatible with monochrome sketch.')
    if mode == 'ilustracion-color' and eye not in ['color-pupils', 'none']:
        raise ValueError('Color uses structural pupil contours and non-magenta centers; do not combine sketch ocular contracts.')
    compact = eye in ['compact-pupils', 'dot-eyes'] or bool(marks)
    if compact and (mode != 'boceto' or not isinstance(mark_authorization, str) or not mark_authorization.strip() or not marks):
        raise ValueError('Compact marks require an explicit commission-scoped authorization and feature list in monochrome experimental mode.')
    if mark_authorization and not compact:
        raise ValueError('Unused MARK authorization: resolve the feature roles explicitly.')
    contract = ('boceto-mark-v21' if compact else 'boceto-regions') if mode == 'boceto' else coloring
    required = BASE + (['mark-authorization', 'mark-features'] if compact else [])
    if variant == 'advanced':
        required += ['stroke-hierarchy']
    if mode == 'ilustracion-color':
        required += ['palette', 'chromatic-separation', 'coloring-treatment']
    return {'styles': styles, 'format_request': format_request,
            'humor_requested': bool(humor_requested),
            'artistic_direction': 'docs/dibujante-bocetos/doodle-v2.1.md' if illustration == 'doodle' else None,
            'technical_contract': contract, 'eye_representation': eye,
            'marks_enabled': compact, 'marks': marks,
            'mark_authorization': mark_authorization, 'operation': operation,
            'required_obligations': required,
            'generation_authorized': False,
            'note': 'Resolution is not permission to generate. The agent must preserve actual user authorization separately.'}


def check_record(record):
    errors = []
    try:
        r = record['resolution']; styles = r['styles']
        fresh = resolve_request(illustration=styles['illustration']['id'] if styles['illustration'] else None,
            variant=styles['variant'], mode=styles['mode'], coloring=styles['coloring']['id'],
            format_request=r['format_request'], humor_requested=r['humor_requested'],
            eye_representation=r['eye_representation'], marks=r['marks'],
            mark_authorization=r['mark_authorization'], operation=r['operation'])
        if fresh != r:
            errors.append('Resolution differs from current candidate contract; do not edit resolved flags.')
        clauses = record['clauses']; obligations = record['obligations']; payload = record['payload']
        if not clauses or not isinstance(payload.get('prompt'), str) or not payload['prompt'].strip():
            errors.append('Empty clauses or effective prompt.')
        cids = {c['id'] for c in clauses}; oids = {o['id'] for o in obligations}
        if len(cids) != len(clauses) or len(oids) != len(obligations):
            errors.append('Duplicate clause/obligation IDs.')
        if set(fresh['required_obligations']) - oids:
            errors.append('Missing required obligations: ' + ', '.join(sorted(set(fresh['required_obligations']) - oids)))
        if not record.get('user_requirements') or not record.get('artistic_decisions'):
            errors.append('Missing source brief.')
        for c in clauses:
            if not c['text'].strip() or not c['source_ids'] or not set(c['source_ids']) <= oids:
                errors.append('Unattributed or empty clause: ' + c['id'])
        for o in obligations:
            unconditional = set(fresh['required_obligations'])
            if fresh['eye_representation'] == 'none':
                unconditional.discard('eyes')
            if not fresh['styles']['illustration']:
                unconditional.discard('style')
            if o['id'] in unconditional and o['condition'] is not True:
                errors.append('Invariant cannot be switched off: ' + o['id'])
            if not o.get('text') or not o.get('source_locator'):
                errors.append('Missing obligation source: ' + o['id'])
            if not set(o['clause_ids']) <= cids:
                errors.append('Unknown clause in ' + o['id'])
            if type(o['condition']) is not bool or o['disposition'] == 'unresolved':
                errors.append('Unresolved condition: ' + o['id'])
            if o['disposition'] not in ['represented', 'merged', 'agent_only', 'inapplicable', 'unresolved']:
                errors.append('Unknown disposition: ' + o['id'])
            if o['condition'] is True and o['disposition'] not in ['agent_only'] and not o['clause_ids']:
                errors.append('Unrepresented active obligation: ' + o['id'])
            if o['disposition'] in ['agent_only', 'inapplicable'] and not o.get('reason'):
                errors.append('Unjustified omission: ' + o['id'])
            if o['condition'] is True and o['disposition'] == 'inapplicable':
                errors.append('Active condition cannot be omitted: ' + o['id'])
            if o['id'] in fresh['required_obligations'] and o['id'] != 'mark-authorization' and o['disposition'] == 'agent_only':
                errors.append('Required visual obligation cannot be agent_only: ' + o['id'])
            if o['condition'] is False and (o['disposition'] != 'inapplicable' or not o.get('reason') or o['clause_ids']):
                errors.append('Inactive obligation needs justified inapplicable disposition without clauses: ' + o['id'])
        forward = {(c['id'], oid) for c in clauses for oid in c['source_ids']}
        backward = {(cid, o['id']) for o in obligations for cid in o['clause_ids']}
        if forward != backward:
            errors.append('Clause/obligation links must be reciprocal.')
        if set(payload) != {'prompt', 'transparent_background'} or payload.get('transparent_background') is not False:
            errors.append('Unsupported original-image payload or incompatible background.')
        normalize = lambda s: s.replace('\r\n', '\n').replace('\r', '\n')
        if normalize(payload['prompt']) != normalize('\n\n'.join(c['text'] for c in clauses)):
            errors.append('Effective prompt differs from reviewed clauses.')
        if record.get('conflicts'):
            errors.append('Unresolved conflicts.')
        if record.get('semantic_review', {}).get('status') != 'reviewed' or not record.get('semantic_review', {}).get('notes'):
            errors.append('Agent semantic comparison still required; structural coverage is insufficient.')
        if not record.get('unverified_capabilities'):
            errors.append('Capability limitations must be recorded.')
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        errors.append('Invalid record: ' + str(exc))
    return {'ok': not errors, 'errors': errors, 'scope': 'structural integration only; not semantic certification or generative equivalence'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('dependencies')
    p = sub.add_parser('resolve')
    p.add_argument('--illustration'); p.add_argument('--variant', default='basic')
    p.add_argument('--mode', default='boceto'); p.add_argument('--coloring')
    p.add_argument('--format-request', default='1:1')
    p.add_argument('--humor-requested', action='store_true')
    p.add_argument('--eye-representation'); p.add_argument('--mark', dest='marks', action='append')
    p.add_argument('--mark-authorization'); p.add_argument('--operation', default='original')
    c = sub.add_parser('check'); c.add_argument('record', type=Path)
    args = vars(parser.parse_args()); command = args.pop('command')
    try:
        if command == 'dependencies':
            result = verify_dependencies()
        elif command == 'check':
            result = check_record(json.loads(args['record'].read_text(encoding='utf-8-sig')))
        else:
            deps = verify_dependencies()
            if not deps['ok']:
                raise ValueError('Dependency integrity failed: ' + ', '.join(deps['mismatches']))
            result = resolve_request(**args)
            # Reuse the bundled format resolver unchanged. No image/adaptation arguments.
            proc = subprocess.run([sys.executable, '-B', str(ROOT / '.agents/skills/formatos-boceto/scripts/resolve_format.py'), 'resolve', args['format_request']], capture_output=True, text=True, encoding='utf-8')
            if proc.returncode:
                raise ValueError('Format resolver failed: ' + proc.stderr)
            result = {'resolution': result, 'format_resolution': json.loads(proc.stdout)}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result.get('ok', True) else 1
    except (ValueError, OSError) as exc:
        print(json.dumps({'ok': False, 'error': str(exc)}, ensure_ascii=False))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
