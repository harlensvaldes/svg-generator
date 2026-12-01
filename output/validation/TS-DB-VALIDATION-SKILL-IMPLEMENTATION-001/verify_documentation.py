"""Verification of this delivery only; not a production sketch validator.

Run from the repository root with: python -X utf8 <this-file>
The before inventory must already exist. No engine execution or image generation.
"""
from pathlib import Path
import ast
import hashlib
import json
import re
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SKILL = ROOT / '.agents/skills/validacion-boceto'
EXPECTED = {'SKILL.md', 'README.md', 'references/quality-contract.md',
            'references/adaptive-visual-inspection.md',
            'references/defect-classification.md', 'references/technical-validation.md'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    before = json.loads((OUT / 'preservation-before.json').read_text(encoding='utf-8'))
    files = sorted(p for p in SKILL.rglob('*') if p.is_file())
    actual = {p.relative_to(SKILL).as_posix() for p in files}
    broken, external_runtime, whitespace, invalid_text = [], [], [], []
    link_count = 0
    for path in files:
        text = path.read_text(encoding='utf-8')
        if '\ufffd' in text or '[TODO:' in text:
            invalid_text.append(path.relative_to(SKILL).as_posix())
        if any(line != line.rstrip() for line in text.splitlines()):
            whitespace.append(path.relative_to(SKILL).as_posix())
        for target in re.findall(r'\]\(([^)]+)\)', text):
            link_count += 1
            resolved = (path.parent / target).resolve()
            if not resolved.is_file():
                broken.append([path.relative_to(SKILL).as_posix(), target])
            if path.name != 'README.md' and not resolved.is_relative_to(SKILL):
                external_runtime.append([str(path), target])

    validator = Path('C:/Users/cvaldes/.codex/skills/.system/skill-creator/scripts/quick_validate.py')
    process = subprocess.run([sys.executable, '-X', 'utf8', str(validator), str(SKILL)],
                             capture_output=True, text=True, encoding='utf-8')
    (OUT / 'frontmatter-validation.txt').write_text(
        process.stdout + process.stderr, encoding='utf-8')
    # Local syntax-only interface verification: no import/execution of the motor.
    tree = ast.parse((ROOT / 'svg_generator/engine.py').read_text(encoding='utf-8'))
    convert = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'convert_image')
    interface_ok = ('image_bytes' in [a.arg for a in convert.args.args]
                    and '_diagnostic' in [a.arg for a in convert.args.kwonlyargs])

    changed = [p for p, h in before['files'].items() if not (ROOT / p).is_file() or sha(ROOT / p) != h]
    # Find additions in the same explicitly declared preservation scope.
    current = {p.relative_to(ROOT).as_posix() for p in ROOT.iterdir() if p.is_file()}
    for base in before['scope'][:-1]:
        current.update(p.relative_to(ROOT).as_posix() for p in (ROOT / base).rglob('*') if p.is_file())
    added = sorted(current - before['files'].keys())
    allowed_prefixes = ('.agents/skills/validacion-boceto/', OUT.relative_to(ROOT).as_posix() + '/')
    unexpected = [p for p in added if not p.startswith(allowed_prefixes)]
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    skill_hashes = {p.relative_to(SKILL).as_posix(): sha(p) for p in files}
    (OUT / 'skill-manifest.sha256').write_text(''.join(f'{h}  {p}\n' for p, h in skill_hashes.items()), encoding='utf-8')
    archive = OUT / 'validacion-boceto-0.1.0.zip'
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for path in files:
            z.write(path, 'validacion-boceto/' + path.relative_to(SKILL).as_posix())
    with zipfile.ZipFile(archive) as z:
        zip_ok = z.testzip() is None and len(z.namelist()) == len(EXPECTED) and all(
            hashlib.sha256(z.read('validacion-boceto/' + p)).hexdigest() == h for p, h in skill_hashes.items())
    (OUT / 'validacion-boceto-0.1.0.zip.sha256').write_text(sha(archive) + '  ' + archive.name + '\n', encoding='utf-8')
    diff = subprocess.run(['git', 'diff', '--check'], cwd=ROOT, capture_output=True, text=True)
    result = {
        'scope': 'documentary verification only; not functional skill acceptance',
        'inventory_exact': actual == EXPECTED, 'skill_files': len(files),
        'frontmatter_exit': process.returncode, 'frontmatter_output': process.stdout.strip(),
        'version_metadata': 'version: "0.1.0"' in (SKILL / 'SKILL.md').read_text(encoding='utf-8'),
        'relative_links_checked': link_count, 'broken_links': broken,
        'external_runtime_references': external_runtime, 'invalid_text': invalid_text,
        'trailing_whitespace': whitespace, 'engine_interface_ast_verified': interface_ok,
        'engine_sha256': sha(ROOT / 'svg_generator/engine.py'),
        'preexisting_checked': len(before['files']), 'preexisting_changed_or_missing': changed,
        'baseline_files_checked': sum(p.startswith('output/baselines/') for p in before['files']),
        'unexpected_additions': unexpected, 'head_before': before['head'], 'head_after': head,
        'skill_sha256': skill_hashes, 'zip_content_verified': zip_ok,
        'git_diff_check_exit': diff.returncode, 'git_diff_check_output': diff.stdout + diff.stderr,
        'independent_behavior_tests': 'NOT RUN; proposal only',
        'functional_skill_approval': 'NOT DECLARED',
    }
    ok = (actual == EXPECTED and process.returncode == 0 and result['version_metadata']
          and not any([broken, external_runtime, whitespace, invalid_text, changed, unexpected])
          and interface_ok and head == before['head'] and zip_ok and diff.returncode == 0)
    result['documentary_automated_result'] = 'PASS' if ok else 'FAIL'
    (OUT / 'verification.json').write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps({k: result[k] for k in ['documentary_automated_result', 'skill_files',
          'relative_links_checked', 'preexisting_checked', 'preexisting_changed_or_missing',
          'baseline_files_checked', 'unexpected_additions', 'functional_skill_approval']}))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
