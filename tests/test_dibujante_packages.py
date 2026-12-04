import sys
import tempfile
import unittest
from pathlib import Path
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import package_dibujante_candidate as packages


class PackageTests(unittest.TestCase):
    def create(self, directory):
        archive = directory / 'fixture.zip'
        packages.write_package(archive, {'fixture/SKILL.md': b'candidate bytes\n'},
                               component='fixture', version='0.1.0-rc.1', task='test',
                               install_base='.agents/skills', license_bytes=b'test license')
        return archive

    def test_installation_drift_is_detected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = self.create(root)
            target = root / '.agents/skills/fixture/SKILL.md'
            target.parent.mkdir(parents=True)
            target.write_bytes(b'candidate bytes\n')
            self.assertTrue(packages.verify_package(archive, root)['installed_bytes_verified'])
            target.write_bytes(b'different bytes\n')
            with self.assertRaisesRegex(ValueError, 'Installed bytes differ'):
                packages.verify_package(archive, root)

    def test_extra_archive_member_is_detected(self):
        with tempfile.TemporaryDirectory() as temp:
            archive = self.create(Path(temp))
            with zipfile.ZipFile(archive, 'a') as z:
                z.writestr('unexpected.txt', b'undeclared')
            with self.assertRaisesRegex(ValueError, 'explicit inventory'):
                packages.verify_package(archive)

    def test_existing_archive_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = self.create(root)
            before = archive.read_bytes()
            with self.assertRaises(FileExistsError):
                self.create(root)
            self.assertEqual(archive.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
