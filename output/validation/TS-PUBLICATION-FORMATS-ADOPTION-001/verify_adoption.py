"""Verify the adoption of formatos-boceto 0.3.0-rc.1 in the real TrazoStudio environment (read-only on .agents/.codex).

Run from the repository root:  .venv/Scripts/python.exe output/validation/TS-PUBLICATION-FORMATS-ADOPTION-001/verify_adoption.py
"""
import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SKILL = ROOT / '.agents/skills/formatos-boceto'
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1')
QUICK_VALIDATE = Path.home() / '.codex/skills/.system/skill-creator/scripts/quick_validate.py'


def run(cmd, cwd=ROOT):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding='utf-8', env=ENV)


def meta_version(skill):
    m = re.search(r'version:\s*"([^"]+)"', (ROOT / f'.agents/skills/{skill}/SKILL.md').read_text(encoding='utf-8'))
    return m.group(1) if m else None


def main():
    out = {}
    text = tomllib.loads((ROOT / '.codex/agents/dibujante-bocetos.toml').read_text(encoding='utf-8'))['developer_instructions']
    declared = dict(re.findall(r'\.agents/skills/([\w-]+)/SKILL\.md \u2014 ([0-9][\w.\-]*[\w])', text))
    out['agent'] = {'toml_parses': True, 'version': re.search(r'Versi\u00f3n del agente: ([0-9][\w.\-]*[\w])', text).group(1),
                    'declared_dependencies': declared,
                    'installed_metadata_versions': {s: meta_version(s) for s in declared}}
    out['agent']['dependencies_match'] = {s: declared[s] == out['agent']['installed_metadata_versions'][s] for s in declared}
    out['quick_validate'] = {s: run([sys.executable, str(QUICK_VALIDATE), f'.agents/skills/{s}']).stdout.strip()
                             for s in ('formatos-boceto', 'trazostudio-magenta', 'validacion-boceto')}
    checked, broken = 0, []
    for skill in ('formatos-boceto', 'trazostudio-magenta', 'validacion-boceto'):
        for md in (ROOT / f'.agents/skills/{skill}').rglob('*.md'):
            for target in re.findall(r'\]\(([^)#\s]+)\)', md.read_text(encoding='utf-8')):
                if target.startswith('http'):
                    continue
                checked += 1
                if not (md.parent / target).resolve().exists():
                    broken.append(f'{md.relative_to(ROOT).as_posix()} -> {target}')
    out['markdown_links'] = {'checked': checked, 'broken': broken}
    caps = json.loads((SKILL / 'assets/exporter-capabilities.json').read_text(encoding='utf-8'))['exporter_revision']
    out['exporter_revision'] = {'declared_commit': caps['git_commit'], 'head': run(['git', 'rev-parse', 'HEAD']).stdout.strip(),
                                'files_match': {p: run(['git', 'hash-object', p]).stdout.strip() == b for p, b in caps['git_blob_ids'].items()}}
    tests = run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'], cwd=SKILL)
    (HERE / 'installed-tests.txt').write_text(tests.stderr, encoding='utf-8')
    out['installed_tests'] = {'returncode': tests.returncode, 'tail': tests.stderr.strip().splitlines()[-3:],
                              'skipped': [l.split(' (')[0] for l in tests.stderr.splitlines() if 'skipped' in l and '...' in l]}
    out['catalog_validate'] = json.loads(run([sys.executable, 'scripts/resolve_format.py', 'validate'], cwd=SKILL).stdout)
    out['pycache_in_installed_skill'] = [p.relative_to(ROOT).as_posix() for p in SKILL.rglob('__pycache__')]
    (HERE / 'verification.json').write_text(json.dumps(out, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
