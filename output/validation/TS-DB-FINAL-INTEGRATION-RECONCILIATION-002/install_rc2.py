from pathlib import Path
import hashlib, json, os, sys, tempfile, tomllib, zipfile

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
sha=lambda b:hashlib.sha256(b).hexdigest()
manifest=json.loads((HERE/'manifest.json').read_text(encoding='utf8'))
expected=json.loads((HERE/'preinstallation-hashes.json').read_text(encoding='utf8'))
archive=HERE/'dibujante-bocetos-1.0.0-rc.2-reconciled-staged.zip'
expected_zip='17bc6c8e151ca609f1e428e3c931f2c1d10f2f959c23530d8f935ea071ece335'
scopes=['.agents/skills/formatos-boceto','.agents/skills/trazostudio-magenta','.agents/skills/validacion-boceto','.agents/skills/organizador-estudio','svg_generator','studio','output/baselines']
targets=[p for p in manifest['files'] if p.startswith('.agents/skills/trazostudio-magenta/') or p.startswith('.agents/skills/validacion-boceto/') or p=='.codex/agents/dibujante-bocetos.toml']
def fail(message): raise RuntimeError(message)
def files(root): return {p.relative_to(ROOT).as_posix() for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc'}
def audit(state):
    bad=[p for p,h in state.items() if not (ROOT/p).is_file() or sha((ROOT/p).read_bytes())!=h]
    for folder in scopes:
        present=files(ROOT/folder) if (ROOT/folder).exists() else set()
        known={p for p in state if p.startswith(folder+'/')}
        bad.extend(sorted(present-known)); bad.extend(sorted(known-present))
    if bad: fail('Concurrent or unexpected changes: '+', '.join(sorted(set(bad))))
def main():
    audit(expected)
    if sha(archive.read_bytes())!=expected_zip: fail('Archive hash mismatch')
    cfg=tomllib.loads((ROOT/'.codex/config.toml').read_text(encoding='utf8'))
    if cfg['agents']['dibujante-bocetos']['config_file']!='agents/dibujante-bocetos.toml': fail('Agent registration differs')
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None or set(z.namelist())!=set(manifest['files'])|{'MANIFEST.json'}: fail('Archive entries mismatch')
        if json.loads(z.read('MANIFEST.json'))!=manifest: fail('Embedded manifest mismatch')
        if any(sha(z.read(p))!=h for p,h in manifest['files'].items()): fail('Archive member mismatch')
        if any(p not in expected for p in targets): fail('Unexpected new target: stop')
        for p,h in manifest['files'].items():
            if p.startswith('.agents/skills/formatos-boceto/') and (not (ROOT/p).is_file() or sha((ROOT/p).read_bytes())!=h): fail('Installed formatos differs: '+p)
        backup=HERE/'installation-backup'
        if backup.exists(): fail('Backup already exists; stop')
        for p in targets:
            dest=backup/p; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes((ROOT/p).read_bytes())
        changes=[p for p in targets if expected[p]!=manifest['files'][p]]
        log={'status':'INSTALLING','installed':[],'package_sha256':expected_zip}
        logpath=HERE/'installation-log.json'
        logpath.write_text(json.dumps(log,indent=2),encoding='utf8')
        for p in changes:
            audit(expected)
            target=ROOT/p; data=z.read(p)
            fd,tmp=tempfile.mkstemp(prefix='.rc2-',dir=target.parent)
            try:
                with os.fdopen(fd,'wb') as out: out.write(data); out.flush(); os.fsync(out.fileno())
                if sha(target.read_bytes())!=expected[p]: fail('Concurrent edit to '+p)
                os.replace(tmp,target)
            finally:
                if os.path.exists(tmp): os.unlink(tmp)
            expected[p]=sha(data); log['installed'].append(p)
            logpath.write_text(json.dumps(log,indent=2),encoding='utf8')
        audit(expected)
        for p in targets:
            if sha((ROOT/p).read_bytes())!=manifest['files'][p]: fail('Installed mismatch: '+p)
        log.update(status='INSTALLED',verified_targets=len(targets),unchanged_targets=len(targets)-len(changes),formatos_preserved=True,protected_files_checked=len(expected),native_agent_selection='NOT VERIFIED: this runtime exposes no agent_type selector')
        logpath.write_text(json.dumps(log,indent=2,ensure_ascii=False),encoding='utf8')
        print(json.dumps(log,indent=2,ensure_ascii=False))
main()
