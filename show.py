"""Show the note of a folder: python show.py [folder]."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "dejavu"))
from load_point import note  # noqa: E402


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(note({"cwd": argv[0] if argv else "."}) or "No recent note for this folder.")


if __name__ == "__main__":
    main(sys.argv[1:])
