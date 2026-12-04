"""Package the authorized microstroke skill/organizer candidate, without product edits.

Build once after the candidate payload is reviewed. An explicit rebuild preserves
the previous task packages under artifacts/backups; historical releases are never
modified. External runtime implementations remain outside the distributables.
"""
from pathlib import Path
import argparse
import datetime
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile

from package_organizer_adaptation import archive, files_at
from check_organizer_packages import inspect

ROOT = Path(__file__).resolve().parents[1]
TASK = 'TS-OT-MICROSTROKE-OPTIMIZATION-SKILL-001'
RELEASE = ROOT / 'output/releases' / TASK
EVIDENCE = ROOT / 'artifacts/evidence' / TASK
SKILL = ROOT / '.agents/skills/optimizacion-geometrica'
AGENT = ROOT / 'agents/organizador-trazos'
PIN = 'fb490ce214052d3dc700c4dd114da8ece72e808f96c229904565697beccff59d'
VERSIONS = {'inspeccion-trazos': '0.1.0', 'organizador-estudio': '2.0.0',
            'validacion-secuencia': '0.1.0', 'optimizacion-geometrica': '0.1.0-rc.1'}
REQUIRED_METHODS = ['getCapabilities', 'getDocument', 'inspect', 'query', 'select',
                    'diagnose', 'diagnosticResults', 'diagnosticEvidence', 'compareGeometry',
                    'simulateDeleteStrokes', 'inspectDeletionImpact', 'deleteStrokes',
                    'findMergeCandidates', 'simulateMergeStrokes', 'mergeStrokes',
                    'getRequestStatus', 'reconcile', 'undo', 'redo']
META = {'MANIFEST.json', 'INVENTORY.txt', 'SHA256SUMS.txt'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encoded(value))


def seal_payload(files, name, version):
    payload = {p: d for p, d in files.items() if p not in META}
    payload['INVENTORY.txt'] = ''.join(f'{len(d):>9}  {p}\n' for p, d in sorted(payload.items())).encode('utf-8')
    payload['MANIFEST.json'] = encoded({'name': name, 'version': version, 'release': TASK,
                                      'status': 'candidate; not promoted',
                                      'files': [{'path': p, 'bytes': len(d), 'sha256': sha(d)} for p, d in sorted(payload.items())]})
    payload['SHA256SUMS.txt'] = ''.join(f'{sha(d)}  {p}\n' for p, d in sorted(payload.items())).encode('utf-8')
    return payload


def runtime_snapshot(root):
    module = root / 'studio/herramientas/trazos-deterministas'
    shared = []
    for name, data in files_at(module).items():
        if Path(name).suffix not in {'.js', '.json'} or name.startswith(('tests/', 'examples/', 'dist/')):
            continue
        shared.append({'path': name, 'sha256Lf': sha(data.replace(b'\r\n', b'\n'))})
    organization = [{'path': p.relative_to(root).as_posix(), 'sha256Lf': sha(p.read_bytes().replace(b'\r\n', b'\n'))}
                    for p in sorted((root / 'studio/static').iterdir())
                    if p.is_file() and p.suffix in {'.js', '.json', '.html', '.css'}]
    return {'schema': 1, 'snapshot': TASK, 'scope': 'current source extensions; historical archive hashes do not certify these additions',
            'extensions': ['TS-ENGINE-GEOMETRIC-DIAGNOSTICS-001', 'TS-ENGINE-STROKE-DELETION-001',
                           'TS-ENGINE-STROKE-MERGE-EXACT-001', 'TS-ENGINE-STROKE-MERGE-PROXIMITY-001',
                           'TS-PROJECT-PERSISTENCE-INTEGRITY-001'],
            'dependency': {'version': '0.1.0-rc.4', 'contract': 1, 'editorDocumentSha256Lf': PIN},
            'organization': {'version': '0.1.0-rc.2', 'contract': 1},
            'requiredMethods': REQUIRED_METHODS, 'sharedModuleSource': shared, 'organizationSource': organization,
            'liveDiscoveryRequired': True, 'runtimeBundled': False}


def installation_manifest(payload, snapshot):
    return {'files': [{'path': p, 'bytes': len(d), 'sha256': sha(d)} for p, d in sorted(payload.items())
                      if p.startswith(('.agents/', '.codex/', 'agents/')) and p != '.codex/config.toml'],
            **{name: snapshot[name] for name in ['sharedModuleSource', 'organizationSource', 'dependency', 'organization']},
            'requiredMethods': snapshot['requiredMethods'],
            'configPolicy': 'Do not hash/replace unrelated user config; verifier checks existing organizer registration semantically.',
            'nativeRecognition': 'requires fresh native session; not established by hashes',
            'liveStudio': 'requires actual page discovery; offline descriptor is separate evidence'}


def check_runtime_descriptor(root):
    result = subprocess.run(['node', '-e', "const k=require('./studio/herramientas/trazos-deterministas/src/node.js').toolkit();const c=require('./studio/static/structured-organization.js').capabilities();console.log(JSON.stringify({tool:k.tool,editorDocument:k.editorDocument,organization:{name:c.name,version:c.version,contract:c.contract,methods:Object.keys(c.methods)}}))"],
                            cwd=root, check=True, capture_output=True, text=True, encoding='utf-8', timeout=30)
    identity = json.loads(result.stdout)
    assert identity['tool']['version'] == '0.1.0-rc.4' and identity['tool']['contract'] == 1
    assert identity['editorDocument']['matches'] and identity['editorDocument']['pinned'] == PIN
    org = identity['organization']
    assert org['name'] == 'studio-organization' and org['version'] == '0.1.0-rc.2' and org['contract'] == 1
    assert set(REQUIRED_METHODS) <= set(org['methods'])
    return identity


def copy_stable_archive(name, version, destination):
    source = ROOT / 'output/releases/TS-OT-RELEASE-1.0.0-001/packages' / f'{name}-{version}.zip'
    assert source.is_file(), f'Missing immutable stable archive: {source}'
    original, report = inspect(source)
    assert original == files_at(ROOT / '.agents/skills' / name), f'Installed stable skill differs: {name}'
    assert not destination.exists(), f'Do not overwrite {destination}'
    destination.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(source, destination)
    digest = sha(destination.read_bytes())
    destination.with_suffix('.zip.sha256').write_text(f'{digest}  {destination.name}\n', encoding='utf-8', newline='\n')
    return {'path': destination.relative_to(ROOT).as_posix(), 'sha256': digest, 'bytes': destination.stat().st_size,
            'reusedFrom': source.relative_to(ROOT).as_posix(), 'unchangedStable': True}


def preserve_previous_build():
    if not (RELEASE / 'packages').exists():
        return
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    backup = ROOT / 'artifacts/backups' / TASK / 'superseded-builds' / stamp
    backup.parent.mkdir(parents=True, exist_ok=True)
    # Resolve before moving: all affected paths must remain inside this task's directories.
    assert RELEASE.resolve().is_relative_to((ROOT / 'output/releases').resolve())
    assert backup.resolve().is_relative_to((ROOT / 'artifacts/backups' / TASK).resolve())
    shutil.copytree(RELEASE, backup)
    for file in (RELEASE / 'packages').iterdir():
        assert file.is_file(), f'Unexpected package directory: {file}'
        file.unlink()
    write(EVIDENCE / 'superseded-last-build.json', {'backup': backup.relative_to(ROOT).as_posix(), 'reason': 'explicit --rebuild'})


def build(rebuild=False):
    if rebuild:
        preserve_previous_build()
    assert not list((RELEASE / 'packages').glob('*.zip')), 'Existing candidate archives: preserve with explicit --rebuild'
    assert SKILL.is_dir() and '0.1.0-rc.1' in (SKILL / 'SKILL.md').read_text(encoding='utf-8')
    assert '1.1.0-rc.1' in (AGENT / 'CORE.md').read_text(encoding='utf-8')
    runtime = check_runtime_descriptor(ROOT); snapshot = runtime_snapshot(ROOT)
    write(SKILL / 'runtime-sources.json', snapshot)
    dependency = json.loads((SKILL / 'dependencies.json').read_text(encoding='utf-8'))
    dependency['runtimeSnapshot'] = {'path': 'runtime-sources.json', 'sha256': sha((SKILL / 'runtime-sources.json').read_bytes())}
    write(SKILL / 'dependencies.json', dependency)
    sealed = seal_payload(files_at(SKILL), 'optimizacion-geometrica', '0.1.0-rc.1')
    for name, data in sealed.items():
        (SKILL / name).write_bytes(data)
    packages = []
    for name, version in VERSIONS.items():
        destination = RELEASE / 'packages' / f'{name}-{version}.zip'
        if name == 'optimizacion-geometrica':
            packages.append(archive(destination, {f'{name}/{p}': d for p, d in sealed.items()}))
        else:
            packages.append(copy_stable_archive(name, version, destination))
    dependencies = json.loads((AGENT / 'dependencies.json').read_text(encoding='utf-8'))
    for entry in dependencies['skills']:
        item = next(p for p in packages if Path(p['path']).name == f"{entry['name']}-{entry['version']}.zip")
        entry['individualArchiveSha256'] = item['sha256']
        entry['payloadFiles'] = len(files_at(ROOT / '.agents/skills' / entry['name']))
    write(AGENT / 'dependencies.json', dependencies)
    payload = {}
    for name in VERSIONS:
        payload.update({f'.agents/skills/{name}/{p}': d for p, d in files_at(ROOT / '.agents/skills' / name).items()})
    payload.update({f'agents/organizador-trazos/{p}': d for p, d in files_at(AGENT).items()})
    payload['.codex/agents/organizador-trazos.toml'] = (ROOT / '.codex/agents/organizador-trazos.toml').read_bytes()
    fragment = b'[agents.organizador-trazos]\ndescription = "Organizador TrazoStudio candidato con acabado selectivo de microtrazos."\nconfig_file = "agents/organizador-trazos.toml"\n'
    payload['adapters/codex/config.fragment.toml'] = fragment
    # Sample for an extracted fresh installation, never a replacement of live user config.
    payload['.codex/config.toml'] = fragment
    payload['CONFIGURATION.md'] = b'Use adapters/codex/config.fragment.toml additively. The .codex/config.toml file is only a fresh-installation sample; preserve unrelated user tables.\n'
    for name in ['README.md', 'INSTALLATION.md', 'verify_install.py', 'dependencies.json']:
        payload[name] = (AGENT / name).read_bytes()
    payload['README.md'] = payload['README.md'].decode('utf-8').replace('](CORE.md)', '](agents/organizador-trazos/CORE.md)').encode('utf-8')
    installed = installation_manifest(payload, snapshot)
    payload['installed-payload.json'] = encoded(installed)
    payload['LICENSE'] = (ROOT / 'LICENSE').read_bytes()
    complete = seal_payload(payload, 'organizador-trazos', '1.1.0-rc.1')
    packages.append(archive(RELEASE / 'packages/organizador-trazos-1.1.0-rc.1.zip', complete))
    write(RELEASE / 'packages.json', packages)
    write(RELEASE / 'installed-payload.json', installed)
    write(RELEASE / 'dependency-verification.json', {'status': 'PASS', 'offlineDescriptor': runtime,
                                                   'snapshotSha256': sha((SKILL / 'runtime-sources.json').read_bytes()),
                                                   'liveStudio': 'separate discovery required'})
    (RELEASE / 'packages/SHA256SUMS.txt').write_text(''.join(f"{p['sha256']}  {Path(p['path']).name}\n" for p in packages), encoding='utf-8', newline='\n')
    write(EVIDENCE / 'package-build.json', {'status': 'PASS', 'task': TASK, 'packages': packages,
                                         'stableSkillsByteIdentical': True, 'runtimeBundled': False})
    return packages


def verify():
    # Independent existing checker validates every CRC/manifest/hash and exact skill reuse.
    subprocess.run([sys.executable, str(ROOT / 'scripts/check_organizer_packages.py'), '--generated', str(RELEASE),
                    '--out', str(EVIDENCE / 'package-verification.json')], cwd=ROOT, check=True)
    module = ROOT / 'studio/herramientas/trazos-deterministas'
    command = [sys.executable, str(AGENT / 'verify_install.py'), '--module', str(module), '--organization-root', str(ROOT)]
    runs = []
    temp_root = ROOT / 'artifacts/tmp'; temp_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=temp_root) as tmp:
        target = Path(tmp)
        with zipfile.ZipFile(RELEASE / 'packages/organizador-trazos-1.1.0-rc.1.zip') as archive_file:
            archive_file.extractall(target)
        for name, install_target, manifest in [('checkout', ROOT, RELEASE / 'installed-payload.json'),
                                               ('extracted', target, target / 'installed-payload.json')]:
            result = subprocess.run(command + ['--target', str(install_target), '--manifest', str(manifest)],
                                    cwd=ROOT, capture_output=True, text=True, encoding='utf-8', timeout=30)
            report = json.loads(result.stdout); report['targetKind'] = name; runs.append(report)
            assert result.returncode == 0, result.stdout + result.stderr
    write(EVIDENCE / 'installed-verification.json', {'status': 'PASS', 'runs': runs})
    print(json.dumps({'status': 'PASS', 'archives': 5, 'installedFiles': runs[0]['filesChecked'],
                      'runtimeMethods': len(runs[0]['organizationOfflineDescriptor']['methods']),
                      'liveStudio': 'separate discovery required', 'nativeRecognition': 'separate evidence required'}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['build', 'verify'])
    parser.add_argument('--rebuild', action='store_true', help='Preserve previous task build before replacing its archives')
    args = parser.parse_args()
    if args.action == 'build':
        print(json.dumps({'packages': build(args.rebuild)}, ensure_ascii=False))
    else:
        assert not args.rebuild, '--rebuild applies only to build'
        verify()


if __name__ == '__main__':
    main()
