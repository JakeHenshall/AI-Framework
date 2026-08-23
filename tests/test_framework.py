#!/usr/bin/env python3
"""Self-validation suite for the AI Framework itself (NOU-855).

Run: pytest -q   (or scripts/verify.sh)

These tests keep the framework from rotting:

* every required file exists in canonical templates,
* internal markdown links resolve,
* JSON/config parses,
* no real-looking secrets anywhere in templates,
* unknown facts are marked TODO: DEFINE instead of fabricated,
* reviewer prompts reference skills/files that actually exist,
* core instructions stay consistent across AGENTS.md / rules / skills,
* universal content is sourced canonically (single manifest),
* scaffold output is deterministic, preserving, and idempotent,
* `check` mode never mutates anything.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCAFFOLD = REPO_ROOT / "scripts" / "scaffold.py"
MANIFEST_PATH = REPO_ROOT / "framework.json"

TEXT_SUFFIXES = {
    ".md", ".mdc", ".json", ".sh", ".py", ".example", "", ".txt",
}

# Files excluded from the naive secret-pattern scan. .githooks/pre-commit
# intentionally CONTAINS secret-shaped regexes as *detection patterns* run
# against staged diffs; it never stores credentials itself.
SECRET_SCAN_EXCLUDES = {".githooks/pre-commit"}

SECRET_PATTERNS = [
    r"AKIA[0-9A-Z]{16}",                      # AWS access key id
    r"ghp_[A-Za-z0-9]{36}",                   # GitHub PAT
    r"xox[baprs]-[A-Za-z0-9-]{10,}",          # Slack token
    r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",  # private keys
    r"sk-[A-Za-z0-9]{20,}",                   # OpenAI-style key
]


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def repo_text_files() -> list[Path]:
    out = []
    skip_parts = {".git", "__pycache__", ".pytest_cache", ".venv", "node_modules"}
    for path in REPO_ROOT.rglob("*"):
        if path.is_dir():
            continue
        if any(part in skip_parts for part in path.parts):
            continue
        if path.suffix in TEXT_SUFFIXES or path.name == ".env.example":
            out.append(path)
    return out


def run_scaffold(mode: str, target: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCAFFOLD), mode, str(target), *extra],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
    )


def tree_snapshot(root: Path) -> dict[str, str]:
    """Map of relative-path -> sha256 for every file under root."""
    snap: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        if path.is_file():
            rel = str(path.relative_to(root))
            snap[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return snap


def make_fixture(kind: str, base: Path) -> Path:
    root = base / kind
    root.mkdir(parents=True)
    if kind == "js":
        (root / "package.json").write_text(
            json.dumps({"name": "js-app", "scripts": {"test": "vitest run"}}),
            encoding="utf-8",
        )
        (root / "src").mkdir()
        (root / "src" / "index.ts").write_text("export const x = 1;\n", encoding="utf-8")
    elif kind == "backend":
        (root / "pyproject.toml").write_text(
            '[project]\nname = "backend"\n', encoding="utf-8"
        )
        (root / "migrations").mkdir()
        (root / "migrations" / "0001_init.sql").write_text(
            "CREATE TABLE users (id serial primary key);\n", encoding="utf-8"
        )
        (root / "tests").mkdir()
        (root / "tests" / "test_smoke.py").write_text(
            "def test_smoke():\n    assert True\n", encoding="utf-8"
        )
    elif kind == "existing":
        (root / "README.md").write_text(
            "# My Existing App\n\nCareful words live here.\n", encoding="utf-8"
        )
        (root / "AGENTS.md").write_text(
            "# House Rules\n\nNever touch the legacy folder.\n", encoding="utf-8"
        )
        docs = root / "docs"
        docs.mkdir()
        (docs / "HISTORY.md").write_text("# History\nLong story.\n", encoding="utf-8")
    elif kind == "cursor-mcp":
        cur = root / ".cursor" / "rules"
        cur.mkdir(parents=True)
        (cur / "house-style.mdc").write_text(
            "---\ndescription: house style\nglobs:\nalwaysApply: true\n---\nUse tabs.\n",
            encoding="utf-8",
        )
        (root / "mcp.json").write_text(
            json.dumps({"mcpServers": {"real-server": {"command": "existing"}}}),
            encoding="utf-8",
        )
    return root


# --------------------------------------------------------------------------
# manifest / structure
# --------------------------------------------------------------------------

def test_manifest_is_valid_json() -> None:
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert data["version"]
    assert isinstance(data["requiredPaths"], list)


def test_every_required_path_exists() -> None:
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    missing = [
        rel for rel in data["requiredPaths"]
        if not (REPO_ROOT / rel).exists()
    ]
    assert missing == [], f"required paths missing from repository: {missing}"


def test_every_scaffold_include_has_a_canonical_template() -> None:
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    missing = []
    for rel in data["scaffold"]["include"]:
        if not (REPO_ROOT / "templates" / rel).is_file() and not (REPO_ROOT / rel).is_file():
            missing.append(rel)
    assert missing == [], f"scaffold entries without canonical templates: {missing}"


def test_manifest_and_scaffold_versions_match() -> None:
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    scaffold_src = SCAFFOLD.read_text(encoding="utf-8")
    match = re.search(r'FRAMEWORK_VERSION\s*=\s*"([^"]+)"', scaffold_src)
    assert match, "scaffold.py must declare FRAMEWORK_VERSION"
    assert match.group(1) == data["version"], (
        "framework.json version and scaffold FRAMEWORK_VERSION must match"
    )


# --------------------------------------------------------------------------
# content integrity
# --------------------------------------------------------------------------

@pytest.mark.parametrize("pattern", SECRET_PATTERNS)
def test_no_real_secret_patterns_in_templates(pattern: str) -> None:
    rx = re.compile(pattern)
    hits = []
    for path in repo_text_files():
        if any(str(path.relative_to(REPO_ROOT)).startswith(ex) or
               str(path.relative_to(REPO_ROOT)) == ex
               for ex in SECRET_SCAN_EXCLUDES):
            continue
        if rx.search(path.read_text(encoding="utf-8", errors="replace")):
            hits.append(str(path))
    assert hits == [], f"secret-like pattern {pattern!r} found in: {hits}"


def _md_link_rx() -> re.Pattern:
    return re.compile(r"\[[^\]]+\]\(([^)\s]+)\)")


@pytest.mark.parametrize(
    "rel",
    [
        "AGENTS.md",
        "README.md",
        "docs/PRODUCT.md", "docs/ARCHITECTURE.md", "docs/CODEBASE.md",
        "docs/DATABASE.md", "docs/API.md", "docs/AUTH.md", "docs/SECURITY.md",
        "docs/TESTING.md", "docs/DEPLOYMENT.md", "docs/INTEGRATIONS.md",
        "docs/OBSERVABILITY.md", "docs/PERFORMANCE.md", "docs/ACCESSIBILITY.md",
        "docs/ENVIRONMENTS.md", "docs/GLOSSARY.md",
        "docs/decisions/README.md", "docs/decisions/000-template.md",
        "tasks/README.md", "tasks/TEMPLATE.md",
        ".ai/README.md", ".ai/CONTEXT.md", ".ai/CURRENT_STATE.md", ".ai/HANDOFF.md",
    ],
)
def test_internal_markdown_links_resolve(rel: str) -> None:
    doc = REPO_ROOT / rel
    text = doc.read_text(encoding="utf-8")
    broken = []
    for target in _md_link_rx().findall(text):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        path_part = target.split("#")[0]
        if not path_part:
            continue
        resolved = (doc.parent / path_part).resolve()
        if not resolved.exists():
            broken.append(target)
    assert broken == [], f"{rel}: broken relative links: {broken}"


ALL_JSON_FILES = ["framework.json", "mcp.example.json"]


@pytest.mark.parametrize("rel", ALL_JSON_FILES)
def test_json_files_parse(rel: str) -> None:
    json.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))


def test_unknown_facts_use_todo_define_not_fake_examples() -> None:
    """Docs that need project facts either mark TODO: DEFINE or explain themselves."""
    needs_facts = ["docs/PRODUCT.md", "docs/API.md", "docs/DATABASE.md"]
    for rel in needs_facts:
        text = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert "TODO: DEFINE" in text, f"{rel} should use TODO: DEFINE for unknown facts"


def test_verify_sh_exists_and_is_valid_bash() -> None:
    script = REPO_ROOT / "scripts" / "verify.sh"
    assert script.is_file()
    result = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
    assert result.returncode == 0, f"verify.sh has bash syntax errors: {result.stderr}"


def test_hooks_are_valid_bash() -> None:
    for name in ("pre-commit", "pre-push"):
        script = REPO_ROOT / ".githooks" / name
        result = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
        assert result.returncode == 0, f"{name} has bash syntax errors: {result.stderr}"


# --------------------------------------------------------------------------
# reference consistency
# --------------------------------------------------------------------------

def test_reviewer_prompts_reference_existing_skills() -> None:
    agents_dir = REPO_ROOT / "agents"
    skill_refs: dict[str, list[str]] = {}
    for prompt in agents_dir.glob("*.md"):
        text = prompt.read_text(encoding="utf-8")
        refs = re.findall(r"\(([^)]*skills/[^)]+)\)", text)
        skill_refs[prompt.name] = refs
        for ref in refs:
            resolved = (prompt.parent / ref).resolve()
            assert resolved.is_file(), (
                f"{prompt.name} references missing skill file: {ref}"
            )
    # Specialists must point somewhere; general reviewer may stand alone.
    for specialist, refs in skill_refs.items():
        if specialist != "reviewer.md":
            assert refs, f"{specialist} should reference its matching skill"


def test_cursor_rules_reference_real_files() -> None:
    rules_dir = REPO_ROOT / ".cursor" / "rules"
    for rule in rules_dir.glob("*.mdc"):
        text = rule.read_text(encoding="utf-8")
        for ref in re.findall(r"(?:AGENTS\.md|docs/[A-Za-z]+\.md|skills/[A-Za-z]+/SKILL\.md)", text):
            resolved = (rule.parent.parent.parent / ref).resolve()
            assert resolved.exists(), f"{rule.name} references missing file: {ref}"


def test_mdc_frontmatter_is_wellformed() -> None:
    for rule in (REPO_ROOT / ".cursor" / "rules").glob("*.mdc"):
        text = rule.read_text(encoding="utf-8")
        assert text.startswith("---"), f"{rule.name} missing frontmatter"
        end = text.find("---", 3)
        assert end != -1, f"{rule.name} frontmatter unterminated"
        block = text[3:end]
        assert "description:" in block, f"{rule.name} frontmatter lacks description"
        assert "alwaysApply:" in block, f"{rule.name} frontmatter lacks alwaysApply"


# --------------------------------------------------------------------------
# content regression: evergreen rules stay present
# --------------------------------------------------------------------------

EVERGREEN_ASSERTIONS = [
    # (file substring, regex that must match)
    ("AGENTS.md", r"[Ff]abricat\w*\s+(APIs|database fields|env vars|packages)"),
    ("AGENTS.md", r"[Cc]laiming checks passed"),
    ("AGENTS.md", r"authorization server-side"),
    ("AGENTS.md", r"[Hh]ardcoding secrets"),
    (".cursor/rules/security.mdc", r"authorization server-side"),
    (".cursor/rules/database.mdc", r"[Nn]ever fabricate tables"),
    (".cursor/rules/documentation.mdc", r"current reality"),
    ("skills/debugging/SKILL.md", r"[Rr]eproduce"),
    ("skills/debugging/SKILL.md", r"hypothes\w+"),
    ("skills/debugging/SKILL.md", r"root cause"),
    ("agents/reviewer.md", r"[Ee]vidence"),
    ("agents/security-reviewer.md", r"skills/security/SKILL\.md"),
    ("docs/TESTING.md", r"[Rr]egression tests"),
    (".ai/HANDOFF.md", r"[Nn]ever record a test as passed"),
    ("docs/decisions/000-template.md", r"Alternatives considered"),
]


@pytest.mark.parametrize("rel,pattern", EVERGREEN_ASSERTIONS)
def test_evergreen_rules_present(rel: str, pattern: str) -> None:
    text = (REPO_ROOT / rel).read_text(encoding="utf-8")
    assert re.search(pattern, text), f"{rel} lost evergreen rule matching {pattern!r}"


def test_core_instructions_not_contradictory() -> None:
    """The same core rule must not be stated with opposite polarity anywhere."""
    agents = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
    # Authorization must be server-side everywhere it is mentioned.
    for path in repo_text_files():
        text = path.read_text(encoding="utf-8", errors="replace")
        if "authorization" in text.lower() and "client-side" in text.lower():
            # Allowed only if it explicitly calls client-side checks non-security.
            assert re.search(r"client-side[^.]*UX only|never the security control|are UX only", text, re.IGNORECASE) or \
                   re.search(r"Client-side checks \(hidden buttons[^)]*\) are UX only", text), (
                f"{path.relative_to(REPO_ROOT)} mentions client-side authorization without "
                "marking it non-authoritative"
            )
    assert "smallest coherent change" in agents


# --------------------------------------------------------------------------
# scaffold behaviour
# --------------------------------------------------------------------------

def test_init_on_empty_repo_is_deterministic(tmp_path: Path) -> None:
    a, b = tmp_path / "a", tmp_path / "b"
    ra, rb = run_scaffold("init", a), run_scaffold("init", b)
    assert ra.returncode == 0 and rb.returncode == 0
    assert tree_snapshot(a) == tree_snapshot(b), "scaffold output must be deterministic"


def test_check_mode_produces_no_mutations(tmp_path: Path) -> None:
    target = make_fixture("empty", tmp_path)
    before = tree_snapshot(target)  # empty
    result = run_scaffold("check", target)
    assert result.returncode == 1  # pieces missing -> exit 1
    assert tree_snapshot(target) == before, "check mode must not mutate"


def test_adopt_preserves_user_content(tmp_path: Path) -> None:
    target = make_fixture("existing", tmp_path)
    result = run_scaffold("adopt", target)
    assert result.returncode == 0, result.stderr
    readme = (target / "README.md").read_text(encoding="utf-8")
    agents = (target / "AGENTS.md").read_text(encoding="utf-8")
    history = (target / "docs" / "HISTORY.md").read_text(encoding="utf-8")
    assert "My Existing App" in readme and "Careful words" in readme
    assert "House Rules" in agents and "legacy folder" in agents
    assert "Long story" in history
    # Framework docs landed beside preserved ones.
    assert (target / "docs" / "ARCHITECTURE.md").is_file()


def test_rerun_adoption_is_idempotent_no_duplicate_sections(tmp_path: Path) -> None:
    target = make_fixture("empty", tmp_path)
    first = run_scaffold("init", target)
    assert first.returncode == 0
    snap1 = tree_snapshot(target)
    second = run_scaffold("adopt", target)
    assert second.returncode == 0, second.stderr
    snap2 = tree_snapshot(target)
    assert snap1 == snap2, "re-adoption changed files; must be idempotent"
    agents = (target / "AGENTS.md").read_text(encoding="utf-8")
    assert agents.count("## Before changing code") == 1, "section duplication detected"


def test_adopt_never_overwrites_unmanaged_framework_named_files(tmp_path: Path) -> None:
    target = make_fixture("empty", tmp_path)
    assert run_scaffold("init", target).returncode == 0
    gitignore = target / ".gitignore"
    gitignore.write_text("# my precious ignores\n", encoding="utf-8")
    result = run_scaffold("adopt", target)
    assert result.returncode == 0
    assert "# my precious ignores" in gitignore.read_text(encoding="utf-8"), (
        "adopt silently overwrote an unmanaged file"
    )
    assert "conflicted" in result.stdout


def test_init_refuses_nonempty_target_without_force(tmp_path: Path) -> None:
    target = make_fixture("js", tmp_path)
    result = run_scaffold("init", target)
    assert result.returncode != 0
    forced = run_scaffold("init", target, "--force")
    assert forced.returncode == 0


def test_generated_verify_sh_matches_fixture_tooling(tmp_path: Path) -> None:
    js = make_fixture("js", tmp_path / "gen-js")
    backend = make_fixture("backend", tmp_path / "gen-backend")
    assert run_scaffold("adopt", js).returncode == 0
    assert run_scaffold("adopt", backend).returncode == 0
    js_verify = (js / "scripts" / "verify.sh").read_text(encoding="utf-8")
    backend_verify = (backend / "scripts" / "verify.sh").read_text(encoding="utf-8")
    assert "package.json" in js_verify  # node stages activate for JS fixture
    assert "pytest" in backend_verify   # python stages activate for backend fixture
    assert "package.json" in backend_verify  # generic detector stays intact


def test_generated_repos_record_framework_version(tmp_path: Path) -> None:
    target = make_fixture("empty", tmp_path)
    assert run_scaffold("init", target).returncode == 0
    stamp = (target / ".framework-version").read_text(encoding="utf-8").strip()
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert stamp == manifest["version"]


def test_project_notes_marker_survives_refresh(tmp_path: Path) -> None:
    """User additions under the project-notes marker survive managed refresh."""
    target = make_fixture("empty", tmp_path)
    assert run_scaffold("init", target).returncode == 0
    product = target / "docs" / "PRODUCT.md"
    original = product.read_text(encoding="utf-8")
    customized = original.replace(
        "<!-- ai-framework:project-notes -->",
        "<!-- ai-framework:project-notes -->\nOur north star is shipping weekly.",
    )
    product.write_text(customized, encoding="utf-8")
    result = run_scaffold("adopt", target)
    assert result.returncode == 0
    text = product.read_text(encoding="utf-8")
    assert "shipping weekly" in text, "user project notes were destroyed by refresh"


def test_env_example_has_placeholders_only(tmp_path: Path) -> None:
    env_example = (REPO_ROOT / ".env.example").read_text(encoding="utf-8")
    assert "change-me" in env_example or "PASSWORD" in env_example
    for line in env_example.splitlines():
        if "=" in line and not line.strip().startswith("#"):
            value = line.split("=", 1)[1].strip()
            placeholder_shaped = (
                value == ""
                or "TODO" in value
                or "change-me" in value
                or "PASSWORD" in value
                # boolean/enum defaults and loopback hosts are safe placeholders
                or value in ("true", "false", "local", "sync", "debug", "localhost")
                or value.isdigit()
                # loopback URLs of any scheme
                or bool(re.match(r"^[a-z][a-z0-9+.-]*://(localhost|127\.0\.0\.1)\b", value))
                # RFC 2606/6761 reserved example domains/IPs
                or bool(re.search(r"@?(example\.(com|org|net|invalid|test)|127\.0\.0\.1)([:/\s]|$)", value))
            )
            assert placeholder_shaped, f"suspicious concrete value in .env.example: {line}"
