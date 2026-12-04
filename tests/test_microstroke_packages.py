"""Packaging invariants and fail-closed installation checks; no drawing operations."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import package_microstroke_candidate as package
from check_organizer_packages import inspect


class MicrostrokePackagingTests(unittest.TestCase):
    def test_metadata_covers_payload_without_recursive_hashes(self):
        sealed = package.seal_payload({'SKILL.md': b'candidate\n', 'references/example.json': b'{}\n'}, 'example', '0.1.0-rc.1')
        manifest = json.loads(sealed['MANIFEST.json'])
        self.assertEqual(manifest['status'], 'candidate; not promoted')
        self.assertEqual({e['path'] for e in manifest['files']}, set(sealed) - {'MANIFEST.json', 'SHA256SUMS.txt'})
        self.assertNotIn('INVENTORY.txt', sealed['INVENTORY.txt'].decode())
        self.assertNotIn('SHA256SUMS.txt', sealed['SHA256SUMS.txt'].decode())

    def test_archive_has_complete_checksums_and_cannot_overwrite(self):
        tmp_root = ROOT / 'artifacts/tmp'; tmp_root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=tmp_root) as tmp:
            target = Path(tmp) / 'candidate.zip'
            sealed = package.seal_payload({'SKILL.md': b'candidate\n'}, 'example', '0.1.0-rc.1')
            package.archive(target, {f'example/{name}': data for name, data in sealed.items()})
            extracted, report = inspect(target)
            self.assertEqual(extracted, sealed)
            self.assertEqual(report['crc'], 'PASS')
            before = target.read_bytes()
            with self.assertRaises(SystemExit):
                package.archive(target, {'changed': b'not authorized'})
            self.assertEqual(target.read_bytes(), before)

    def test_source_pins_include_new_geometry_and_persistence_without_new_versions(self):
        snapshot = package.runtime_snapshot(ROOT)
        shared = {e['path'] for e in snapshot['sharedModuleSource']}
        self.assertTrue({'src/diagnostics.js', 'src/deletion.js', 'src/merge.js', 'editor-document.lock.json'} <= shared)
        studio = {e['path'] for e in snapshot['organizationSource']}
        self.assertTrue({'studio/static/app.js', 'studio/static/structured-organization.js', 'studio/static/studio-editor.js'} <= studio)
        self.assertEqual(snapshot['dependency']['version'], '0.1.0-rc.4')
        self.assertEqual(snapshot['organization']['version'], '0.1.0-rc.2')

    def fixture(self, target):
        core = b'# Minimal verifier fixture\n'
        files = {'agents/organizador-trazos/CORE.md': core,
                 '.codex/agents/organizador-trazos.toml': b"developer_instructions = '''\n" + core + b"'''\n",
                 '.codex/config.toml': b'[agents.organizador-trazos]\nconfig_file="agents/organizador-trazos.toml"\n'}
        for name, data in files.items():
            p = target / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)
        manifest = package.installation_manifest(files, package.runtime_snapshot(ROOT))
        location = target / 'installed-payload.json'
        location.write_text(json.dumps(manifest), encoding='utf-8')
        return location

    def verify(self, target, manifest, module=None):
        return subprocess.run([sys.executable, str(ROOT / 'agents/organizador-trazos/verify_install.py'),
                               '--target', str(target), '--module', str(module or ROOT / 'studio/herramientas/trazos-deterministas'),
                               '--organization-root', str(ROOT), '--manifest', str(manifest)],
                              capture_output=True, text=True, encoding='utf-8', timeout=30)

    def test_existing_verifier_accepts_valid_payload_and_unrelated_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp); manifest = self.fixture(target)
            config = target / '.codex/config.toml'
            config.write_text(config.read_text() + '\n[agents.unrelated]\nconfig_file="keep.toml"\n', encoding='utf-8')
            result = self.verify(target, manifest)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(json.loads(result.stdout)['installation'], 'PASS')

    def test_existing_verifier_rejects_missing_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp); manifest = self.fixture(target)
            (target / 'agents/organizador-trazos/CORE.md').unlink()
            result = self.verify(target, manifest)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertTrue(any(p.get('problem') == 'missing' for p in json.loads(result.stdout)['problems']))

    def test_existing_verifier_rejects_tampered_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp); manifest = self.fixture(target)
            (target / 'agents/organizador-trazos/CORE.md').write_text('tampered', encoding='utf-8')
            result = self.verify(target, manifest)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertTrue(any(p.get('problem') == 'hash mismatch' for p in json.loads(result.stdout)['problems']))

    def test_existing_verifier_rejects_changed_runtime_source_before_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp); manifest = self.fixture(target)
            source = target / 'changed-module'; source.mkdir()
            pinned = json.loads(manifest.read_text(encoding='utf-8'))['sharedModuleSource'][0]['path']
            changed = source / pinned; changed.parent.mkdir(parents=True, exist_ok=True)
            changed.write_bytes(b'changed source must never execute\n')
            result = self.verify(target, manifest, source)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertTrue(any('Shared module differs: ' + pinned in p.get('detail', '') for p in json.loads(result.stdout)['problems']))


if __name__ == '__main__':
    unittest.main()
