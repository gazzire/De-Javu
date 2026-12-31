"""Hide anything that looks like a key or a password.

Hiding too much only makes the note poorer; hiding too little leaks, so the
patterns lean towards hiding.
"""
import re

# a private key is hidden up to its END line, or to the end of the text without one
KEY_END = r".*?(?:-----END (?:[A-Z]+ )?PRIVATE KEY-----|\Z)"
KEYS = (
    r"(?s)-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----" + KEY_END,
    r"\bAKIA[0-9A-Z]{16}\b",
    r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})",
    r"\bsk-ant-[A-Za-z0-9_-]{20,}",
    r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}",
    r"\bAIza[0-9A-Za-z_-]{35}",
    r"\bxox[abprs]-[0-9A-Za-z-]{10,}",
    r"\b[sr]k_live_[0-9A-Za-z]{20,}",
    r"\beyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{8,}",
)
QUOTED = r""""(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'"""
# the first group stays, what follows it is hidden
VALUES = (
    # a password may have spaces: hide up to the end of the line
    r"""((?:password|passwd|pwd|senha)["']?(?:\s*[:=]\s*|\s+(?:é|eh|e|is)\s+))(?:%s|[^\n,;]+)""" % QUOTED,
    r"""((?:secret|token|api[_-]?key)["']?(?:\s*[:=]\s*|\s+(?:é|is)\s+))(?:%s|[^\s,;]+)""" % QUOTED,
    r"""(authorization["']?\s*[:=]\s*["']?(?:(?:bearer|basic|token)\s+)?)[^\s"',;]+""",
    r"""(\bbearer\s+)(?=[\w.~+/=-]*\d)[\w.~+/=-]{8,}""",
)
# the password of an address such as postgres://user:password@host
ADDRESS = re.compile(r"(\b[a-z][a-z0-9+.-]*://[^\s/:@]*:)[^\s/]+(?=@)", re.IGNORECASE)


def hide(text):
    for pattern in KEYS:
        text = re.sub(pattern, "[hidden]", text)
    text = ADDRESS.sub(r"\1[hidden]", text)
    for pattern in VALUES:
        text = re.sub(pattern, r"\1[hidden]", text, flags=re.IGNORECASE)
    return text
