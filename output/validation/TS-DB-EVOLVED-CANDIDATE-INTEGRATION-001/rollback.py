"""Restore only the integration allowlist; refuse to overwrite later local edits."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import tempfile

EVIDENCE = Path(__file__).resolve().parent
DEFAULT_ROOT = EVIDENCE.parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def atomic_write(path, data):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.ts-install-', suffix='.tmp', delete=False) as out:
            temporary = Path(out.name)
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def target(root, relative):
    root = root.resolve()
    raw = root / relative
    raw.relative_to(root)
    for component in [raw, *raw.parents]:
        if component == root:
            break
        if component.is_symlink() or (hasattr(component, 'is_junction') and component.is_junction()):
            raise ValueError('Refusing redirected restore path: ' + relative)
    path = raw.resolve()
    path.relative_to(root)
    if relative.startswith('.git/') or path == root:
        raise ValueError('Unsafe restore path: ' + relative)
    return path


def restore(root, apply=False, verify=False):
    changes = json.loads((EVIDENCE / 'changes.json').read_text(encoding='utf-8'))
    conflicts = []
    for row in changes:
        current = sha(target(root, row['path']))
        if verify:
            if current != row['before_sha256']:
                conflicts.append(row['path'])
        elif current not in [row['before_sha256'], row['after_sha256']]:
            conflicts.append(row['path'])
        if row['before_sha256'] is not None and sha(EVIDENCE / 'backup' / row['path']) != row['before_sha256']:
            conflicts.append('backup:' + row['path'])
    if conflicts:
        raise ValueError('No files changed; restore conflicts: ' + ', '.join(conflicts))
    if apply and not verify:
        for row in changes:
            path = target(root, row['path'])
            if sha(path) == row['before_sha256']:
                continue
            if row['before_sha256'] is None:
                path.unlink()  # only this exact newly installed file, never recursive deletion
            else:
                atomic_write(path, (EVIDENCE / 'backup' / row['path']).read_bytes())
        return restore(root, verify=True)
    return {'ok': True, 'mode': 'restored-verified' if verify else 'preflight', 'files': len(changes)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=DEFAULT_ROOT)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--apply', action='store_true')
    mode.add_argument('--verify-restored', action='store_true')
    mode.add_argument('--check', action='store_true')
    a = p.parse_args()
    try:
        print(json.dumps(restore(a.root, apply=a.apply, verify=a.verify_restored), indent=2))
    except (ValueError, OSError) as exc:
        print(json.dumps({'ok': False, 'error': str(exc)}, indent=2))
        raise SystemExit(1)
