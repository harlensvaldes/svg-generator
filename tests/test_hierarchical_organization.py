"""Focused distribution/integration tests; never open or reorganize a drawing."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import package_hierarchical_organization as package
from check_organizer_packages import inspect
from package_organizer_adaptation import files_at


class HierarchicalOrganizationTests(unittest.TestCase):
    def test_isolated_skill_and_integration_are_exact(self):
        reports = package.verify_archives()
        self.assertEqual(len(reports), 5)
        self.assertEqual(reports[0]['version'], '2.1.0-rc.1')
        self.assertEqual(reports[-1]['version'], '1.2.0-rc.3')

    def test_contract_shape_is_preserved_and_example_validates(self):
        import jsonschema
        skill = ROOT / '.agents/skills/organizador-estudio'
        schema = json.loads((skill / 'references/contrato.schema.json').read_bytes())
        baseline = json.loads((package.BACKUP / '.agents/skills/organizador-estudio/references/contrato.schema.json').read_bytes())
        normalized = copy.deepcopy(schema)
        normalized['properties']['skillVersion']['const'] = '2.0.0'
        self.assertEqual(normalized, baseline)
        self.assertEqual(schema['properties']['schema']['const'], 1)
        jsonschema.validate(json.loads((skill / 'references/example.json').read_bytes()), schema)

    def test_same_native_registration_and_embedded_core(self):
        profile = tomllib.loads((ROOT / '.codex/agents/organizador-trazos.toml').read_text(encoding='utf-8'))
        self.assertIn((ROOT / 'agents/organizador-trazos/CORE.md').read_text(encoding='utf-8'), profile['developer_instructions'])
        self.assertEqual(profile['name'], 'organizador-trazos')
        self.assertEqual((ROOT / '.codex/config.toml').read_bytes(), package.config_before())

    def test_native_adapter_has_no_crlf_whitespace_regression(self):
        self.assertNotIn(b'\r\n', (ROOT / '.codex/agents/organizador-trazos.toml').read_bytes())

    def test_installation_verifier_accepts_checkout_and_isolated_bundle(self):
        self.assertEqual(package.verify_installations()['checkout']['installation'], 'PASS')

    def test_unchanged_dependencies_are_reused_byte_for_byte(self):
        for name, version in package.REUSED.items():
            old, _ = inspect(package.PREVIOUS / 'packages' / f'{name}-{version}.zip')
            self.assertEqual(old, files_at(ROOT / '.agents/skills' / name))

    def test_negative_changed_or_missing_skill_is_rejected(self):
        bundle = package.RELEASE / 'packages/organizador-trazos-1.2.0-rc.3.zip'
        for mutation in ['change', 'missing']:
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as tmp:
                target = Path(tmp)
                with zipfile.ZipFile(bundle) as archive:
                    archive.extractall(target)
                path = target / '.agents/skills/organizador-estudio/references/organizacion-jerarquica.md'
                if mutation == 'change':
                    path.write_bytes(path.read_bytes() + b'altered\n')
                else:
                    path.unlink()
                result = package.run_verifier(target, target / 'installed-payload.json')
                self.assertEqual(result.returncode, 1)
                report = json.loads(result.stdout)
                self.assertEqual(report['installation'], 'FAIL')
                self.assertTrue(any('organizacion-jerarquica.md' in p.get('path', '') for p in report['problems']))

    def test_existing_archives_cannot_be_overwritten(self):
        path = package.RELEASE / 'packages/organizador-estudio-2.1.0-rc.1.zip'
        before = package.sha(path.read_bytes())
        with self.assertRaises((AssertionError, SystemExit)):
            package.build()
        self.assertEqual(before, package.sha(path.read_bytes()))

    def test_protected_runtime_drawing_history_and_oficios_are_unchanged(self):
        self.assertEqual(package.preservation()['changed'], [])


if __name__ == '__main__':
    unittest.main()
