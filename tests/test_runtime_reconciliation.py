"""Focused candidate packaging checks; no images or geometric experiments."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import candidate_integration


class RuntimeReconciliationTests(unittest.TestCase):
    def test_organizer_root_readme_core_link_resolves(self):
        import reconcile_runtime_candidates as package
        with zipfile.ZipFile(package.RELEASE / 'packages/organizador-trazos-1.1.0-rc.2.zip') as archive:
            self.assertIn(b'](agents/organizador-trazos/CORE.md)', archive.read('README.md'))
            self.assertIn('agents/organizador-trazos/CORE.md', archive.namelist())

    def test_installed_three_candidates_preflight(self):
        self.assertIn('0.1.0-rc.2', (ROOT / '.agents/skills/optimizacion-geometrica/SKILL.md').read_text(encoding='utf-8'))
        self.assertIn('1.1.0-rc.2', (ROOT / 'agents/organizador-trazos/CORE.md').read_text(encoding='utf-8'))
        self.assertEqual(candidate_integration.verify_dependencies()['ok'], True)
        self.assertEqual(json.loads((ROOT / 'agents/dibujante-bocetos/dependencies.lock.json').read_text())['candidate'], 'dibujante-bocetos 1.1.0-rc.2')

    def test_archive_compositor_is_exact_and_normalized_equivalent_before_pinning(self):
        import reconcile_runtime_candidates as package
        report = package.compositor_equivalence(ROOT)
        self.assertEqual(report['exactArchiveFiles'], 26)
        self.assertEqual(report['semanticDifferences'], [])
        self.assertEqual(report['lineEndingOnlyLockDifferences'], 24)

    def test_equivalence_rejects_an_arbitrary_content_change(self):
        import reconcile_runtime_candidates as package
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'compositor'; target.mkdir()
            (target / 'SKILL.md').write_bytes(b'changed content\n')
            with self.assertRaises((AssertionError, ValueError)):
                package.compositor_equivalence(ROOT, target)

    def test_existing_strict_preflight_rejects_semantic_or_eol_change(self):
        import reconcile_runtime_candidates as package
        for mutate in [lambda b: b.replace(b'\r\n', b'\n'), lambda b: b + b'altered\n']:
            with tempfile.TemporaryDirectory() as tmp:
                target = Path(tmp); package.extract_drawing(target)
                path = target / '.agents/skills/composicion-prompt-imagen/SKILL.md'
                path.write_bytes(mutate(path.read_bytes()))
                proc = subprocess.run([sys.executable, '-B', str(target / 'scripts/candidate_integration.py'), 'dependencies'], capture_output=True)
                self.assertEqual(proc.returncode, 1)
                self.assertIn('.agents/skills/composicion-prompt-imagen/SKILL.md', json.loads(proc.stdout)['mismatches'])

    def test_new_archive_install_and_version_only_instructions(self):
        import reconcile_runtime_candidates as package
        report = package.verify()
        self.assertEqual(report['status'], 'PASS')
        self.assertTrue(report['drawingExtracted']['ok'])
        self.assertTrue(report['instructionsVersionOnly'])
        self.assertEqual(report['organizerExtracted']['installation'], 'PASS')

    def test_historical_package_bytes_and_no_overwrite(self):
        import reconcile_runtime_candidates as package
        report = package.preservation()
        self.assertEqual(report['unexpectedChanges'], [])
        path = package.RELEASE / 'packages/optimizacion-geometrica-0.1.0-rc.2.zip'
        before = hashlib.sha256(path.read_bytes()).hexdigest()
        with self.assertRaises((AssertionError, SystemExit)):
            package.build()
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), before)

    def test_verification_does_not_depend_on_ignored_local_session_evidence(self):
        import reconcile_runtime_candidates as package
        previous = package.EVIDENCE
        try:
            with tempfile.TemporaryDirectory() as tmp:
                package.EVIDENCE = Path(tmp) / 'new-dossier'
                report = package.verify()
                self.assertEqual(report['status'], 'PASS')
                expected = json.loads((package.RELEASE / 'baseline/historical-archives.json').read_bytes())
                self.assertEqual(report['preservation']['inventoried'], len(expected))
        finally:
            package.EVIDENCE = previous
