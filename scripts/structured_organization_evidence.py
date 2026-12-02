"""Prepare immutable pilot copies or close the local structured-organization dossier.

python scripts/structured_organization_evidence.py prepare
python scripts/structured_organization_evidence.py finalize

Generated outputs stay in ignored artifacts/{evidence,generated}. No commits,
index writes, historical changes or installation outside the repository.
Run the unit/browser checks documented in the closure before finalize.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASK = "TS-OT-STRUCTURED-OPERATIONS-001"
EVIDENCE = ROOT / "artifacts/evidence" / TASK
GENERATED = ROOT / "artifacts/generated" / TASK
CLOSURE = ROOT / "docs/closures" / TASK
MODULE = ROOT / "studio/herramientas/trazos-deterministas"
PRODUCT = [
    "studio/static/editor-document.js", "studio/static/structured-organization.js",
    "studio/static/studio-editor.js", "studio/static/stroke-workspace.js", "studio/static/index.html",
    "tests/structured_organization.test.cjs", "tests/helpers/organization_reference.cjs",
    "tests/browser/structured_organization.cjs", "examples/organization/plan-selection.js",
    "docs/organization-api.md", "scripts/structured_organization_evidence.py",
]
DEPENDENCY = [f"studio/herramientas/trazos-deterministas/{p}" for p in [
    "CONTRACT.md", "INSTALLATION.md", "README.md", "editor-document.lock.json", "package.json",
    "scripts/build_package.py", "src/canonical.js", "tests/prune-compatibility.test.cjs",
]]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def preserve_copy(target, data):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.read_bytes() != data:
        raise SystemExit(f"Existing preserved copy differs: {target.relative_to(ROOT)}")
    if not target.exists():
        target.write_bytes(data)


def prepare():
    archive = ROOT / "output/releases/TS-OT-PROFESSIONAL-PILOT-001/packages/OT-PROFESSIONAL-PILOT-001-evidencias-publicacion.zip"
    members = {"comparacion/A-D0.trazo": "A.trazo", "especialista/Cabra-paracaidista-organizada-final.trazo": "C.trazo", "especialista/inversiones.json": "inversiones.json"}
    with zipfile.ZipFile(archive) as bundle:
        for source, target in members.items():
            preserve_copy(EVIDENCE / target, bundle.read(source))
    baseline = EVIDENCE / "protected-before.json"
    if not baseline.exists():
        files = [p for p in git("ls-files", "-z").decode().split("\0") if p]
        protected = [p for p in files if p.startswith(("output/", ".agents/", ".codex/", "agents/", "docs/assets/")) or "flat-color" in p]
        write_json(baseline, {p: sha((ROOT / p).read_bytes()) for p in protected if (ROOT / p).is_file()})
    write_json(EVIDENCE / "pilot-provenance.json", {"archive": archive.relative_to(ROOT).as_posix(), "sha256": sha(archive.read_bytes()), "members": members})
    print("Pilot copies prepared; historical files unchanged.", flush=True)


def archive_files(target, files):
    # This candidate/dossier output is reproducible and never replaces an old release.
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as bundle:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, (2026, 12, 2, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            bundle.writestr(info, data)
    with zipfile.ZipFile(target) as bundle:
        if bundle.testzip() is not None:
            raise SystemExit("ZIP CRC failed")
    target.with_suffix(target.suffix + ".sha256").write_text(f"{sha(target.read_bytes())}  {target.name}\n", encoding="utf-8")
    return {"path": target.relative_to(ROOT).as_posix(), "bytes": target.stat().st_size, "sha256": sha(target.read_bytes())}


def finalize():
    baseline = json.loads((EVIDENCE / "protected-before.json").read_text(encoding="utf-8"))
    changed = [p for p, digest in baseline.items() if not (ROOT / p).is_file() or sha((ROOT / p).read_bytes()) != digest]
    write_json(EVIDENCE / "preservation.json", {"checked": len(baseline), "changed": changed, "status": "FAIL" if changed else "PASS"})
    if changed:
        raise SystemExit("Protected files changed; review preservation.json")
    print(f"Preservation PASS: {len(baseline)} protected tracked files.", flush=True)
    browser = json.loads((EVIDENCE / "browser-results.json").read_text(encoding="utf-8"))
    if browser["status"] != "PASS":
        raise SystemExit("Real Studio integration has not passed")
    # PowerShell redirection may produce UTF-16, so preserve bytes and read either encoding.
    unit_bytes = (EVIDENCE / "unit-tests.txt").read_bytes()
    unit = unit_bytes.decode("utf-16" if unit_bytes.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8")
    if "# fail 0" not in unit:
        raise SystemExit("Unit test output does not show zero failures")
    git("diff", "--check")
    if git("diff", "--cached", "--name-only").strip():
        raise SystemExit("Index is not empty; classify before closure")
    status = git("status", "--porcelain=v1", "-uall").decode("utf-8")
    (EVIDENCE / "worktree-state.txt").write_text(status, encoding="utf-8")
    (EVIDENCE / "tracked-changes.patch").write_bytes(git("diff", "--binary"))
    for relative in PRODUCT + DEPENDENCY:
        target = EVIDENCE / "source" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    source_inventory = [{"path": p, "bytes": (ROOT / p).stat().st_size, "sha256": sha((ROOT / p).read_bytes())} for p in PRODUCT + DEPENDENCY]
    toolkit_archive = GENERATED / "packages/trazos-deterministas-0.1.0-rc.4.zip"
    payload = {p: (ROOT / p).read_bytes().replace(b"\r\n", b"\n") for p in PRODUCT}
    payload["LICENSE"] = (ROOT / "LICENSE").read_bytes().replace(b"\r\n", b"\n")
    package_manifest = {"name": "studio-organization", "version": "0.1.0-rc.1", "contract": 1, "kind": "source integration candidate, not an installed standalone editor", "requires": "TrazoStudio at reviewed base plus trazos-deterministas 0.1.0-rc.4 with its pinned EditorDocument", "installation": "Review source changes against docs/organization-api.md; merge the matching Studio facade, script order and dependency lock together. No automatic installation or skill adaptation.", "files": [{"path": p, "bytes": len(d), "sha256": sha(d)} for p, d in sorted(payload.items())]}
    payload["MANIFEST.json"] = (json.dumps(package_manifest, ensure_ascii=False, indent=2) + "\n").encode()
    payload["SHA256SUMS.txt"] = "".join(f"{sha(d)}  {p}\n" for p, d in sorted(payload.items())).encode()
    candidate = archive_files(GENERATED / "packages/studio-organization-0.1.0-rc.1.zip", payload)
    dependency = {"path": toolkit_archive.relative_to(ROOT).as_posix(), "bytes": toolkit_archive.stat().st_size, "sha256": sha(toolkit_archive.read_bytes())}
    write_json(CLOSURE / "versions.json", {"organization": {"version": "0.1.0-rc.1", "contract": 1}, "editorDocument": {"documentFormat": 2, "addedFunction": "permute", "lock": json.loads((MODULE / "editor-document.lock.json").read_text())}, "trazosDeterministas": {"version": "0.1.0-rc.4", "contract": 1}, "status": "candidate, pending architect and Owner review", "historicalPackagesPreserved": True, "skillsModified": False, "packages": [candidate, dependency]})
    verify = {"unitTests": [line for line in unit.splitlines() if line.startswith(("# tests ", "# pass ", "# fail ", "# skipped "))], "studio": browser, "preservation": {"count": len(baseline), "status": "PASS"}, "diffCheck": "PASS", "index": "empty", "flatColorPrecondition": "No correction closure found; project FAIL remains separately recorded", "publication": "none; no commit or push"}
    write_json(CLOSURE / "verification.json", verify)
    closure_inventory = [{"path": p.relative_to(ROOT).as_posix(), "bytes": p.stat().st_size, "sha256": sha(p.read_bytes())} for p in sorted(CLOSURE.glob("*")) if p.is_file() and p.name != "modifications.json"]
    write_json(CLOSURE / "modifications.json", {"task": TASK, "files": source_inventory + closure_inventory, "self": "modifications.json is listed by the dossier manifest to avoid a self-hash", "preexistingUntracked": "output files listed separately in worktree-state.txt; not part of this mandate", "commits": [], "push": False})
    (EVIDENCE / "worktree-state.txt").write_bytes(git("status", "--porcelain=v1", "-uall"))
    for p in CLOSURE.glob("*"):
        if p.is_file():
            target = EVIDENCE / "closure" / p.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, target)
    for p in (candidate, dependency):
        target = EVIDENCE / "packages" / Path(p["path"]).name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / p["path"], target)
    files = {p.relative_to(EVIDENCE).as_posix(): p.read_bytes() for p in EVIDENCE.rglob("*") if p.is_file() and p.name not in {"MANIFEST.json", "SHA256SUMS.txt"}}
    manifest = {"task": TASK, "policy": "docs/governance/artifact-management.md", "publication": "local ignored dossier, not authorized for publication", "files": [{"path": p, "bytes": len(d), "sha256": sha(d), "provenance": "copied historical reference" if p in {"A.trazo", "C.trazo", "inversiones.json"} else "current mandate verification or source snapshot", "utility": "review and reproduce structured operations", "sensitivity": "local technical evidence; diagnostic logs may contain machine paths", "versioning": "not selected for Git; canonical code/tests/docs remain visible", "reproducibility": "from sources and documented checks; timings and UUIDs vary", "conservation": "retain in local dossier; preserve historical originals"} for p, d in sorted(files.items())]}
    files["MANIFEST.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()
    files["SHA256SUMS.txt"] = "".join(f"{sha(d)}  {p}\n" for p, d in sorted(files.items())).encode()
    (EVIDENCE / "MANIFEST.json").write_bytes(files["MANIFEST.json"])
    (EVIDENCE / "SHA256SUMS.txt").write_bytes(files["SHA256SUMS.txt"])
    archive = archive_files(EVIDENCE.parent / f"{TASK}-evidencias.zip", files)
    write_json(GENERATED / "delivery.json", {"archive": archive, "candidatePackages": [candidate, dependency]})
    print(json.dumps({"archive": archive, "files": len(files)}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "finalize"])
    action = parser.parse_args().action
    prepare() if action == "prepare" else finalize()
