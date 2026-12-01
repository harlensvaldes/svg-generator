"""Package formatos-boceto 0.3.0-rc.1, verify the ZIP and write the inventory with SHA-256 hashes."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'candidate' / 'formatos-boceto'
ZIP = ROOT / 'formatos-boceto-0.3.0-rc.1.zip'
ENV = dict(os.environ, PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def files(base):
    return sorted(p for p in Path(base).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')


def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, env=ENV, capture_output=True, text=True, encoding='utf-8')
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    for cache in SKILL.rglob('__pycache__'):
        shutil.rmtree(cache)
    code, tests = run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'], SKILL)
    (ROOT / 'tests-result.txt').write_text(tests + '\n', encoding='utf-8')
    assert code == 0, tests[-800:]
    code, validate = run([sys.executable, 'scripts/resolve_format.py', 'validate'], SKILL)
    (ROOT / 'catalog-validation.txt').write_text(validate + '\n', encoding='utf-8')
    assert code == 0, validate
    for cache in SKILL.rglob('__pycache__'):
        shutil.rmtree(cache)
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
        for path in files(SKILL):
            info = zipfile.ZipInfo(f'formatos-boceto/{path.relative_to(SKILL).as_posix()}', date_time=(2026, 12, 1, 0, 0, 0))
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(info, path.read_bytes())
    inventory = [{'path': p.relative_to(SKILL).as_posix(), 'bytes': p.stat().st_size, 'sha256': sha(p)} for p in files(SKILL)]
    # portability: extract to a path with spaces and run everything from there
    with tempfile.TemporaryDirectory(prefix='fb portable ') as tmp:
        with zipfile.ZipFile(ZIP) as z:
            assert z.testzip() is None
            z.extractall(tmp)
            names = z.namelist()
        extracted = Path(tmp) / 'formatos-boceto'
        mismatches = [i['path'] for i in inventory if sha(extracted / i['path']) != i['sha256']]
        code1, out1 = run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests'], extracted)
        code2, out2 = run([sys.executable, 'scripts/resolve_format.py', 'validate'], extracted)
        code3, out3 = run([sys.executable, 'scripts/resolve_format.py', 'resolve', 'Para YouTube Shorts', '--format', 'mp4'], extracted)
        portable = {'extract_dir': 'temporary directory with spaces in its name', 'files_in_zip': len(names), 'hash_mismatches': mismatches,
                    'unittest_ok': code1 == 0, 'unittest_tail': out1.splitlines()[-3:], 'validate_ok': code2 == 0,
                    'resolve_ok': code3 == 0 and json.loads(out3)['resolution']['preset_id'] == 'youtube-shorts'}
        if shutil.which('python') or True:
            alt = os.environ.get('NO_PIL_PYTHON')
            if alt:
                c4, o4 = run([alt, 'scripts/resolve_format.py', 'resolve', 'Para YouTube Shorts'], extracted)
                portable['stdlib_only_interpreter_resolve_ok'] = c4 == 0
    assert not portable['hash_mismatches'] and portable['unittest_ok'] and portable['validate_ok'] and portable['resolve_ok'], portable
    manifest = {'package': ZIP.name, 'version': '0.3.0-rc.1', 'zip_sha256': sha(ZIP), 'zip_bytes': ZIP.stat().st_size,
                'files': inventory, 'portability_check': portable}
    (ROOT / 'manifest.json').write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    (ROOT / f'{ZIP.name}.sha256').write_text(f'{manifest["zip_sha256"]}  {ZIP.name}\n', encoding='utf-8')
    print(json.dumps({k: manifest[k] for k in ('package', 'zip_sha256', 'zip_bytes')}, indent=1), len(inventory), 'files', portable)


if __name__ == '__main__':
    main()
