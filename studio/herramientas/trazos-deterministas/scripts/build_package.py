"""Build the distributable package of trazos-deterministas.

    python scripts/build_package.py <output-folder> [--force]

The package is the module folder plus a verbatim copy of TrazoStudio's
EditorDocument (vendor/editor-document.js) and the repository licence, with
an inventory, a manifest and SHA-256 sums. Only the standard library is used.
The ZIP is reproducible: sorted entries and a fixed timestamp.
"""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1]
REPOSITORY = MODULE.parents[2]
ROOT_NAME = "trazos-deterministas"
RELEASE = "TS-OT-STRUCTURED-OPERATIONS-001"
EXCLUDED_DIRS = {"vendor", "dist", "node_modules", "__pycache__"}
EXCLUDED_FILES = {".gitattributes", "MANIFEST.json", "INVENTORY.txt", "SHA256SUMS.txt"}
TIMESTAMP = (2026, 12, 2, 0, 0, 0)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def payload():
    files = {}
    for path in sorted(MODULE.rglob("*")):
        relative = path.relative_to(MODULE)
        if not path.is_file() or relative.name in EXCLUDED_FILES or EXCLUDED_DIRS.intersection(relative.parts):
            continue
        data = path.read_bytes()
        if b"\r\n" in data:
            raise SystemExit(f"{relative.as_posix()} has CRLF line endings; normalise the module before packaging")
        files[relative.as_posix()] = data
    lock = json.loads(files["editor-document.lock.json"])
    # The pinned file is the one Git stores: line endings normalised to LF.
    editor = (REPOSITORY / lock["path"]).read_bytes().replace(b"\r\n", b"\n")
    if sha256(editor) != lock["sha256Lf"]:
        raise SystemExit("studio/static/editor-document.js does not match editor-document.lock.json; review and pin it again before packaging")
    files["vendor/editor-document.js"] = editor
    files["LICENSE"] = (REPOSITORY / "LICENSE").read_bytes().replace(b"\r\n", b"\n")
    return dict(sorted(files.items())), lock


def build(target, force):
    files, lock = payload()
    version = json.loads(files["package.json"])["version"]
    inventory = "".join(f"{len(data):>9}  {name}\n" for name, data in files.items()).encode("utf-8")
    listed = {**files, "INVENTORY.txt": inventory}
    manifest = {
        "name": ROOT_NAME, "version": version, "release": RELEASE, "contract": 1,
        "runtime": {"node": json.loads(files["package.json"])["engines"]["node"], "dependencies": {}},
        "editor_document": {"path": "vendor/editor-document.js", "source": lock["path"], "sha256": lock["sha256Lf"]},
        "hash_scope": "All payload files and INVENTORY.txt; MANIFEST.json is covered by SHA256SUMS.txt; SHA256SUMS.txt is not covered by itself",
        "files": [{"path": name, "sha256": sha256(data), "bytes": len(data)} for name, data in sorted(listed.items())],
    }
    listed["MANIFEST.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    listed["SHA256SUMS.txt"] = "".join(f"{sha256(data)}  {name}\n" for name, data in sorted(listed.items())).encode("utf-8")

    target.mkdir(parents=True, exist_ok=True)
    archive = target / f"{ROOT_NAME}-{version}.zip"
    if archive.exists() and not force:
        raise SystemExit(f"{archive} already exists; use --force to replace it")
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as bundle:
        for name, data in sorted(listed.items()):
            info = zipfile.ZipInfo(f"{ROOT_NAME}/{name}", TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            bundle.writestr(info, data)
    digest = sha256(archive.read_bytes())
    (target / f"{archive.name}.sha256").write_text(f"{digest}  {archive.name}\n", encoding="utf-8")
    print(f"{archive.name}: {archive.stat().st_size} bytes, {len(listed)} files, sha256 {digest}")
    return archive


if __name__ == "__main__":
    arguments = [a for a in sys.argv[1:] if a != "--force"]
    if len(arguments) != 1:
        raise SystemExit(__doc__)
    build(Path(arguments[0]).resolve(), "--force" in sys.argv)
