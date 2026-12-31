import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

PASS = pathlib.Path(__file__).resolve().parent.parent / "pass.py"


class PassTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = pathlib.Path(temp.name)
        self.project = self.home / "my project"
        self.project.mkdir()

    def talk(self, text):
        folder = self.home / "projects" / re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(self.project))
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "a.jsonl").write_text(json.dumps({"type": "user", "message": {"content": text}}), encoding="utf-8")

    def run_pass(self, *args):
        return subprocess.run([sys.executable, str(PASS), str(self.project), *args], capture_output=True,
                              encoding="utf-8", timeout=30,
                              env={**os.environ, "CLAUDE_CONFIG_DIR": str(self.home),
                                   "DEJAVU_DIR": str(self.home / "points")})

    def test_reads_the_conversation_and_hides_keys(self):
        self.talk("fix the login, password=abc123")
        done = self.run_pass()
        self.assertIn("fix the login", done.stdout)
        self.assertNotIn("abc123", done.stdout)

    def test_file_stays_out_of_git(self):
        subprocess.run(["git", "init", "-q", str(self.project)], check=True, capture_output=True)
        self.talk("first")
        self.assertEqual(self.run_pass("--file").returncode, 0)
        self.talk("second")
        self.assertEqual(self.run_pass("--file").returncode, 0)
        self.assertIn("second", (self.project / "DEJAVU.md").read_text(encoding="utf-8"))
        status = subprocess.run(["git", "-C", str(self.project), "status", "--porcelain"],
                                capture_output=True, encoding="utf-8", check=True)
        self.assertEqual(status.stdout, "")

    def test_never_writes_over_a_file_of_the_person(self):
        (self.project / "DEJAVU.md").write_text("mine", encoding="utf-8")
        self.talk("x")
        self.assertEqual(self.run_pass("--file").returncode, 1)
        self.assertEqual((self.project / "DEJAVU.md").read_text(encoding="utf-8"), "mine")

    def test_nothing_to_pass(self):
        self.assertIn("No conversation", self.run_pass().stdout)


if __name__ == "__main__":
    unittest.main()
