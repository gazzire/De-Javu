"""Where the repository of a folder stands: branch, last commits and what is not committed."""
import subprocess

COMMITS, CHANGED = 3, 15


def _git(project, *args):
    # settings of the repository must not make git run other programs
    command = ["git", "-C", str(project), "-c", "core.fsmonitor=false", "-c", "core.quotepath=false", *args]
    try:
        done = subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace", timeout=15)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return "" if done.returncode else done.stdout.rstrip()


def state(project):
    """Lines that describe the repository; empty when there is none."""
    status = _git(project, "status", "--porcelain", "--branch").splitlines()
    if not status:
        return []
    out = [f"branch: {status[0].removeprefix('## ')}"]
    out += [f"commit: {line}" for line in _git(project, "log", f"-{COMMITS}", "--format=%h %s").splitlines()]
    out += [f"not committed: {line}" for line in status[1:CHANGED + 1]]
    if len(status) - 1 > CHANGED:
        out.append(f"not committed: and {len(status) - 1 - CHANGED} more")
    return out
