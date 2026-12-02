"""Local evidence for identity hardening and the separate flatColor correction.
Run prepare before editing, finalize after the documented tests. Old dossiers and
distributions are read only. No commit, push or external installation.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASK = "TS-OT-STRUCTURED-OPERATIONS-HARDENING-001"
FLAT = "TS-PROJECT-FLATCOLOR-PERSISTENCE-001"
EVIDENCE = ROOT / "artifacts/evidence" / TASK
GENERATED = ROOT / "artifacts/generated" / TASK
SOURCES = ["studio/static/structured-organization.js", "studio/static/studio-editor.js", "studio/static/index.html", "docs/organization-api.md", "tests/structured_organization.test.cjs", "tests/browser/structured_organization.cjs", "tests/helpers/organization_reference.cjs", "tests/flat_color_project.test.cjs", "scripts/structured_operations_hardening_evidence.py"]
NEW_TESTS = ["tests/structured_organization_identity.test.cjs", "tests/browser/flat_color_persistence.cjs", "tests/helpers/organization_identity_reproduction.cjs"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def prepare():
    baseline = EVIDENCE / "baseline.json"
    if baseline.exists():
        raise SystemExit("Baseline already exists; preserve it and do not prepare twice")
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / "worktree-before.txt").write_bytes(git("status", "--porcelain=v1", "-uall"))
    protected = set()
    for folder in ["output", ".agents", ".codex", "agents", "docs/assets", "docs/closures/TS-OT-STRUCTURED-OPERATIONS-001", "artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001", "artifacts/generated/TS-OT-STRUCTURED-OPERATIONS-001/packages"]:
        protected.update(p for p in (ROOT / folder).rglob("*") if p.is_file())
    protected.add(ROOT / "artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001-evidencias.zip")
    protected.add(ROOT / "artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001-evidencias.zip.sha256")
    protected.update(ROOT / p for p in ["studio/static/editor-document.js", "studio/static/flat-color-state.js", "studio/static/flat-color-workspace.js", "studio/static/app.js"])
    protected.update(p for p in (ROOT / "studio/herramientas/trazos-deterministas").rglob("*") if p.is_file())
    write(baseline, {p.relative_to(ROOT).as_posix(): sha(p.read_bytes()) for p in sorted(protected) if p.is_file()})
    for name in SOURCES:
        p = ROOT / name
        if p.is_file():
            target = EVIDENCE / "before-source" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, target)
    previous = ROOT / "artifacts/evidence/TS-OT-STRUCTURED-OPERATIONS-001"
    for name in ["A.trazo", "C.trazo", "inversiones.json"]:
        shutil.copyfile(previous / name, EVIDENCE / name)
    write(EVIDENCE / "preconditions.json", {"flatColor": "No closure or implementation for TS-PROJECT-FLATCOLOR-PERSISTENCE-001 found; known project FAIL remains", "graph": "list_projects timed out; direct-source fallback", "base": git("rev-parse", "HEAD").decode().strip(), "previousImplementation": "Uncommitted candidate retained as starting state", "historicalFailures": "Preserved unchanged; new results belong to new mandates"})
    print(f"Baseline prepared: {len(protected)} protected files", flush=True)


def bundle(path, files):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, (2026, 12, 2, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
    result = {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path.read_bytes()), "bytes": path.stat().st_size}
    path.with_suffix(path.suffix + ".sha256").write_text(f"{result['sha256']}  {path.name}\n", encoding="utf-8")
    return result


def manifests(files, task):
    result = dict(files)
    result["MANIFEST.json"] = (json.dumps({"task": task, "policy": "docs/governance/artifact-management.md", "publication": "Local candidate pending evaluation", "files": [{"path": name, "bytes": len(data), "sha256": sha(data), "provenance": "current mandate or preserved reference copy", "utility": "reproduction and review", "sensitivity": "local technical logs may contain machine paths", "versioning": "canonical source/tests/docs visible; generated artifacts ignored", "reproducibility": "documented tests; UUIDs/timings may vary", "conservation": "retain without rewriting earlier evidence"} for name, data in sorted(files.items())]}, ensure_ascii=False, indent=2) + "\n").encode()
    result["SHA256SUMS.txt"] = "".join(f"{sha(data)}  {name}\n" for name, data in sorted(result.items())).encode()
    return result


def finalize():
    baseline = json.loads((EVIDENCE / "baseline.json").read_text(encoding="utf-8"))
    changed = [name for name, digest in baseline.items() if not (ROOT / name).is_file() or sha((ROOT / name).read_bytes()) != digest]
    write(EVIDENCE / "preservation.json", {"files": len(baseline), "changed": changed, "status": "FAIL" if changed else "PASS"})
    if changed:
        raise SystemExit("Protected files changed: review preservation.json")
    print(f"Preservation PASS: {len(baseline)} files", flush=True)
    git("diff", "--check")
    assert not git("diff", "--cached", "--name-only").strip(), "Index must remain empty"
    browser = json.loads((EVIDENCE / "browser-results.json").read_text())
    flat = json.loads((EVIDENCE / "flatcolor-browser-results.json").read_text())
    assert browser["status"] == flat["status"] == "PASS"
    assert next(r for r in browser["results"] if r["case"] == "goat-full")["projectReopen"] == "PASS"
    assert next(r for r in browser["results"] if r["case"] == "goat-full")["projectAtoFinal"] == "PASS"
    raw = (EVIDENCE / "unit-tests-after.txt").read_bytes()
    unit = raw.decode("utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8")
    assert "# fail 0" in unit
    source_paths = SOURCES + NEW_TESTS
    for name in source_paths:
        target = EVIDENCE / "source" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    # Keep rc.4 and its lock untouched: only the Studio integration changed.
    dependency = ROOT / "artifacts/generated/TS-OT-STRUCTURED-OPERATIONS-001/packages/trazos-deterministas-0.1.0-rc.4.zip"
    payload = {name: (ROOT / name).read_bytes().replace(b"\r\n", b"\n") for name in source_paths}
    payload["LICENSE"] = (ROOT / "LICENSE").read_bytes().replace(b"\r\n", b"\n")
    payload["CANDIDATE.json"] = (json.dumps({"name": "studio-organization", "version": "0.1.0-rc.2", "contract": 1, "flatColorFix": "20261202-persistence-rc1", "kind": "source integration candidate", "dependency": "trazos-deterministas 0.1.0-rc.4 unchanged", "installation": "Review and merge the source overlay against the existing candidate; load matching Studio scripts together. No automatic installation or skill changes."}, indent=2) + "\n").encode()
    candidate = bundle(GENERATED / "packages/studio-organization-0.1.0-rc.2.zip", manifests(payload, TASK))
    versions = {"organization": {"version": "0.1.0-rc.2", "contract": 1}, "flatColorPersistence": "20261202-persistence-rc1", "dependency": {"version": "0.1.0-rc.4", "sha256": sha(dependency.read_bytes()), "lock": json.loads((ROOT / "studio/herramientas/trazos-deterministas/editor-document.lock.json").read_text()), "changed": False}, "candidate": candidate, "stablePromotion": False}
    closure = ROOT / "docs/closures" / TASK
    write(closure / "versions.json", versions)
    write(closure / "verification.json", {"unitTests": [line for line in unit.splitlines() if line.startswith(("# tests ", "# pass ", "# fail ", "# skipped "))], "studio": browser, "flatColor": flat, "preservation": {"files": len(baseline), "status": "PASS"}, "diffCheck": "PASS", "index": "empty", "commits": [], "push": False})
    inventory = {name: {"bytes": (ROOT / name).stat().st_size, "sha256": sha((ROOT / name).read_bytes())} for name in source_paths}
    write(closure / "modifications.json", {"sourceFiles": inventory, "closures": [TASK, FLAT], "previousWorktree": "worktree-before.txt retained; no reverts", "generated": [str(EVIDENCE.relative_to(ROOT)), str(GENERATED.relative_to(ROOT))]})
    for task in [TASK, FLAT]:
        for p in (ROOT / "docs/closures" / task).glob("*"):
            if p.is_file():
                target = EVIDENCE / "closures" / task / p.name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p, target)
    (EVIDENCE / "worktree-after.txt").write_bytes(git("status", "--porcelain=v1", "-uall"))
    (EVIDENCE / "changes.patch").write_bytes(git("diff", "--binary"))
    shutil.copyfile(ROOT / candidate["path"], EVIDENCE / "studio-organization-0.1.0-rc.2.zip")
    files = {p.relative_to(EVIDENCE).as_posix(): p.read_bytes() for p in EVIDENCE.rglob("*") if p.is_file() and p.relative_to(EVIDENCE).as_posix() not in {"MANIFEST.json", "SHA256SUMS.txt"}}
    files = manifests(files, TASK)
    for name in ["MANIFEST.json", "SHA256SUMS.txt"]:
        (EVIDENCE / name).write_bytes(files[name])
    archive = bundle(EVIDENCE.parent / f"{TASK}-evidencias.zip", files)
    write(GENERATED / "delivery.json", {"archive": archive, "candidate": candidate, "preservedDependency": versions["dependency"]})
    print(json.dumps({"archive": archive, "candidate": candidate}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "finalize"])
    args = parser.parse_args()
    prepare() if args.action == "prepare" else finalize()
