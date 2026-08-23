#!/usr/bin/env bash
# beforeShellExecution hook — gate obviously destructive shell commands.
#
# Input (stdin):  { "command": "...", "cwd": "..." , ... }
# Output (stdout, when denying): { "permission": "ask"|"deny", ... }
# Exit codes: 0 = decision JSON used; 2 = block; anything else = fail-open.
#
# Deliberately narrow: only operations that are catastrophic AND unambiguous.
# Broad policy belongs in project configuration, not a starter hook.
set -uo pipefail

input="$(cat)"

command -v python3 >/dev/null 2>&1 || exit 0

python3 - "$input" <<'PY'
import json
import re
import sys

try:
    data = json.loads(sys.argv[1])
except Exception:
    sys.exit(0)  # unparsable input -> fail-open

cmd = str(data.get("command", ""))


def flag_rm(tokens):
    """Return a reason when an rm targets the whole tree, home, or parents."""
    if "rm" not in [t for t in tokens]:
        return None
    idx = tokens.index("rm")
    targets = []
    for tok in tokens[idx + 1:]:
        if tok == "--":
            continue
        if tok.startswith("-") and len(tok) > 1:
            if "no-preserve-root" in tok:
                return "rm with --no-preserve-root"
            continue
        targets.append(tok)
    for t in targets:
        norm = t.rstrip("/").rstrip("*").rstrip("/")
        if norm in ("", "~", "$HOME", "..") or norm.startswith("../.."):
            return f"rm targeting {t!r}"
    return None


reason = None

tokens = cmd.split()
if tokens:
    # Skip a leading sudo/env wrapper for detection purposes.
    while tokens and tokens[0] in ("sudo", "env", "nice"):
        tokens = tokens[1:]
    reason = flag_rm(tokens)

DESTRUCTIVE_RES = [
    (r"\bgit\s+reset\s+--hard\s+(?:origin/)?(?:main|master)\b",
     "git reset --hard onto the default branch"),
    # Any forced git clean discards UNTRACKED work irrecoverably (-fd/-fdx/...).
    (r"\bgit\s+clean\s+(?:[^;&|]*\s)?-[a-zA-Z]*f",
     "forced git clean discarding untracked files"),
    (r"\bmkfs(\.\w+)?\s", "mkfs"),
    (r"\bdd\b[^|]*\bof=/dev/(?:disk|sd|nvme)", "dd writing to a raw disk"),
    (r">\s*/dev/sd[a-z]", "redirect into a raw disk device"),
    (r"\b(shutdown|reboot|halt)\b", "shutdown/reboot/halt"),
    (r":\(\)\s*\{\s*:\|\:\s*&\s*\}\s*;", "fork bomb"),
]

if reason is None:
    for pattern, label in DESTRUCTIVE_RES:
        if re.search(pattern, cmd):
            reason = label
            break

if reason:
    print(json.dumps({
        "permission": "ask",
        "user_message": (
            f"AI Framework guard: this command looks destructive ({reason}). "
            "Review before allowing."
        ),
        "agent_message": (
            "Flagged by .cursor/hooks/verify-dangerous-command.sh as potentially "
            f"destructive ({reason}). Confirm with the user, or choose a safer "
            "equivalent that does not destroy untracked work."
        ),
    }))

sys.exit(0)
PY
