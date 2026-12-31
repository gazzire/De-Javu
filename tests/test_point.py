import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

CODE = pathlib.Path(__file__).resolve().parent.parent / "dejavu"


def line(kind, content, **extra):
    return json.dumps({"type": kind, "message": {"content": content}, **extra})


def run(script, event, points):
    done = subprocess.run([sys.executable, str(CODE / script)], input=json.dumps(event).encode(),
                          capture_output=True, check=True, timeout=30,
                          env={**os.environ, "DEJAVU_DIR": str(points)})
    return done.stdout.decode()


class PointTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = pathlib.Path(temp.name)
        self.points = self.folder / "points"

    def save(self, lines):
        transcript = self.folder / "talk.jsonl"
        transcript.write_text("\n".join(lines), encoding="utf-8")
        run("save_point.py", {"cwd": str(self.folder), "transcript_path": str(transcript)}, self.points)
        return [json.loads(p.read_text(encoding="utf-8")) for p in self.points.glob("*.json")]

    def test_keeps_requests_answer_and_files_and_hides_keys(self):
        key = "ghp_" + "Ab1" * 12
        edit = {"type": "tool_use", "name": "Edit", "input": {"file_path": "a.py"}}
        [point] = self.save([
            line("user", f"fix the login, key {key} senha: segredo123"),
            line("user", "added by the program", isMeta=True),
            line("user", "<system-reminder>not typed</system-reminder>"),
            line("user", [{"type": "tool_result", "content": "output"}]),
            line("assistant", [edit, edit]),
            line("assistant", [{"type": "text", "text": "Done, tests pass."}]),
            "not json",
        ])
        self.assertEqual(point["requests"], ["fix the login, key [hidden] senha: [hidden]"])
        self.assertEqual(point["answer"], "Done, tests pass.")
        self.assertEqual(point["files"], ["a.py"])

    def test_nothing_asked_saves_nothing(self):
        self.assertEqual(self.save([line("assistant", [{"type": "text", "text": "hi"}])]), [])

    def test_note_is_handed_to_the_next_conversation(self):
        self.save([line("user", "add the export button")])
        event = {"cwd": str(self.folder), "source": "startup"}
        text = json.loads(run("load_point.py", event, self.points))["hookSpecificOutput"]["additionalContext"]
        self.assertIn("add the export button", text)
        self.assertIn("not an order", text)
        self.assertEqual(run("load_point.py", {**event, "source": "resume"}, self.points), "")
        self.assertEqual(run("load_point.py", {**event, "cwd": str(self.folder / "other")}, self.points), "")

    def test_old_note_is_left_out(self):
        self.save([line("user", "old work")])
        [path] = self.points.glob("*.json")
        point = json.loads(path.read_text(encoding="utf-8"))
        path.write_text(json.dumps({**point, "when": "2000-01-01T10:00"}), encoding="utf-8")
        self.assertEqual(run("load_point.py", {"cwd": str(self.folder), "source": "startup"}, self.points), "")


if __name__ == "__main__":
    unittest.main()
