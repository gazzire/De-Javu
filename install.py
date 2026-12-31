"""Turn De-Javu on or off in Claude Code.

    python install.py            # ~/.claude/settings.json
    python install.py --remove

The scripts are copied next to the settings file, so moving this folder does
not break them. Other hooks are left as they are.
"""
import argparse
import json
import pathlib
import shutil
import sys

SOURCE = pathlib.Path(__file__).resolve().parent / "dejavu"
EVENTS = {"SessionStart": "load_point.py", "PreCompact": "save_point.py", "SessionEnd": "save_point.py"}


def ours(entry):
    # also matches an earlier copy of the same scripts, so the note is never handed over twice
    return any(name in hook.get("command", "") for hook in entry.get("hooks", []) for name in EVENTS.values())


def update(settings, folder, remove=False):
    hooks = settings.setdefault("hooks", {})
    python = pathlib.Path(sys.executable).as_posix()
    for event, name in EVENTS.items():
        entries = [e for e in hooks.get(event, []) if not ours(e)]
        if not remove:
            command = f'"{python}" "{(folder / name).as_posix()}"'
            entries.append({"hooks": [{"type": "command", "command": command, "timeout": 60}]})
        if entries:
            hooks[event] = entries
        else:
            hooks.pop(event, None)
    if not hooks:
        del settings["hooks"]
    return settings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--settings", type=pathlib.Path,
                        default=pathlib.Path.home() / ".claude" / "settings.json")
    parser.add_argument("--remove", action="store_true")
    args = parser.parse_args()
    settings = {}
    if args.settings.exists():
        settings = json.loads(args.settings.read_text(encoding="utf-8-sig"))
        shutil.copy(args.settings, str(args.settings) + ".bak")
    args.settings.parent.mkdir(parents=True, exist_ok=True)
    folder = args.settings.resolve().parent / "dejavu-hooks"
    if not args.remove:
        folder.mkdir(exist_ok=True)
        for source in SOURCE.glob("*.py"):
            shutil.copy(source, folder / source.name)
    args.settings.write_text(json.dumps(update(settings, folder, args.remove), indent=2) + "\n", encoding="utf-8")
    print(("Removed from " if args.remove else "Installed in ") + str(args.settings))


if __name__ == "__main__":
    main()
