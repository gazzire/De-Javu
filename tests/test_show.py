import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

SHOW = pathlib.Path(__file__).resolve().parent.parent / "show.py"


class ShowTest(unittest.TestCase):
    def test_folder_without_note(self):
        with tempfile.TemporaryDirectory() as folder:
            done = subprocess.run([sys.executable, str(SHOW), folder], capture_output=True, check=True,
                                  timeout=30, env={**os.environ, "DEJAVU_DIR": folder})
        self.assertIn(b"No recent note", done.stdout)


if __name__ == "__main__":
    unittest.main()
