"""Hide anything that looks like a key or a password."""
import re

PATTERNS = (
    r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----",
    r"\bAKIA[0-9A-Z]{16}\b",
    r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})",
    r"\bsk-ant-[A-Za-z0-9_-]{20,}",
    r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}",
    r"\bAIza[0-9A-Za-z_-]{35}",
    r"\bxox[abprs]-[0-9A-Za-z-]{10,}",
    r"\b[sr]k_live_[0-9A-Za-z]{20,}",
)
PASSWORD = re.compile(r"(?i)((?:password|passwd|senha|secret|token|api_?key)\s*(?:[:=]|é)\s*)\S+")


def hide(text):
    for pattern in PATTERNS:
        text = re.sub(pattern, "[hidden]", text)
    return PASSWORD.sub(r"\1[hidden]", text)
