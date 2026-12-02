"""Prepare, package and close TS-OT-PROFESSIONAL-ADAPTATION-001.

prepare snapshots the starting installation once and stages copies. build creates
four candidate archives from staging without writing the installed skills/agent.
install installs only the reviewed staged targets inside this repository.
finalize verifies preservation and writes a local evidence ZIP. No Git mutations.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import tomllib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASK = "TS-OT-PROFESSIONAL-ADAPTATION-001"
GEN = ROOT / "artifacts/generated" / TASK
EVIDENCE = ROOT / "artifacts/evidence" / TASK
STAGE = GEN / "staging"
VERSIONS = {"inspeccion-trazos": "0.1.0-rc.2", "organizador-estudio": "2.0.0-rc.2", "validacion-secuencia": "0.1.0-rc.2"}
TARGETS = [f".agents/skills/{name}" for name in VERSIONS] + ["agents/organizador-trazos", ".codex/agents/organizador-trazos.toml"]
PIN = "fb490ce214052d3dc700c4dd114da8ece72e808f96c229904565697beccff59d"
META = {"MANIFEST.json", "INVENTORY.txt", "SHA256SUMS.txt"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def files_at(folder):
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file() and "__pycache__" not in p.parts}


def prepare():
    baseline = EVIDENCE / "protected-before.json"
    if baseline.exists():
        raise SystemExit("Baseline already exists; do not prepare twice")
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / "worktree-before.txt").write_bytes(git("status", "--porcelain=v1", "-uall"))
    protected = set()
    for folder in ["studio", "svg_generator", "output", "docs/closures", ".agents/skills", ".codex", "agents", "tests"]:
        for p in (ROOT / folder).rglob("*"):
            if p.is_file() and "__pycache__" not in p.parts and not any(p == ROOT / name or (ROOT / name) in p.parents for name in TARGETS):
                protected.add(p)
    for task in ["TS-OT-STRUCTURED-OPERATIONS-001", "TS-OT-STRUCTURED-OPERATIONS-HARDENING-001"]:
        for folder in [ROOT / "artifacts/evidence" / task, ROOT / "artifacts/generated" / task / "packages"]:
            protected.update(p for p in folder.rglob("*") if p.is_file())
        for suffix in ["-evidencias.zip", "-evidencias.zip.sha256"]:
            p = ROOT / "artifacts/evidence" / (task + suffix)
            if p.exists():
                protected.add(p)
    write(baseline, {p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in sorted(protected)})
    modified = {}
    for name in TARGETS:
        source = ROOT / name
        paths = [source] if source.is_file() else [p for p in source.rglob("*") if p.is_file()]
        for p in paths:
            relative = p.relative_to(ROOT)
            for base in [STAGE, ROOT / "artifacts/backups" / TASK]:
                target = base / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p, target)
            modified[relative.as_posix()] = sha(p.read_bytes())
    write(EVIDENCE / "installation-before.json", modified)
    print(f"Prepared {len(modified)} installed files; {len(protected)} protected files", flush=True)


def metadata(folder, name, version):
    payload = {p: d for p, d in files_at(folder).items() if p not in META}
    inventory = "".join(f"{len(data):>9}  {p}\n" for p, data in payload.items()).encode()
    (folder / "INVENTORY.txt").write_bytes(inventory)
    payload["INVENTORY.txt"] = inventory
    manifest = {"name": name, "version": version, "release": TASK, "status": "candidate; initialization only, no artistic campaign", "files": [{"path": p, "bytes": len(d), "sha256": sha(d)} for p, d in sorted(payload.items())]}
    write(folder / "MANIFEST.json", manifest)
    payload["MANIFEST.json"] = (folder / "MANIFEST.json").read_bytes()
    (folder / "SHA256SUMS.txt").write_text("".join(f"{sha(d)}  {p}\n" for p, d in sorted(payload.items())), encoding="utf-8", newline="\n")


def archive(path, files):
    if path.exists():
        raise SystemExit(f"Candidate already exists; use a new reviewed build location: {path.name}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, (2026, 12, 2, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
    digest = sha(path.read_bytes())
    path.with_suffix(path.suffix + ".sha256").write_text(f"{digest}  {path.name}\n", encoding="utf-8")
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": digest, "bytes": path.stat().st_size}


def build():
    for name in ['skill-contract-checks.json','contract-runtime-checks.json']:
        report=json.loads((EVIDENCE/name).read_text(encoding='utf-8'))
        assert report.get('status')=='PASS' or all(c['status']=='PASS' for c in report['checks'])
    for name,version in {**VERSIONS,'organizador-trazos':'1.0.0-rc.2'}.items():
        assert not (GEN/'packages'/f'{name}-{version}.zip').exists(), 'Do not overwrite a candidate archive'
    packages = []
    for name, version in VERSIONS.items():
        folder = STAGE / ".agents/skills" / name
        metadata(folder, name, version)
        packages.append(archive(GEN / "packages" / f"{name}-{version}.zip", {f"{name}/{p}": d for p, d in files_at(folder).items()}))
    agent = STAGE / "agents/organizador-trazos"
    dependencies = json.loads((agent / "dependencies.json").read_text())
    for entry, package in zip(dependencies["skills"], packages):
        entry.update({"individualArchiveSha256": package["sha256"], "payloadFiles": len(files_at(STAGE / ".agents/skills" / entry["name"])), "installedPayloadMatches": "checked by verify_install.py"})
    write(agent / "dependencies.json", dependencies)
    payload = {}
    for name in TARGETS:
        p = STAGE / name
        payload.update({name: p.read_bytes()} if p.is_file() else {f"{name}/{key}": data for key, data in files_at(p).items()})
    # A config fragment is additive; never ship a replacement user config.
    fragment = '[agents.organizador-trazos]\ndescription = "Especialista en organizar y verificar secuencias existentes con operaciones estructuradas."\nconfig_file = "agents/organizador-trazos.toml"\n'
    payload["adapters/codex/config.fragment.toml"] = fragment.encode()
    for name in ["INSTALLATION.md", "README.md", "verify_install.py", "dependencies.json"]:
        payload[name] = (agent / name).read_bytes()
    payload['README.md']=payload['README.md'].decode('utf-8').replace('](CORE.md)','](agents/organizador-trazos/CORE.md)').replace('](CHANGE-SCOPE.md)','](agents/organizador-trazos/CHANGE-SCOPE.md)').encode('utf-8')
    module = ROOT / "studio/herramientas/trazos-deterministas"
    module_source = [{"path": p, "sha256Lf": sha(d.replace(b"\r\n", b"\n"))} for p, d in files_at(module).items() if not p.startswith(("dist/", "vendor/"))]
    api_source = [{"path": p, "sha256Lf": sha((ROOT / p).read_bytes().replace(b"\r\n", b"\n"))} for p in ["studio/static/structured-organization.js", "studio/static/studio-editor.js", "studio/static/editor-document.js"]]
    installed = {"files": [{"path": p, "bytes": len(d), "sha256": sha(d)} for p, d in sorted(payload.items()) if p.startswith((".agents/", ".codex/", "agents/"))], "sharedModuleSource": module_source, "organizationSource": api_source, "dependency": {"version": "0.1.0-rc.4", "contract": 1, "editorDocumentSha256Lf": PIN}, "organization": {"version": "0.1.0-rc.2", "contract": 1}, "nativeRecognition": "requires fresh native session; not established by hashes"}
    payload["installed-payload.json"] = (json.dumps(installed, ensure_ascii=False, indent=2) + "\n").encode()
    (GEN / "installed-payload.json").write_bytes(payload["installed-payload.json"])
    payload["LICENSE"] = (ROOT / "LICENSE").read_bytes()
    payload["INVENTORY.txt"] = "".join(f"{len(d):>9}  {p}\n" for p, d in sorted(payload.items())).encode()
    payload["MANIFEST.json"] = (json.dumps({"name": "organizador-trazos", "version": "1.0.0-rc.2", "release": TASK, "files": [{"path": p, "bytes": len(d), "sha256": sha(d)} for p, d in sorted(payload.items())]}, ensure_ascii=False, indent=2) + "\n").encode()
    payload["SHA256SUMS.txt"] = "".join(f"{sha(d)}  {p}\n" for p, d in sorted(payload.items())).encode()
    packages.append(archive(GEN / "packages/organizador-trazos-1.0.0-rc.2.zip", payload))
    write(GEN / "packages.json", packages)
    extracted = GEN / "portable-installation"
    for p, data in payload.items():
        target = extracted / p
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    (extracted / ".codex/config.toml").write_text(fragment, encoding="utf-8")
    print(json.dumps(packages), flush=True)


def install():
    expected = json.loads((GEN / "installed-payload.json").read_text())
    before = json.loads((EVIDENCE / "installation-before.json").read_text())
    for name, digest in before.items():
        if sha((ROOT / name).read_bytes()) != digest:
            raise SystemExit(f"Installation changed concurrently: {name}")
    config = tomllib.loads((ROOT / ".codex/config.toml").read_text(encoding="utf-8"))
    assert config["agents"]["organizador-trazos"]["config_file"] == "agents/organizador-trazos.toml"
    for item in expected["files"]:
        target = (ROOT / item["path"]).resolve()
        assert target.is_relative_to(ROOT)
        source = STAGE / item["path"]
        assert source.is_file() and sha(source.read_bytes()) == item["sha256"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
    write(EVIDENCE / "installation-write-receipt.json", {"files": len(expected["files"]), "target": "repository-scoped .agents/skills and .codex/agents; config unchanged", "globalInstallation": False})
    print(f"Installed {len(expected['files'])} reviewed files inside repository", flush=True)


def finalize():
    native=json.loads((EVIDENCE/'native-recognition.json').read_text(encoding='utf-8'))
    assert native['status']=='PASS', 'Native recognition is a required deliverable; do not close as complete without it'
    for name in ['installed-verification.json','portable-verification.json']:
        assert json.loads((EVIDENCE/name).read_text(encoding='utf-8'))['installation']=='PASS'
    assert json.loads((EVIDENCE/'package-verification.json').read_text(encoding='utf-8'))['status']=='PASS'
    baseline = json.loads((EVIDENCE / "protected-before.json").read_text())
    changed = [p for p, digest in baseline.items() if not (ROOT / p).is_file() or sha((ROOT / p).read_bytes()) != digest]
    write(EVIDENCE / "preservation.json", {"checked": len(baseline), "changed": changed, "status": "FAIL" if changed else "PASS"})
    assert not changed, changed
    git("diff", "--check")
    assert not git("diff", "--cached", "--name-only").strip()
    (EVIDENCE / "worktree-after.txt").write_bytes(git("status", "--porcelain=v1", "-uall"))
    closure = ROOT / "docs/closures" / TASK
    for p in closure.rglob("*"):
        if p.is_file():
            target = EVIDENCE / "closure" / p.relative_to(closure)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, target)
    for entry in json.loads((GEN / "packages.json").read_text()):
        target = EVIDENCE / "packages" / Path(entry["path"]).name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / entry["path"], target)
        shutil.copyfile((ROOT/entry['path']).with_suffix('.zip.sha256'),target.with_suffix('.zip.sha256'))
    shutil.copyfile(GEN/'installed-payload.json',EVIDENCE/'installed-payload.json')
    for name in ['package_organizer_adaptation.py','check_organizer_adaptation.py','check_organizer_adaptation.cjs','check_organizer_native_session.py','check_organizer_packages.py']:
        target=EVIDENCE/'tools'/name;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/'scripts'/name,target)
    payload = {p: d for p, d in files_at(EVIDENCE).items() if p not in {"MANIFEST.json", "SHA256SUMS.txt"}}
    payload["MANIFEST.json"] = (json.dumps({"task": TASK, "policy": "docs/governance/artifact-management.md", "publication": "local candidate; no automatic publication", "files": [{"path": p, "sha256": sha(d), "bytes": len(d), "provenance": "current verification or retained prior identity", "utility": "review and reproduce adaptation", "sensitivity": "local technical evidence; private native logs held separately", "versioning": "canonical skills/agent/docs visible; generated artifacts ignored", "reproducibility": "build and checks documented", "conservation": "retain without rewriting earlier distributions"} for p, d in sorted(payload.items())]}, ensure_ascii=False, indent=2) + "\n").encode()
    payload["SHA256SUMS.txt"] = "".join(f"{sha(d)}  {p}\n" for p, d in sorted(payload.items())).encode()
    for name in ["MANIFEST.json", "SHA256SUMS.txt"]:
        (EVIDENCE / name).write_bytes(payload[name])
    result = archive(EVIDENCE.parent / f"{TASK}-evidencias.zip", payload)
    write(GEN / "delivery.json", {"evidence": result, "packages": json.loads((GEN / "packages.json").read_text())})
    print(json.dumps(result), flush=True)


def local_snapshot():
    """Reviewable local checks while required native proof awaits permission."""
    payload=files_at(EVIDENCE)
    for p,d in files_at(ROOT/'docs/closures'/TASK).items():
        payload['closure/'+p]=d
    for item in json.loads((GEN/'packages.json').read_text(encoding='utf-8')):
        p=ROOT/item['path'];payload['packages/'+p.name]=p.read_bytes()
    payload['MANIFEST.json']=(json.dumps({'task':TASK,'status':'local checks only; native proof pending authorization; not final delivery','policy':'docs/governance/artifact-management.md','files':[{'path':p,'sha256':sha(d),'bytes':len(d),'provenance':'current local verification or retained prior identity','utility':'review candidate adaptation before external connection','sensitivity':'local technical evidence; private native events excluded','versioning':'canonical sources remain outside artifacts','reproducibility':'maintained checks in scripts/','conservation':'previous releases unchanged'} for p,d in sorted(payload.items())]},indent=2)+'\n').encode()
    payload['SHA256SUMS.txt']=''.join(f'{sha(d)}  {p}\n' for p,d in sorted(payload.items())).encode()
    result=archive(EVIDENCE.parent/f'{TASK}-verificacion-local.zip',payload)
    write(GEN/'local-snapshot.json',result)
    print(json.dumps(result),flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "build", "install", "finalize", "local_snapshot"])
    action = parser.parse_args().action
    globals()[action]()
