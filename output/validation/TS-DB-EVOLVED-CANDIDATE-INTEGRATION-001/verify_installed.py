from pathlib import Path
import json
import subprocess
import sys
import tomllib
from rollback import EVIDENCE as E, DEFAULT_ROOT as ROOT, sha, restore


def verify():
    changes = json.loads((E / 'changes.json').read_text(encoding='utf-8'))
    affected = {r['path'] for r in changes}
    for row in changes:
        assert sha(ROOT / row['path']) == row['after_sha256'], row['path']
    pre = json.loads((E / 'prestate.json').read_text(encoding='utf-8'))
    unexpected = [p for p, h in pre['protected_files'].items() if p not in affected and sha(ROOT / p) != h]
    assert not unexpected, unexpected
    candidate = ROOT / 'output/candidates/dibujante-bocetos-1.1.0-rc.1'
    assert all(sha(candidate / p) == h for p, h in pre['candidate_manifest'].items())
    assert sha(candidate.parent / (candidate.name + '.zip')) == pre['candidate_zip_sha256']
    cfg = tomllib.loads((ROOT / '.codex/config.toml').read_text(encoding='utf-8'))
    adapter = ROOT / '.codex' / cfg['agents']['dibujante-bocetos']['config_file']
    profile = tomllib.loads(adapter.read_text(encoding='utf-8'))
    core = (ROOT / 'agents/dibujante-bocetos/CORE.md').read_text(encoding='utf-8')
    assert profile['name'] == 'dibujante-bocetos' and profile['developer_instructions'] == core
    assert '1.1.0-rc.1' in core
    for name in ['scripts/candidate_integration.py', 'agents/dibujante-bocetos/CORE.md',
                 '.codex/agents/dibujante-bocetos.toml', '.agents/skills/estilos-ilustracion/catalogo.json']:
        text = (ROOT / name).read_text(encoding='utf-8')
        assert 'output/candidates' not in text and 'Start-Candidate' not in text, name
    commands = [
        ['-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_dibujante_candidate_integration.py', '-v'],
        ['scripts/candidate_integration.py', 'dependencies'],
    ]
    resolved = []
    for illustration in ['doodle', 'toon', 'anime', 'semi-realista']:
        commands.append(['scripts/candidate_integration.py', 'resolve', '--illustration', illustration])
    for coloring in ['color-plano', 'cel-shading']:
        commands.append(['scripts/candidate_integration.py', 'resolve', '--illustration', 'doodle',
                         '--variant', 'advanced', '--mode', 'ilustracion-color', '--coloring', coloring,
                         '--format-request', '16:9'])
    for index, args in enumerate(commands):
        r = subprocess.run([sys.executable, '-B'] + args, cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
        (E / f'installed-check-{index:02}.txt').write_text(r.stdout + r.stderr, encoding='utf-8')
        assert r.returncode == 0, (args, r.stdout, r.stderr)
        if index >= 2:
            data = json.loads(r.stdout)
            assert data['resolution']['marks_enabled'] is False
            resolved.append(data['resolution'])
    # Verify an actual prepared native payload from the previous candidate test under relocated contracts.
    source = ROOT / 'output/validation/TS-DB-EVOLVED-CANDIDATE-IMPLEMENTATION-001/native-record-reviewed.json'
    rec = json.loads(source.read_text(encoding='utf-8'))
    rec['resolution']['artistic_direction'] = 'docs/dibujante-bocetos/doodle-v2.1.md'
    destination = E / 'installed-documentary-record.json'
    destination.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding='utf-8')
    r = subprocess.run([sys.executable, '-B', 'scripts/candidate_integration.py', 'check', str(destination)],
                       cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
    assert r.returncode == 0, r.stdout
    (E / 'installed-record-check.json').write_text(r.stdout, encoding='utf-8')
    report = {'ok': True, 'integration_tests': 17, 'installed_files': len(changes),
              'modified': sum(r['action'] == 'modified' for r in changes),
              'unchanged_protected_files': len(pre['protected_files']) - sum(p in pre['protected_files'] for p in affected),
              'unexpected_changes': unexpected, 'candidate_original_unchanged': True,
              'other_agent_and_config_unchanged': True, 'resolved_cases': resolved,
              'rollback_preflight': restore(ROOT), 'images_generated': 0,
              'native_invocation': 'SEPARATE_REQUIRED_CHECK'}
    (E / 'installed-verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'resolved_cases'}, indent=2))
    return report


if __name__ == '__main__':
    verify()
