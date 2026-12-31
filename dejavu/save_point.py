"""PreCompact and SessionEnd hook: keep a short note of where the work stopped.

The note holds the last requests, the last answer and the files changed. It is
kept in ~/.claude/dejavu, never inside the project, and anything that
looks like a key is hidden.
"""
import datetime
import hashlib
import json
import os
import pathlib
import re

import sys

from hide import hide
from repo import state

REQUESTS, FILES = 5, 15


def folder():
    chosen = os.environ.get("DEJAVU_DIR")
    return pathlib.Path(chosen) if chosen else pathlib.Path.home() / ".claude" / "dejavu"


def path_for(project):
    key = os.path.normcase(os.path.abspath(project))
    return folder() / (hashlib.sha256(key.encode()).hexdigest()[:16] + ".json")


def short(text, limit):
    # hide before cutting, so half a key is never left behind
    text = " ".join(hide(text).split())
    return text if len(text) <= limit else text[:limit] + "…"


def read_talk(lines):
    """(requests of the person, last answer, files changed) of a transcript."""
    requests, answer, files = [], "", []
    for line in lines:
        try:
            entry = json.loads(line)
            content = entry["message"]["content"]
            kind = entry["type"]
        except (ValueError, KeyError, TypeError):
            continue
        if entry.get("isMeta") or entry.get("isSidechain") or entry.get("isCompactSummary"):
            continue
        blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content
        blocks = [b for b in blocks if isinstance(b, dict)]
        text = " ".join(b.get("text", "") for b in blocks if b.get("type") == "text")
        # text in angle brackets is added by the program, not typed by the person
        text = re.sub(r"(?s)<([a-z_-]+)[^>]*>.*?</\1[^>]*>", "", text).strip()
        if kind == "user" and text:
            requests.append(short(text, 300))
        elif kind == "assistant":
            answer = short(text, 1200) if text else answer
            for block in blocks:
                if block.get("type") == "tool_use" and block.get("name") in ("Write", "Edit", "NotebookEdit"):
                    data = block.get("input") or {}
                    name = data.get("file_path") or data.get("notebook_path")
                    if name:
                        files = [f for f in files if f != name] + [name]
    return requests[-REQUESTS:], answer, files[-FILES:]


def read_event():
    try:
        event = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    except (ValueError, UnicodeDecodeError):
        return {}
    return event if isinstance(event, dict) else {}


def save(event):
    project, transcript = event.get("cwd"), event.get("transcript_path")
    if not project or not transcript:
        return None
    try:
        with open(transcript, encoding="utf-8", errors="replace") as lines:
            requests, answer, files = read_talk(lines)
    except OSError:
        return None
    if not requests:
        return None
    point = {"when": datetime.datetime.now().isoformat(timespec="minutes"), "project": project,
             "requests": requests, "answer": answer, "files": files,
             "git": [short(line, 200) for line in state(project)]}
    target = path_for(project)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(point, ensure_ascii=False, indent=1), encoding="utf-8")
    return target


if __name__ == "__main__":
    save(read_event())
