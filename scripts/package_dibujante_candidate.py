"""Build immutable drawing-candidate packages and verify their installed bytes.

Uses the candidate lock as the explicit payload list. Never installs, deletes,
generates images, or rebuilds an existing archive. See the release INSTALLATION.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile

ROOT = Path(__file__).resolve().parents[1]
LOCK = 'agents/dibujante-bocetos/dependencies.lock.json'
META = {'MANIFEST.json', 'INVENTORY.txt', 'SHA256SUMS.txt', 'INSTALLATION.md', 'LICENSE'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def safe_path(root, relative):
    rel = PurePosixPath(relative)
    if rel.is_absolute() or '..' in rel.parts or '\\' in relative or ':' in relative:
        raise ValueError('Unsafe payload path: ' + relative)
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError('Payload outside installation root: ' + relative)
    return path


def locked_payload(root):
    lock = json.loads((root / LOCK).read_bytes())
    payload = {LOCK: (root / LOCK).read_bytes()}
    for dep in lock['dependencies']:
        for rel, expected in dep['source_files_sha256'].items():
            name = dep['target'] + '/' + rel
            data = safe_path(root, name).read_bytes()
            expected = lock.get('overlays', {}).get(name, {}).get('sha256', expected)
            if sha(data) != expected:
                raise ValueError('Dependency mismatch: ' + name)
            payload[name] = data
    entries = dict(lock['integration_files_sha256'])
    entries[lock['reused_resolver']['path']] = lock['reused_resolver']['sha256']
    entries.update({r['target']: r['sha256'] for r in lock['integration_resources']})
    for name, expected in entries.items():
        data = safe_path(root, name).read_bytes()
        if sha(data) != expected:
            raise ValueError('Integration mismatch: ' + name)
        payload[name] = data
    payload['LICENSE'] = (root / 'LICENSE').read_bytes()
    return lock, payload


def write_package(path, payload, *, component, version, task, install_base, license_bytes):
    if path.exists():
        raise FileExistsError('Refusing to overwrite immutable package: ' + str(path))
    manifest = {'component': component, 'version': version, 'task': task,
                'status': 'candidate-not-promoted', 'install_base': install_base,
                'files': {name: {'sha256': sha(data), 'bytes': len(data)}
                          for name, data in sorted(payload.items())}}
    files = dict(payload)
    files['LICENSE'] = license_bytes
    files['INSTALLATION.md'] = (
        '# Candidate installation\n\n'
        f'Component: {component} {version}. Candidate; not promoted. License: MIT.\n\n'
        'Verify the archive CRC, manifest and SHA256SUMS.txt before installation. '
        'Extract into a new staging folder. Preserve the prior installation and '
        'its hashes before copying only the manifest payload files into '
        f'`{install_base}` relative to the TrazoStudio root. '
        'Do not copy package metadata as application source or overwrite historical ZIPs.\n\n'
        'Individual skills require their adjacent dependencies and the TrazoStudio '
        'contracts. Use the integrated package for a complete installation. '
        'Compare the old and new inventory; report stale files rather than silently deleting them.\n\n'
        'From the installed root, use the repository .venv Python to run '
        '`scripts/candidate_integration.py dependencies`. Verify the integrated '
        'archive against the installation with '
        '`scripts/package_dibujante_candidate.py verify <integrated.zip> --installed-root .`. '
        'A matching installation does not demonstrate native profile loading, '
        'artistic competence or functional mask quality.\n'
    ).encode('utf-8')
    files['INVENTORY.txt'] = ''.join(
        f'{len(data):>9}  {sha(data)}  {name}\n' for name, data in sorted(payload.items())
    ).encode('utf-8')
    files['MANIFEST.json'] = encoded(manifest)
    files['SHA256SUMS.txt'] = ''.join(
        f'{sha(data)}  {name}\n' for name, data in sorted(files.items())
    ).encode('utf-8')
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 4, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, data)
    result = verify_package(path)
    return {'file': path.name, 'component': component, 'version': version,
            'sha256': sha(path.read_bytes()), 'bytes': path.stat().st_size,
            'payload_files': result['payload_files']}


def verify_package(path, installed_root=None):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if len(set(names)) != len(names) or z.testzip() is not None:
            raise ValueError('Duplicate member or failed CRC: ' + str(path))
        for name in names:
            safe_path(Path.cwd(), name)
        manifest = json.loads(z.read('MANIFEST.json'))
        expected = set(manifest['files']) | META
        if set(names) != expected:
            raise ValueError('Archive differs from explicit inventory: ' + str(path))
        sums = {}
        for line in z.read('SHA256SUMS.txt').decode('utf-8').splitlines():
            digest, name = line.split('  ', 1)
            if name in sums:
                raise ValueError('Duplicate checksum: ' + name)
            sums[name] = digest
        if set(sums) != set(names) - {'SHA256SUMS.txt'}:
            raise ValueError('Incomplete checksum inventory')
        for name, digest in sums.items():
            if sha(z.read(name)) != digest:
                raise ValueError('Checksum mismatch: ' + name)
        for name, item in manifest['files'].items():
            data = z.read(name)
            if sha(data) != item['sha256'] or len(data) != item['bytes']:
                raise ValueError('Manifest mismatch: ' + name)
            if installed_root is not None:
                target = safe_path(installed_root / manifest['install_base'], name)
                if not target.is_file() or target.read_bytes() != data:
                    raise ValueError('Installed bytes differ: ' + name)
        if installed_root is not None and manifest['component'] == 'dibujante-bocetos':
            for dep in json.loads(z.read(LOCK))['dependencies']:
                folder = safe_path(installed_root, dep['target'])
                actual = {p.relative_to(installed_root).as_posix() for p in folder.rglob('*')
                          if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'}
                declared = {name for name in manifest['files'] if name.startswith(dep['target'] + '/')}
                if actual != declared:
                    raise ValueError('Installed skill inventory differs: ' + dep['name'])
    return {'ok': True, 'component': manifest['component'], 'version': manifest['version'],
            'payload_files': len(manifest['files']),
            'installed_bytes_verified': installed_root is not None}


def build(root, output, task):
    lock, payload = locked_payload(root)
    versions = {dep['name']: dep['version'] for dep in lock['dependencies']}
    agent_version = lock['candidate'].split(' ', 1)[1]
    targets = [output / f'dibujante-bocetos-{agent_version}-integrado.zip']
    targets += [output / f'{name}-{version}.zip' for name, version in versions.items()]
    if any(p.exists() for p in targets) or (output / 'MANIFEST.json').exists():
        raise FileExistsError('Release already exists; choose a new candidate revision')
    license_bytes = payload['LICENSE']
    records = [write_package(targets[0], payload, component='dibujante-bocetos',
                             version=agent_version, task=task, install_base='.', license_bytes=license_bytes)]
    for dep, target in zip(lock['dependencies'], targets[1:]):
        prefix = '.agents/skills/'
        files = {name.removeprefix(prefix): data for name, data in payload.items()
                 if name.startswith(dep['target'] + '/')}
        records.append(write_package(target, files, component=dep['name'], version=dep['version'],
                                     task=task, install_base='.agents/skills', license_bytes=license_bytes))
    (output / 'MANIFEST.json').write_bytes(encoded({'task': task, 'status': 'candidate-not-promoted', 'packages': records}))
    (output / 'SHA256SUMS.txt').write_text(''.join(f"{r['sha256']}  {r['file']}\n" for r in records), encoding='utf-8', newline='\n')
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    b = sub.add_parser('build')
    b.add_argument('--root', type=Path, default=ROOT)
    b.add_argument('--output', type=Path, required=True)
    b.add_argument('--task', required=True)
    v = sub.add_parser('verify')
    v.add_argument('archive', type=Path)
    v.add_argument('--installed-root', type=Path)
    args = parser.parse_args()
    if args.command == 'build':
        result = build(args.root.resolve(), args.output.resolve(), args.task)
    else:
        result = verify_package(args.archive, args.installed_root.resolve() if args.installed_root else None)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
