![De-Javu](capa-dejavu-animado.gif)

# De-Javu

[![Leia em português](https://img.shields.io/badge/Leia%20em-portugu%C3%AAs-2ea44f)](README.pt-BR.md)

An automatic note for your next Claude Code conversation: when one ends, it records where you stopped; the next one in the same folder reads it.

Python 3.10+, nothing else to install. Everything stays on your computer.

## What it keeps

The last five requests, the last answer and the files changed by the editing tools. Keys and passwords it recognizes are hidden. Files changed by terminal commands are not listed among them, but in a git project the note also has the branch, the last commits and what is not committed.

The next conversation in the same folder receives the note for 14 days, marked as a record and not as an order. A resumed conversation does not receive it.

## Turn it on

```
python install.py
python install.py --remove
```

## Read the note yourself

```
python show.py C:\path\to\project
```

## Continue in another assistant

Out of Claude usage? Pass the work to Codex, Gemini or Cursor:

```
python pass.py C:\path\to\project --file
```

Then tell the other assistant: read DEJAVU.md. The file has the last requests, answer and changed files, with recognized keys hidden, and is kept out of git. Without `--file` the note is only printed. The other company receives what the assistant reads, so look at the file first.

## Tests

```
python -m unittest discover -s tests -t .
```

[MIT](LICENSE)
