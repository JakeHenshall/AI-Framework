#!/usr/bin/env bash
# afterFileEdit hook — lightweight post-edit checks on agent-written code.
#
# Input (stdin): { "file_path": "...", "edits": [{ "old_string", "new_string" }] }
# Output: none required (side-effect only). Never blocks; never rewrites files.
#
# Keep this FAST. Anything expensive belongs in scripts/verify.sh, not here.
set -uo pipefail

input="$(cat)"

command -v python3 >/dev/null 2>&1 || exit 0

python3 - "$input" <<'PY'
import json
import os
import subprocess
import sys

try:
    data = json.loads(sys.argv[1])
except Exception:
    sys.exit(0)

path = str(data.get("file_path", ""))
if not path or not os.path.isfile(path):
    sys.exit(0)

name = os.path.basename(path)
messages = []

# Shell scripts: syntax-check only if bash exists and the file looks like a script.
if name.endswith(".sh"):
    bash = "/bin/bash"
    if os.path.exists(bash):
        try:
            r = subprocess.run(
                [bash, "-n", path], capture_output=True, text=True, timeout=5
            )
            if r.returncode != 0:
                messages.append(f"bash -n reported a syntax problem in {path}:\n{r.stderr.strip()}")
        except Exception:
            pass

# Python files: cheap compile check (no imports executed).
if name.endswith(".py"):
    try:
        with open(path, "rb") as fh:
            source = fh.read()
        compile(source, path, "exec")
    except SyntaxError as exc:
        messages.append(f"{path}: syntax error at line {exc.lineno}: {exc.msg}")
    except Exception:
        pass

# JSON / JSONC config files the framework itself ships.
if name in ("hooks.json", "mcp.json"):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
        # strip //-comments crudely for jsonc tolerance
        import re as _re
        stripped = _re.sub(r"^\s*//.*$", "", text, flags=_re.MULTILINE)
        json.loads(stripped)
    except Exception as exc:
        messages.append(f"{path}: invalid JSON: {exc}")
    except Exception:  # noqa: E722 - keep the hook alive no matter what
        pass

if messages:
    print(json.dumps({
        "additional_context":
            "AI Framework after-edit checks:\n- " + "\n- ".join(messages)
    }))
sys.exit(0)
PY
