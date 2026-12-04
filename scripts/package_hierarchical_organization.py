"""Versioned instruction distribution only; no drawing or product operations."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from check_organizer_packages import inspect
from package_organizer_adaptation import archive, files_at
from package_microstroke_candidate import installation_manifest

ROOT = Path(__file__).resolve().parents[1]
TASK = 'TS-OT-HIERARCHICAL-SEMANTIC-ORGANIZATION-001'
RELEASE = ROOT / 'output/releases' / TASK / 'candidate-3'
EVIDENCE = ROOT / 'artifacts/evidence' / TASK
BACKUP = ROOT / 'artifacts/backups' / TASK
PREVIOUS = ROOT / 'output/releases/TS-IA-RUNTIME-RECONCILIATION-001'
REUSED = {'inspeccion-trazos': '0.1.0', 'validacion-secuencia': '0.1.0',
          'optimizacion-geometrica': '0.1.0-rc.2'}
META = {'MANIFEST.json', 'INVENTORY.txt', 'SHA256SUMS.txt'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encode(value))


def seal(files, name, version):
    payload = {p: d for p, d in files.items() if p not in META}
    payload['INVENTORY.txt'] = ''.join(f'{len(d):>9}  {p}\n' for p, d in sorted(payload.items())).encode()
    payload['MANIFEST.json'] = encode({'name': name, 'version': version, 'release': TASK,
        'status': 'candidate; not promoted; planning tests only',
        'files': [{'path': p, 'bytes': len(d), 'sha256': sha(d)} for p, d in sorted(payload.items())]})
    payload['SHA256SUMS.txt'] = ''.join(f'{sha(d)}  {p}\n' for p, d in sorted(payload.items())).encode()
    return payload


def preservation():
    before = json.loads((EVIDENCE / 'baseline.json').read_bytes())['protected']
    for name in ['first-build-preservation.json', 'second-build-preservation.json']:
        retained = EVIDENCE / name
        if retained.exists():
            before.update(json.loads(retained.read_bytes()))
    changed = [p for p, digest in before.items()
               if not (ROOT / p).is_file() or sha((ROOT / p).read_bytes()) != digest]
    return {'checked': len(before), 'changed': changed}


def config_before():
    data = (ROOT / '.codex/config.toml').read_bytes()
    expected = json.loads((EVIDENCE / 'baseline.json').read_bytes())['protected']['.codex/config.toml']
    assert sha(data) == expected, 'Existing native registrations changed'
    return data


def build():
    # Refuse before any installed metadata write, even on a partial prior build.
    assert not list((RELEASE / 'packages').glob('*.zip')), 'Immutable candidate exists; do not rebuild'
    assert not preservation()['changed'], 'Protected prestate changed'
    skill = ROOT / '.agents/skills/organizador-estudio'
    sealed = seal(files_at(skill), 'organizador-estudio', '2.1.0-rc.1')
    for name in META:
        (skill / name).write_bytes(sealed[name])
    packages = [archive(RELEASE / 'packages/organizador-estudio-2.1.0-rc.1.zip',
                        {f'organizador-estudio/{p}': d for p, d in sealed.items()})]
    for name, version in REUSED.items():
        old = PREVIOUS / 'packages' / f'{name}-{version}.zip'
        payload, _ = inspect(old)
        assert payload == files_at(ROOT / '.agents/skills' / name), name
        dest = RELEASE / 'packages' / old.name
        shutil.copyfile(old, dest)
        dest.with_suffix('.zip.sha256').write_bytes(f'{sha(dest.read_bytes())}  {dest.name}\n'.encode())
        packages.append({'path': dest.relative_to(ROOT).as_posix(), 'sha256': sha(dest.read_bytes()),
                         'bytes': dest.stat().st_size})
    agent = ROOT / 'agents/organizador-trazos'
    deps = json.loads((agent / 'dependencies.json').read_bytes())
    for entry in deps['skills']:
        item = next(p for p in packages if Path(p['path']).name == f"{entry['name']}-{entry['version']}.zip")
        entry.update(individualArchiveSha256=item['sha256'],
                     payloadFiles=len(files_at(ROOT / '.agents/skills' / entry['name'])))
    write(agent / 'dependencies.json', deps)
    payload = {}
    for name in ['organizador-estudio', *REUSED]:
        payload.update({f'.agents/skills/{name}/{p}': d
                        for p, d in files_at(ROOT / '.agents/skills' / name).items()})
    payload.update({f'agents/organizador-trazos/{p}': d for p, d in files_at(agent).items()})
    payload['.codex/agents/organizador-trazos.toml'] = (ROOT / '.codex/agents/organizador-trazos.toml').read_bytes()
    fragment = b'[agents.organizador-trazos]\ndescription = "Organizacion de secuencias existentes."\nconfig_file = "agents/organizador-trazos.toml"\n'
    payload['adapters/codex/config.fragment.toml'] = fragment
    payload['.codex/config.toml'] = fragment  # Fresh extraction only; never overwrite checkout config.
    for name in ['README.md', 'INSTALLATION.md', 'verify_install.py', 'dependencies.json']:
        payload[name] = (agent / name).read_bytes()
    payload['README.md'] = payload['README.md'].replace(b'](CORE.md)', b'](agents/organizador-trazos/CORE.md)').replace(b'](CHANGE-SCOPE.md)', b'](agents/organizador-trazos/CHANGE-SCOPE.md)')
    payload['LICENSE'] = (ROOT / 'LICENSE').read_bytes()
    snapshot = json.loads((ROOT / '.agents/skills/optimizacion-geometrica/runtime-sources.json').read_bytes())
    manifest = installation_manifest(payload, snapshot)
    payload['installed-payload.json'] = encode(manifest)
    write(RELEASE / 'installed-payload.json', manifest)
    packages.append(archive(RELEASE / 'packages/organizador-trazos-1.2.0-rc.3.zip',
                            seal(payload, 'organizador-trazos', '1.2.0-rc.3')))
    write(RELEASE / 'packages.json', packages)
    (RELEASE / 'packages/SHA256SUMS.txt').write_bytes(''.join(
        f"{p['sha256']}  {Path(p['path']).name}\n" for p in packages).encode())
    return packages


def verify_archives():
    packages = json.loads((RELEASE / 'packages.json').read_bytes())
    reports = []
    for p in packages:
        path = ROOT / p['path']
        assert sha(path.read_bytes()) == p['sha256']
        assert path.with_suffix('.zip.sha256').read_text().split()[0] == p['sha256']
        _, report = inspect(path)
        reports.append(report)
    result = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/check_organizer_packages.py'),
        '--generated', str(RELEASE), '--out', str(EVIDENCE / 'packages-check.json')],
        capture_output=True, check=True)
    assert json.loads(result.stdout)['status'] == 'PASS'
    return reports


def run_verifier(target, manifest):
    return subprocess.run([sys.executable, '-B', str(ROOT / 'agents/organizador-trazos/verify_install.py'),
        '--target', str(target), '--module', str(ROOT / 'studio/herramientas/trazos-deterministas'),
        '--organization-root', str(ROOT), '--manifest', str(manifest)], capture_output=True, text=True, encoding='utf-8')


def verify_installations():
    import zipfile
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp)
        with zipfile.ZipFile(RELEASE / 'packages/organizador-trazos-1.2.0-rc.3.zip') as archive_file:
            archive_file.extractall(target)
        isolated = run_verifier(target, target / 'installed-payload.json')
        checkout = run_verifier(ROOT, RELEASE / 'installed-payload.json')
        assert isolated.returncode == 0, isolated.stdout
        assert checkout.returncode == 0, checkout.stdout
        return {'isolated': json.loads(isolated.stdout), 'checkout': json.loads(checkout.stdout)}


def verify():
    report = {'archives': verify_archives(), 'installations': verify_installations(),
              'preservation': preservation(), 'nativeRecognition': 'Separate fresh-session evidence required',
              'artisticTemporalProduction': 'Not performed; OFICIOS unchanged'}
    assert not report['preservation']['changed']
    config_before()
    report['status'] = 'PASS'
    write(EVIDENCE / 'distribution-verification.json', report)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['build', 'verify'])
    args = parser.parse_args()
    result = build() if args.action == 'build' else verify()
    print(json.dumps({'action': args.action, 'status': 'PASS', 'archives': len(result) if isinstance(result, list) else len(result['archives'])}))
