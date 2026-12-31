import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

import install

OTHER = {"hooks": [{"type": "command", "command": "echo mine"}]}


class InstallTest(unittest.TestCase):
    def test_install_twice_then_remove_keeps_what_was_there(self):
        old = {"hooks": [{"type": "command", "command": "python old/save_point.py"}]}
        settings = {"theme": "auto", "hooks": {"SessionEnd": [OTHER, old]}}
        folder = pathlib.Path("x")
        install.update(install.update(settings, folder), folder)
        self.assertEqual(len(settings["hooks"]["SessionEnd"]), 2)
        install.update(settings, folder, remove=True)
        self.assertEqual(settings, {"theme": "auto", "hooks": {"SessionEnd": [OTHER]}})

    def test_installed_scripts_run(self):
        with tempfile.TemporaryDirectory() as folder:
            settings = pathlib.Path(folder, "settings.json")
            subprocess.run([sys.executable, install.__file__, "--settings", str(settings)],
                           check=True, capture_output=True)
            for entries in json.loads(settings.read_text())["hooks"].values():
                script = entries[0]["hooks"][0]["command"].split('"')[3]
                subprocess.run([sys.executable, script], input=b"{}", check=True, capture_output=True, timeout=30)


if __name__ == "__main__":
    unittest.main()
