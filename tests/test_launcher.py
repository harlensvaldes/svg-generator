import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from studio import launcher


class LauncherTests(unittest.TestCase):
    def test_requirements_check_uses_all_pinned_distributions(self):
        with patch.object(launcher.subprocess, "run") as run:
            run.return_value.returncode = 0
            self.assertTrue(launcher.dependencies_ready(Path("python")))
        command = run.call_args.args[0]
        self.assertIn("uvicorn==0.54.0", command)
        self.assertIn("scikit-image==0.26.0", command)
        self.assertIn("python-multipart==0.0.34", command)

    def test_occupied_port_does_not_start_server_or_open_browser(self):
        with patch.object(launcher, "port_available", return_value=False), \
             patch.object(launcher.subprocess, "Popen") as start, \
             patch.object(launcher.webbrowser, "open") as browser:
            self.assertEqual(launcher.main([]), 1)
        start.assert_not_called()
        browser.assert_not_called()

    def test_existing_environment_starts_without_reinstalling(self):
        process = MagicMock()
        process.wait.return_value = 0
        process.poll.return_value = 0
        with tempfile.TemporaryDirectory() as directory:
            environment = Path(directory) / ".venv"
            python = launcher.python_in(environment)
            python.parent.mkdir(parents=True)
            python.touch()
            with patch.object(launcher, "ENVIRONMENT", environment), \
                 patch.object(launcher, "port_available", return_value=True), \
                 patch.object(launcher, "environment_supported", return_value=True), \
                 patch.object(launcher, "dependencies_ready", return_value=True), \
                 patch.object(launcher.venv, "create") as create, \
                 patch.object(launcher.subprocess, "run") as install, \
                 patch.object(launcher.subprocess, "Popen", return_value=process) as start, \
                 patch.object(launcher, "wait_for_server", return_value=True), \
                 patch.object(launcher.webbrowser, "open", return_value=True) as browser:
                self.assertEqual(launcher.main([]), 0)
        create.assert_not_called()
        install.assert_not_called()
        self.assertIn("studio.app:app", start.call_args.args[0])
        browser.assert_called_once_with(launcher.ADDRESS)

    def test_invalid_existing_environment_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            environment = Path(directory) / ".venv"
            environment.mkdir()
            with patch.object(launcher, "ENVIRONMENT", environment), \
                 patch.object(launcher, "port_available", return_value=True), \
                 patch.object(launcher.venv, "create") as create:
                self.assertEqual(launcher.main([]), 1)
        create.assert_not_called()

    def test_first_run_creates_environment_and_installs_dependencies(self):
        process = MagicMock()
        process.wait.return_value = 0
        process.poll.return_value = 0
        with tempfile.TemporaryDirectory() as directory:
            environment = Path(directory) / ".venv"
            with patch.object(launcher, "ENVIRONMENT", environment), \
                 patch.object(launcher, "port_available", return_value=True), \
                 patch.object(launcher, "environment_supported", return_value=True), \
                 patch.object(launcher, "dependencies_ready", return_value=False), \
                 patch.object(launcher.venv, "create") as create, \
                 patch.object(launcher.subprocess, "run") as install, \
                 patch.object(launcher.subprocess, "Popen", return_value=process), \
                 patch.object(launcher, "wait_for_server", return_value=True), \
                 patch.object(launcher.webbrowser, "open") as browser:
                self.assertEqual(launcher.main(["--no-browser"]), 0)
        create.assert_called_once_with(environment, with_pip=True)
        self.assertIn("pip", install.call_args.args[0])
        browser.assert_not_called()


if __name__ == "__main__":
    unittest.main()
