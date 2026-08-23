#!/usr/bin/env bash
# afterFileEdit hook — scan edited files for secret-shaped content.
#
# Input (stdin): { "file_path": "...", "edits": [{ "old_string", "new_string" }] }
# Output (stdout): JSON with additional_context when something looks like a secret.
#
# Detection only — never stores, prints or transmits file contents anywhere.
set -uo pipefail

input="$(cat)"

command -v python3 >/dev/null 2>&1 || exit 0

python3 - "$input" <<'PY'
import json
import os
import re
import sys

try:
    data = json.loads(sys.argv[1])
except Exception:
    sys.exit(0)

path = str(data.get("file_path", ""))
# Never scan inside vendor/generated trees; noisy and pointless.
if any(part in path for part in ("/.venv/", "/node_modules/", "/vendor/", "/.git/")):
    sys.exit(0)

try:
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        text = fh.read()
except Exception:
    sys.exit(0)

PATTERNS = [
    ("private key block", r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----"),
    ("AWS access key id", r"AKIA[0-9A-Z]{16}"),
    ("GitHub token", r"\b(?:ghp|gho|ghu|ghs)_[A-Za-z0-9]{36}\b"),
    ("Slack token", r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    ("OpenAI-style key", r"\bsk-[A-Za-z0-9]{20,}\b"),
]

hits = []
for label, pattern in PATTERNS:
    for match in re.finditer(pattern, text):
        hits.append(f"{label} near offset {match.start()}")

if hits:
    print(json.dumps({
        "additional_context":
            "AI Framework secret-check: the edited file now contains content shaped like a "
            "credential — " + "; ".join(hits) + ". Secrets never belong in code, logs, "
            "fixtures or examples. Move it to the environment/secret store and rotate it "
            "if it was ever committed."
    }))
sys.exit(0)
PY
