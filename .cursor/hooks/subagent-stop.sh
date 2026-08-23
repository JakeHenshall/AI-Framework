#!/usr/bin/env bash
# subagentStop hook — record review subagent outcomes for the working memory.
#
# Input (stdin): { "subagent_type", "status", "task", "description",
#                  "summary", "modified_files", ... }
# Output: none required. This hook never blocks and never loops
# (no followup_message is emitted).
#
# Appends a one-line record to .ai/REVIEW_LOG.md when a subagent finishes,
# so review conclusions survive the session. Fails absolutely silent.
set -uo pipefail

input="$(cat)"

command -v python3 >/dev/null 2>&1 || exit 0

python3 - "$input" <<'PY'
import datetime
import json
import os
import sys

try:
    data = json.loads(sys.argv[1])
except Exception:
    sys.exit(0)

status = str(data.get("status", "unknown"))
task = str(data.get("task") or data.get("description") or "").strip()
summary = str(data.get("summary", "")).strip().replace("\n", " ")[:200]
kind = str(data.get("subagent_type", "unknown"))

root = os.environ.get("CURSOR_PROJECT_DIR") or os.getcwd()
log = os.path.join(root, ".ai", "REVIEW_LOG.md")

try:
    os.makedirs(os.path.dirname(log), exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    line = f"- {stamp} · {kind} · {status} · {task[:120]} · {summary}\n"
    if not os.path.exists(log):
        with open(log, "w", encoding="utf-8") as fh:
            fh.write(
                "# Review log\n\n"
                "One line per reviewer-subagent completion, appended by "
                ".cursor/hooks/subagent-stop.sh. Disposable working memory — "
                "see .ai/README.md. Never contains secrets.\n\n"
            )
    with open(log, "a", encoding="utf-8") as fh:
        fh.write(line)
except Exception:
    pass  # logging must never break the agent loop

sys.exit(0)
PY
