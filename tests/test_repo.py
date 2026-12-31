import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "dejavu"))
from repo import state  # noqa: E402
import save_point  # noqa: E402


def git(folder, *args):
    subprocess.run(["git", "-C", folder, "-c", "user.name=t", "-c", "user.email=t@t", *args],
                   check=True, capture_output=True)


class RepoTest(unittest.TestCase):
    def test_branch_commit_and_loose_file(self):
        with tempfile.TemporaryDirectory() as folder:
            git(folder, "init", "-q", "-b", "work")
            pathlib.Path(folder, "a.txt").write_text("a")
            git(folder, "add", "a.txt")
            git(folder, "commit", "-qm", "first step")
            pathlib.Path(folder, "made-by-a-command.txt").write_text("b")
            text = "\n".join(state(folder))
        self.assertIn("branch: work", text)
        self.assertIn("first step", text)
        self.assertIn("not committed: ?? made-by-a-command.txt", text)

    def test_folder_without_git(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(state(folder), [])


if __name__ == "__main__":
    unittest.main()
