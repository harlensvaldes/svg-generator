"""Install the reviewed file allowlist transactionally, preserving concurrent edits."""
import json
from rollback import EVIDENCE, DEFAULT_ROOT, sha, target, restore, atomic_write


def install(root):
    changes = json.loads((EVIDENCE / 'changes.json').read_text(encoding='utf-8'))
    for row in changes:
        if sha(target(root, row['path'])) != row['before_sha256']:
            raise ValueError('Local prestate changed; nothing installed: ' + row['path'])
        if sha(EVIDENCE / 'staged' / row['path']) != row['after_sha256']:
            raise ValueError('Staged content changed: ' + row['path'])
    try:
        for row in changes:
            dst = target(root, row['path'])
            dst.parent.mkdir(parents=True, exist_ok=True)
            atomic_write(dst, (EVIDENCE / 'staged' / row['path']).read_bytes())
        for row in changes:
            assert sha(target(root, row['path'])) == row['after_sha256'], row['path']
    except Exception:
        restore(root, apply=True)
        raise
    return {'ok': True, 'files': len(changes), 'root': str(root)}


if __name__ == '__main__':
    print(json.dumps(install(DEFAULT_ROOT), indent=2))
