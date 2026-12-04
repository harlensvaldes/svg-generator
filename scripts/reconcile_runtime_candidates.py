"""Versioned dependency reconciliation only. Never rebuild a historical release.

Run prepare once, build once, then verify. No image, geometry or Git mutation.
Dependencies are distributed and verified as exact bytes, without EOL tolerance.
"""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile

from package_organizer_adaptation import files_at, archive
from package_microstroke_candidate import runtime_snapshot, installation_manifest, check_runtime_descriptor
from check_organizer_packages import inspect

ROOT = Path(__file__).resolve().parents[1]
TASK = 'TS-IA-RUNTIME-RECONCILIATION-001'
RELEASE = ROOT / 'output/releases' / TASK
EVIDENCE = ROOT / 'artifacts/evidence' / TASK
BACKUP = ROOT / 'artifacts/backups' / TASK
META = {'MANIFEST.json', 'INVENTORY.txt', 'SHA256SUMS.txt'}
SKILLS = {'inspeccion-trazos': '0.1.0', 'organizador-estudio': '2.0.0',
          'validacion-secuencia': '0.1.0', 'optimizacion-geometrica': '0.1.0-rc.2'}
COMPOSITOR = ROOT / 'output/validation/TS-DB-PROMPT-COMPOSITION-IMPLEMENTATION-001/composicion-prompt-imagen-0.1.0-rc.1.zip'
INSTRUCTIONS = ['.agents/skills/optimizacion-geometrica/SKILL.md',
                '.agents/skills/optimizacion-geometrica/references/integracion.md',
                '.agents/skills/optimizacion-geometrica/references/operaciones.md',
                '.agents/skills/optimizacion-geometrica/agents/openai.yaml',
                'agents/organizador-trazos/CORE.md', 'agents/dibujante-bocetos/CORE.md']


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encode(value))


def bump(data, drawing=False):
    pairs = [(b'1.1.0-rc.1', b'1.1.0-rc.2')]
    if not drawing:
        pairs += [(b'0.1.0-rc.1', b'0.1.0-rc.2')]
    for old, new in pairs:
        data = data.replace(old, new)
    return data


def seal(files, name, version):
    payload = {p: d for p, d in files.items() if p not in META}
    payload['INVENTORY.txt'] = ''.join(f'{len(d):>9}  {p}\n' for p, d in sorted(payload.items())).encode()
    payload['MANIFEST.json'] = encode({'name': name, 'version': version, 'release': TASK,
        'status': 'candidate; not promoted', 'files': [
            {'path': p, 'bytes': len(d), 'sha256': sha(d)} for p, d in sorted(payload.items())]})
    payload['SHA256SUMS.txt'] = ''.join(f'{sha(d)}  {p}\n' for p, d in sorted(payload.items())).encode()
    return payload


def compositor_equivalence(root=ROOT, target=None):
    target = target or root / '.agents/skills/composicion-prompt-imagen'
    lock_path = RELEASE / 'baseline/drawing-lock.json'
    if not lock_path.exists():
        lock_path = BACKUP / 'agents/dibujante-bocetos/dependencies.lock.json'
    lock = json.loads(lock_path.read_bytes())
    old = next(d for d in lock['dependencies'] if d['name'] == 'composicion-prompt-imagen')
    ending_only = 0
    with zipfile.ZipFile(COMPOSITOR) as z:
        assert z.testzip() is None
        archived = {name.split('/', 1)[1]: z.read(name) for name in z.namelist() if not name.endswith('/')}
    assert files_at(target) == archived, 'Compositor differs from immutable reviewed archive'
    for name, expected in old['source_files_sha256'].items():
        data = archived[name]
        if sha(data) != expected:
            assert sha(data.replace(b'\r\n', b'\n')) == expected, f'Non-EOL content drift: {name}'
            ending_only += 1
    sums = json.loads(archived['SHA256SUMS.json'])
    assert all(sha(archived[name]) == expected for name, expected in sums.items())
    return {'exactArchiveFiles': len(archived), 'archiveSha256': sha(COMPOSITOR.read_bytes()),
            'lineEndingOnlyLockDifferences': ending_only, 'semanticDifferences': [],
            'policy': 'Immutable archive bytes; raw SHA-256, no normalization in preflight. ZIP preserves mixed LF/CRLF per file.'}


def prepare():
    assert not (RELEASE / 'baseline').exists(), 'Preparation already recorded; do not overwrite'
    equivalence = compositor_equivalence()
    write(EVIDENCE / 'compositor-equivalence-before-lock.json', equivalence)
    old_lock = (BACKUP / 'agents/dibujante-bocetos/dependencies.lock.json').read_bytes()
    (RELEASE / 'baseline').mkdir(parents=True)
    (RELEASE / 'baseline/drawing-lock.json').write_bytes(old_lock)
    tracked = set(subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0'))
    before = json.loads((EVIDENCE / 'prestate.json').read_bytes())['files']
    write(RELEASE / 'baseline/historical-archives.json', {
        name: digest for name, digest in before.items() if name.endswith('.zip') and name in tracked})
    # Only version tokens may change in professional/methodological instructions.
    expected = {}
    for name in INSTRUCTIONS:
        data = (BACKUP / name).read_bytes() if (BACKUP / name).exists() else (ROOT / name).read_bytes()
        expected[name] = sha(bump(data, 'dibujante-bocetos' in name))
    write(RELEASE / 'baseline/instructions.json', expected)
    for folder in ['.agents/skills/optimizacion-geometrica', 'agents/organizador-trazos', 'agents/dibujante-bocetos']:
        for path in (ROOT / folder).rglob('*.md'):
            data = path.read_bytes(); path.write_bytes(bump(data, 'dibujante-bocetos' in folder))
    for role in ['organizador-trazos', 'dibujante-bocetos']:
        path = ROOT / f'.codex/agents/{role}.toml'
        data = bump(path.read_bytes(), role == 'dibujante-bocetos')
        if role == 'organizador-trazos':
            old_core = (BACKUP / f'agents/{role}/CORE.md').read_bytes()
            data = data.replace(sha(old_core).encode(), sha((ROOT / f'agents/{role}/CORE.md').read_bytes()).encode())
        path.write_bytes(data)
    descriptor = check_runtime_descriptor(ROOT)
    snapshot = runtime_snapshot(ROOT)
    snapshot.update(snapshot=TASK, consolidatedRuntimeCommit='1c1ff7de96eafc1daa20ee0297bb3bced590319b')
    snapshot['extensions'].append('TS-ANIMATION-MICROSTROKE-REVEAL-INTEGRATION-001')
    snapshot['requiredMethods'] += ['getPlaybackSettings', 'setPlaybackSettings']
    skill = ROOT / '.agents/skills/optimizacion-geometrica'
    write(skill / 'runtime-sources.json', snapshot)
    deps = json.loads((skill / 'dependencies.json').read_bytes())
    deps['version'] = '0.1.0-rc.2'
    deps['runtimeSnapshot']['sha256'] = sha((skill / 'runtime-sources.json').read_bytes())
    deps['extensions'] = snapshot['extensions']
    write(skill / 'dependencies.json', deps)
    sealed = seal(files_at(skill), 'optimizacion-geometrica', '0.1.0-rc.2')
    for name, data in sealed.items():
        (skill / name).write_bytes(data)
    org = ROOT / 'agents/organizador-trazos/dependencies.json'
    deps = json.loads(org.read_bytes()); deps['version'] = '1.1.0-rc.2'
    for d in deps['skills']:
        if d['name'] == 'optimizacion-geometrica':
            d['version'] = '0.1.0-rc.2'
    write(org, deps)
    lock = json.loads(old_lock)
    lock['candidate'] = 'dibujante-bocetos 1.1.0-rc.2'
    lock['deployment']['source_distribution'] = lock['candidate']
    lock['dependencyBytePolicy'] = equivalence['policy']
    for dep in lock['dependencies']:
        if dep['name'] == 'composicion-prompt-imagen':
            dep['source_files_sha256'] = {name: sha((ROOT / dep['target'] / name).read_bytes()) for name in dep['source_files_sha256']}
            dep['immutableArchiveSha256'] = equivalence['archiveSha256']
    write(ROOT / 'agents/dibujante-bocetos/dependencies.lock.json', lock)
    write(EVIDENCE / 'runtime-descriptor.json', descriptor)


def config_fragment(role):
    return f'[agents.{role}]\nconfig_file="agents/{role}.toml"\n'.encode()


def build():
    assert not list((RELEASE / 'packages').glob('*.zip')), 'Immutable output exists; no rebuild permitted'
    skill = ROOT / '.agents/skills/optimizacion-geometrica'
    assert json.loads((skill / 'MANIFEST.json').read_bytes())['version'] == '0.1.0-rc.2'
    packages = []
    for name, version in SKILLS.items():
        dest = RELEASE / 'packages' / f'{name}-{version}.zip'
        if name == 'optimizacion-geometrica':
            packages.append(archive(dest, {f'{name}/{p}': d for p, d in files_at(skill).items()}))
        else:
            old = ROOT / 'output/releases/TS-OT-MICROSTROKE-OPTIMIZATION-SKILL-001/packages' / dest.name
            data, _ = inspect(old); assert data == files_at(ROOT / '.agents/skills' / name)
            dest.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(old, dest)
            dest.with_suffix('.zip.sha256').write_bytes(f'{sha(dest.read_bytes())}  {dest.name}\n'.encode())
            packages.append({'path': dest.relative_to(ROOT).as_posix(), 'sha256': sha(dest.read_bytes()), 'bytes': dest.stat().st_size})
    org = ROOT / 'agents/organizador-trazos'
    deps = json.loads((org / 'dependencies.json').read_bytes())
    for entry in deps['skills']:
        package = next(p for p in packages if Path(p['path']).name == f"{entry['name']}-{entry['version']}.zip")
        entry.update(individualArchiveSha256=package['sha256'], payloadFiles=len(files_at(ROOT / '.agents/skills' / entry['name'])))
    write(org / 'dependencies.json', deps)
    payload = {f'.agents/skills/{name}/{p}': d for name in SKILLS for p, d in files_at(ROOT / '.agents/skills' / name).items()}
    payload.update({f'agents/organizador-trazos/{p}': d for p, d in files_at(org).items()})
    payload['.codex/agents/organizador-trazos.toml'] = (ROOT / '.codex/agents/organizador-trazos.toml').read_bytes()
    payload['.codex/config.toml'] = config_fragment('organizador-trazos')
    payload['adapters/codex/config.fragment.toml'] = payload['.codex/config.toml']
    for name in ['README.md', 'INSTALLATION.md', 'verify_install.py', 'dependencies.json']:
        payload[name] = (org / name).read_bytes()
    payload['README.md'] = payload['README.md'].replace(b'](CORE.md)', b'](agents/organizador-trazos/CORE.md)')
    payload['LICENSE'] = (ROOT / 'LICENSE').read_bytes()
    snapshot = json.loads((skill / 'runtime-sources.json').read_bytes())
    manifest = installation_manifest(payload, snapshot)
    payload['installed-payload.json'] = encode(manifest)
    write(RELEASE / 'installed-payload.json', manifest)
    packages.append(archive(RELEASE / 'packages/organizador-trazos-1.1.0-rc.2.zip', seal(payload, 'organizador-trazos', '1.1.0-rc.2')))
    write(RELEASE / 'packages.json', packages)
    drawing = {}
    lock = json.loads((ROOT / 'agents/dibujante-bocetos/dependencies.lock.json').read_bytes())
    for dep in lock['dependencies']:
        drawing.update({dep['target'] + '/' + p: d for p, d in files_at(ROOT / dep['target']).items()})
    for resource in lock.get('integration_resources', []):
        drawing[resource['target']] = (ROOT / resource['target']).read_bytes()
    for folder in ['agents/dibujante-bocetos', 'docs/dibujante-bocetos']:
        drawing.update({folder + '/' + p: d for p, d in files_at(ROOT / folder).items()})
    for name in ['candidate_integration.py', 'resolve_style_catalogs.py']:
        drawing['scripts/' + name] = (ROOT / 'scripts' / name).read_bytes()
    drawing['.codex/agents/dibujante-bocetos.toml'] = (ROOT / '.codex/agents/dibujante-bocetos.toml').read_bytes()
    drawing['.codex/config.toml'] = config_fragment('dibujante-bocetos')
    drawing['adapters/codex/config.fragment.toml'] = drawing['.codex/config.toml']
    drawing['LICENSE'] = (ROOT / 'LICENSE').read_bytes()
    drawing['README.md'] = b'Candidate 1.1.0-rc.2, not stable. Run python -B scripts/candidate_integration.py dependencies. No image is authorized by installation. See INSTALLATION.md.\n'
    drawing['INSTALLATION.md'] = b'Extract in a fresh directory, verify MANIFEST/SHA256SUMS first, run strict dependencies preflight. Copy .agents, agents, scripts and docs preserving archive bytes. Merge adapters/codex/config.fragment.toml into existing .codex/config.toml; never replace unrelated registrations. Do not normalize LF/CRLF, reserialize JSON, or alter BOM/encoding. Raw hashes reject every changed byte, including EOL changes. Native recognition requires a fresh native session.\n'
    drawing_package = archive(RELEASE / 'packages/dibujante-bocetos-1.1.0-rc.2.zip', seal(drawing, 'dibujante-bocetos', '1.1.0-rc.2'))
    write(RELEASE / 'drawing-package.json', drawing_package)
    (RELEASE / 'packages/SHA256SUMS.txt').write_bytes(''.join(f"{p['sha256']}  {Path(p['path']).name}\n" for p in [*packages, drawing_package]).encode())


def extract_drawing(target):
    with zipfile.ZipFile(RELEASE / 'packages/dibujante-bocetos-1.1.0-rc.2.zip') as z:
        assert z.testzip() is None
        z.extractall(target)


def preservation():
    # This portable inventory also works in a new clone without local dossiers.
    before = json.loads((RELEASE / 'baseline/historical-archives.json').read_bytes())
    session = EVIDENCE / 'prestate.json'
    if session.exists():
        before.update(json.loads(session.read_bytes())['files'])
    allowed = ['.agents/skills/optimizacion-geometrica/', 'agents/organizador-trazos/', 'agents/dibujante-bocetos/',
               '.codex/agents/organizador-trazos.toml', '.codex/agents/dibujante-bocetos.toml']
    unexpected = [name for name, digest in before.items() if not any(name.startswith(prefix) for prefix in allowed)
                  and (not (ROOT / name).exists() or sha((ROOT / name).read_bytes()) != digest)]
    return {'unexpectedChanges': unexpected, 'inventoried': len(before)}


def verify():
    archives = [*json.loads((RELEASE / 'packages.json').read_bytes()), json.loads((RELEASE / 'drawing-package.json').read_bytes())]
    for p in archives:
        path = ROOT / p['path']; assert sha(path.read_bytes()) == p['sha256']; inspect(path)
    # The existing independent checker enforces full exact reuse across all four skills.
    subprocess.run([sys.executable, str(ROOT / 'scripts/check_organizer_packages.py'), '--generated', str(RELEASE), '--out', str(EVIDENCE / 'organizer-packages.json')], check=True, capture_output=True)
    snapshot = json.loads((ROOT / '.agents/skills/optimizacion-geometrica/runtime-sources.json').read_bytes())
    check_runtime_descriptor(ROOT)
    for group, prefix in [('sharedModuleSource', 'studio/herramientas/trazos-deterministas/'), ('organizationSource', '')]:
        for row in snapshot[group]:
            assert sha((ROOT / (prefix + row['path'])).read_bytes().replace(b'\r\n', b'\n')) == row['sha256Lf']
    expected = json.loads((RELEASE / 'baseline/instructions.json').read_bytes())
    assert all(sha((ROOT / name).read_bytes()) == digest for name, digest in expected.items()), 'Instructions changed beyond version tokens'
    for role in ['organizador-trazos', 'dibujante-bocetos']:
        profile = tomllib.loads((ROOT / f'.codex/agents/{role}.toml').read_text(encoding='utf-8'))
        assert (ROOT / f'agents/{role}/CORE.md').read_text(encoding='utf-8') in profile['developer_instructions']
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp)
        with zipfile.ZipFile(RELEASE / 'packages/organizador-trazos-1.1.0-rc.2.zip') as z:
            z.extractall(target)
        command = [sys.executable, str(target / 'verify_install.py'), '--module', str(ROOT / 'studio/herramientas/trazos-deterministas'), '--organization-root', str(ROOT)]
        extracted = subprocess.run(command + ['--target', str(target), '--manifest', str(target / 'installed-payload.json')], check=True, capture_output=True)
        checkout = subprocess.run(command + ['--target', str(ROOT), '--manifest', str(RELEASE / 'installed-payload.json')], check=True, capture_output=True)
        # Verify the separately extracted skill against the exact copy installed above.
        isolated, _ = inspect(RELEASE / 'packages/optimizacion-geometrica-0.1.0-rc.2.zip')
        assert isolated == files_at(target / '.agents/skills/optimizacion-geometrica')
        drawing_target = target / 'drawing'; extract_drawing(drawing_target)
        drawing = subprocess.run([sys.executable, '-B', str(drawing_target / 'scripts/candidate_integration.py'), 'dependencies'], check=True, capture_output=True)
    preserved = preservation(); assert not preserved['unexpectedChanges'], preserved
    report = {'status': 'PASS', 'archives': len(archives), 'instructionsVersionOnly': True,
              'skillIsolatedExactMatch': True, 'organizerExtracted': json.loads(extracted.stdout),
              'organizerCheckout': json.loads(checkout.stdout), 'drawingExtracted': json.loads(drawing.stdout),
              'preservation': preserved, 'nativeRecognition': 'Separate fresh-session check, not inferred from hashes'}
    write(EVIDENCE / 'distribution-verification.json', report)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'build', 'verify'])
    action = parser.parse_args().action
    result = globals()[action]()
    print(json.dumps({'action': action, 'status': result.get('status') if isinstance(result, dict) else 'done'}))
