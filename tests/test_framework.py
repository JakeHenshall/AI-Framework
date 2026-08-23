#!/usr/bin/env python3
"""Self-validation suite for the AI Framework itself (NOU-855, extended for the managed-region upgrader).

Run: pytest -q   (or scripts/verify.sh)

These tests keep the framework from rotting:

* every required file exists in canonical templates,
* managed/project regions are well-formed everywhere the installer expects,
* internal markdown links resolve,
* JSON/config parses; hook scripts are executable and syntax-clean,
* no real-looking secrets anywhere in templates,
* unknown facts are marked TODO: DEFINE instead of fabricated,
* reviewer subagents reference skills/files that actually exist,
* core instructions stay consistent across AGENTS.md / rules / skills,
* universal content is sourced canonically (single manifest),
* scaffold output is deterministic, preserving, and idempotent,
* **upgrade propagation**: a canonical template change between runs reaches
  already-installed repositories while project-region additions survive,
* `check` mode never mutates anything.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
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
# against staged diffs; it never stores credentials itself. The Cursor hook
# secret-check.sh does the same job for agent edits.
SECRET_SCAN_EXCLUDES = {".githooks/pre-commit", ".cursor/hooks/secret-check.sh"}

SECRET_PATTERNS = [
    r"AKIA[0-9A-Z]{16}",                      # AWS access key id
    r"ghp_[A-Za-z0-9]{36}",                   # GitHub PAT
    r"xox[baprs]-[A-Za-z0-9-]{10,}",          # Slack token
    r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",  # private keys
    r"sk-[A-Za-z0-9]{20,}",                   # OpenAI-style key
]

MANAGED_START = "<!-- ai-framework:managed:start -->"
MANAGED_END = "<!-- ai-framework:managed:end -->"
PROJECT_START = "<!-- ai-framework:project:start -->"
PROJECT_END = "<!-- ai-framework:project:end -->"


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
        (root / ".cursor" / "mcp.json").write_text(
            json.dumps({"mcpServers": {"real-server": {"command": "existing"}}}),
            encoding="utf-8",
        )
    return root


def manifest_data() -> dict:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# manifest / structure
# --------------------------------------------------------------------------

def test_manifest_is_valid_json() -> None:
    data = manifest_data()
    assert data["version"]
    assert isinstance(data["requiredPaths"], list)


def test_every_required_path_exists() -> None:
    data = manifest_data()
    missing = [
        rel for rel in data["requiredPaths"]
        if not (REPO_ROOT / rel).exists()
    ]
    assert missing == [], f"required paths missing from repository: {missing}"


def test_every_scaffold_include_has_a_canonical_template() -> None:
    data = manifest_data()
    missing = []
    for rel in data["scaffold"]["include"]:
        if not (REPO_ROOT / "templates" / rel).is_file() and not (REPO_ROOT / rel).is_file():
            missing.append(rel)
    assert missing == [], f"scaffold entries without canonical templates: {missing}"


def test_no_stale_v01_paths_in_manifest() -> None:
    """v0.1 locations must not creep back into the manifest."""
    raw = MANIFEST_PATH.read_text(encoding="utf-8")
    for stale in ('"skills/', '"agents/', '"mcp.example.json"',
                  '"coding-standards.mdc"', '"documentation.mdc"'):
        assert stale not in raw, f"stale v0.1 path entry in framework.json: {stale}"


def test_cursor_native_layout_is_correct() -> None:
    """Skills live where Cursor discovers them; subagents under .cursor/agents/."""
    skills = REPO_ROOT / ".agents" / "skills"
    expected_skills = {"security", "performance", "accessibility", "testing",
                       "architecture", "debugging"}
    actual = {d.name for d in skills.iterdir() if d.is_dir()}
    assert expected_skills <= actual, f"missing native skills: {expected_skills - actual}"
    agents = REPO_ROOT / ".cursor" / "agents"
    for name in ("reviewer.md", "security-reviewer.md", "architecture-reviewer.md",
                 "performance-reviewer.md", "accessibility-reviewer.md",
                 "test-reviewer.md"):
        assert (agents / name).is_file(), f"missing reviewer subagent: {name}"
    # No leftover v0.1 directories.
    assert not (REPO_ROOT / "skills").exists(), "stale top-level skills/ directory"
    assert not (REPO_ROOT / "agents").exists(), "stale top-level agents/ directory"


def test_manifest_and_scaffold_versions_match() -> None:
    data = manifest_data()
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
        rel = str(path.relative_to(REPO_ROOT))
        if any(rel == ex or rel.startswith(ex) for ex in SECRET_SCAN_EXCLUDES):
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


ALL_JSON_FILES = ["framework.json", ".cursor/hooks.json", ".cursor/mcp.example.json"]


@pytest.mark.parametrize("rel", ALL_JSON_FILES)
def test_json_files_parse(rel: str) -> None:
    text = (REPO_ROOT / rel).read_text(encoding="utf-8")
    # hooks.json carries // comment lines for humans; strip them before parsing.
    stripped = re.sub(r"^\s*//.*$", "", text, flags=re.MULTILINE)
    json.loads(stripped)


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


def test_git_hooks_are_valid_bash_and_executable() -> None:
    for name in ("pre-commit", "pre-push"):
        script = REPO_ROOT / ".githooks" / name
        assert script.is_file()
        result = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
        assert result.returncode == 0, f"{name} has bash syntax errors: {result.stderr}"
        assert os.access(script, os.X_OK), f"{name} is not executable"


def test_cursor_hook_scripts_are_executable_bash() -> None:
    hooks_dir = REPO_ROOT / ".cursor" / "hooks"
    scripts = list(hooks_dir.glob("*.sh"))
    assert scripts, "no Cursor hook scripts found"
    for script in scripts:
        result = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
        assert result.returncode == 0, f"{script.name}: bash syntax error: {result.stderr}"
        mode = script.stat().st_mode
        assert mode & stat.S_IXUSR, f"{script.name} is not executable"
    # Every script referenced by hooks.json must exist on disk.
    cfg = json.loads((REPO_ROOT / ".cursor" / "hooks.json").read_text(encoding="utf-8"))
    referenced = []
    for definitions in cfg.get("hooks", {}).values():
        for definition in definitions:
            cmd = definition.get("command", "")
            if cmd.endswith(".sh") and not cmd.startswith(("~", "/")):
                referenced.append(cmd)
    for cmd in referenced:
        assert (REPO_ROOT / cmd).is_file(), f"hooks.json references missing script: {cmd}"


def test_dangerous_command_guard_behaves(tmp_path: Path) -> None:
    """The beforeShellExecution guard flags catastrophic commands, allows normal ones."""
    guard = REPO_ROOT / ".cursor" / "hooks" / "verify-dangerous-command.sh"

    def decide(command: str) -> dict | None:
        proc = subprocess.run(
            [str(guard)], input=json.dumps({"command": command}),
            capture_output=True, text=True, timeout=15,
        )
        out = proc.stdout.strip()
        return json.loads(out) if out else None

    flagged = ["rm -rf /", "sudo rm -rf /", "git reset --hard origin/main",
               "git clean -fdx", "shutdown -h now"]
    allowed = ["npm test", "git push origin main", "rm -rf node_modules"]
    for command in flagged:
        decision = decide(command)
        assert decision is not None, f"guard failed to flag: {command}"
        assert decision.get("permission") in ("deny", "ask"), (
            f"weak decision for {command}: {decision}"
        )
    for command in allowed:
        assert decide(command) is None, f"guard over-blocked benign command: {command}"


def test_secret_check_hook_detects_secrets(tmp_path: Path) -> None:
    """The afterFileEdit secret scan flags credential-shaped content."""
    hook = REPO_ROOT / ".cursor" / "hooks" / "secret-check.sh"
    target = tmp_path / "leak.md"
    target.write_text("token: ghp_" + "a" * 36 + "\n", encoding="utf-8")
    payload = json.dumps({"file_path": str(target), "edits": []})
    proc = subprocess.run([str(hook)], input=payload, capture_output=True, text=True, timeout=15)
    assert "GitHub token" in proc.stdout or "credential" in proc.stdout, (
        f"secret-check did not flag a planted GitHub token: {proc.stdout!r}"
    )
    clean = tmp_path / "clean.md"
    clean.write_text("nothing to see here\n", encoding="utf-8")
    payload = json.dumps({"file_path": str(clean), "edits": []})
    proc = subprocess.run([str(hook)], input=payload, capture_output=True, text=True, timeout=15)
    assert proc.stdout.strip() == "", "secret-check flagged a clean file"


# --------------------------------------------------------------------------
# managed/project regions
# --------------------------------------------------------------------------

def region_files_from_manifest() -> list[str]:
    """Scaffold entries that must be region-formatted (markdown-ish content).

    README.md is exempt: it is ONCE_ONLY by design (generated repos fill it
    with real project facts immediately), so the installer never refreshes it.
    """
    data = manifest_data()
    suffixes = (".md", ".mdc")
    return [
        rel for rel in data["scaffold"]["include"]
        if rel.endswith(suffixes) and rel not in ("README.md", ".cursor/mcp.example.json")
    ]


@pytest.mark.parametrize("rel", region_files_from_manifest())
def test_canonical_files_carry_wellformed_regions(rel: str) -> None:
    """Every canonical md/mcd file has a complete managed region.

    This is the invariant that makes upgrade propagation possible: without a
    managed region the installer cannot refresh canonical content safely.
    """
    text = (REPO_ROOT / rel).read_text(encoding="utf-8")
    assert MANAGED_START in text, f"{rel}: missing {MANAGED_START}"
    start = text.index(MANAGED_START)
    end = text.find(MANAGED_END, start)
    assert end != -1, f"{rel}: unterminated managed region"
    body = text[start + len(MANAGED_START):end]
    assert body.strip(), f"{rel}: managed region is empty"
    # No legacy single-line marker anywhere anymore.
    assert not re.search(r"<!--\s*ai-framework:managed\s+file=", text), (
        f"{rel}: still uses the v0.1 single-line managed marker"
    )


def test_frontmatter_outside_managed_region_for_cursor_files() -> None:
    """Cursor parses YAML frontmatter; it must survive outside the managed region.

    Skills need `name`/`description`; subagents need frontmatter too. If the
    installer ever rewrote the whole file, customisations to frontmatter would
    be lost and Cursor discovery would depend on our byte-exact template.
    """
    fm_re = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
    for skill in sorted((REPO_ROOT / ".agents" / "skills").glob("*/SKILL.md")):
        text = skill.read_text(encoding="utf-8")
        m = fm_re.match(text)
        assert m, f"{skill.relative_to(REPO_ROOT)}: missing YAML frontmatter"
        block = m.group(1)
        assert re.search(r"^name:\s*\S", block, re.MULTILINE), (
            f"{skill}: frontmatter lacks name:"
        )
        assert re.search(r"^description:\s*\S", block, re.MULTILINE), (
            f"{skill}: frontmatter lacks description:"
        )
        ms = text.index(MANAGED_START)
        assert ms > m.end(), (
            f"{skill}: frontmatter must precede the managed region so the "
            "installer's surgical refresh can never touch it"
        )
    for agent in sorted((REPO_ROOT / ".cursor" / "agents").glob("*.md")):
        text = agent.read_text(encoding="utf-8")
        m = fm_re.match(text)
        assert m, f"{agent.relative_to(REPO_ROOT)}: missing YAML frontmatter"
        ms = text.index(MANAGED_START)
        assert ms > m.end(), f"{agent}: frontmatter must precede the managed region"


# --------------------------------------------------------------------------
# reference consistency
# --------------------------------------------------------------------------

def test_reviewer_subagents_reference_existing_skills() -> None:
    agents_dir = REPO_ROOT / ".cursor" / "agents"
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
        refs = set(re.findall(
            r"(AGENTS\.md|\.agents/skills/[A-Za-z]+/SKILL\.md|docs/[A-Z]+\.md)",
            text,
        ))
        for ref in refs:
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
    ("AGENTS.md", r"[Ii]mplementation reality"),
    ("AGENTS.md", r"[Ii]ntended contract"),
    (".cursor/rules/core.mdc", r"[Ii]mplementation reality"),
    (".cursor/rules/security.mdc", r"authorization server-side"),
    (".cursor/rules/database.mdc", r"[Nn]ever fabricate tables"),
    ("docs/TESTING.md", r"fails before the fix"),
    (".agents/skills/debugging/SKILL.md", r"[Rr]eproduce"),
    (".agents/skills/debugging/SKILL.md", r"hypothes\w+"),
    (".agents/skills/debugging/SKILL.md", r"root cause"),
    (".agents/skills/testing/SKILL.md", r"fails before the fix"),
    (".cursor/agents/reviewer.md", r"[Ee]vidence"),
    (".cursor/agents/security-reviewer.md", r"\.agents/skills/security/SKILL\.md"),
    (".ai/HANDOFF.md", r"[Nn]ever record a test as passed"),
    ("docs/decisions/000-template.md", r"Alternatives considered"),
]


@pytest.mark.parametrize("rel,pattern", EVERGREEN_ASSERTIONS)
def test_evergreen_rules_present(rel: str, pattern: str) -> None:
    text = (REPO_ROOT / rel).read_text(encoding="utf-8")
    assert re.search(pattern, text), f"{rel} lost evergreen rule matching {pattern!r}"


def test_absolute_rules_are_actually_universal() -> None:
    """Rules stated as absolutes must hold across all stacks (review finding 4).

    'Never log personal data' and 'versions pinned' break legitimately in some
    ecosystems; the framework states these more carefully instead.
    """
    security = (REPO_ROOT / ".agents" / "skills/security/SKILL.md").read_text(encoding="utf-8")
    assert not re.search(r"versions pinned\b", security), (
        "security skill still demands pinned versions verbatim"
    )
    assert "reproducibility strategy" in security
    observability = (REPO_ROOT / "docs/OBSERVABILITY.md").read_text(encoding="utf-8")
    assert re.search(r"[Nn]ever, no exception|secrets.*never", observability), (
        "OBSERVABILITY should keep an absolute ban on secrets in logs"
    )
    debugging = (REPO_ROOT / ".agents" / "skills/debugging/SKILL.md").read_text(encoding="utf-8")
    assert "should include a regression test" in debugging, (
        "debugging skill should phrase regression coverage as SHOULD with an escape hatch"
    )
    assert "not reasonably possible" in debugging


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
    assert ra.returncode == 0 and rb.returncode == 0, (ra.stderr, rb.stderr)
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
    assert first.returncode == 0, first.stderr
    snap1 = tree_snapshot(target)
    second = run_scaffold("adopt", target)
    assert second.returncode == 0, second.stderr
    snap2 = tree_snapshot(target)
    assert snap1 == snap2, "re-adoption changed files; must be idempotent"
    agents = (target / "AGENTS.md").read_text(encoding="utf-8")
    assert agents.count("## Before changing code") == 1, "section duplication detected"
    assert agents.count(MANAGED_START) == 1, "duplicate managed regions detected"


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
    manifest = manifest_data()
    assert stamp == manifest["version"]


# --- regression tests for the upgrade-propagation fix -------------

def test_upgrade_propagates_template_changes_and_keeps_project_region(tmp_path: Path) -> None:
    """Canonical change between runs MUST reach installed repos (review finding 2).

    Reproduces the original bug: with v0.1's compare-before-the-marker logic,
    a framework-side rule update was reported as 'unchanged' because the intro
    above the marker had not moved. The managed-region comparison must detect
    changes INSIDE the canonical body regardless of anything around it.
    """
    target = make_fixture("empty", tmp_path)
    assert run_scaffold("init", target).returncode == 0

    # The project customises inside its project region.
    product = target / "docs" / "PRODUCT.md"
    text = product.read_text(encoding="utf-8")
    assert PROJECT_START in text, "PRODUCT.md should carry a project region"
    customised = text.replace(
        PROJECT_START,
        PROJECT_START + "\nOur north star is shipping weekly.",
        1,
    )
    product.write_text(customised, encoding="utf-8")

    # A project-specific addition above the managed region must also survive.
    agents_md = target / "AGENTS.md"
    agents_text = agents_md.read_text(encoding="utf-8")
    amended_intro = agents_text.replace(
        MANAGED_START,
        "## House amendment\n\nNever deploy on Fridays.\n\n" + MANAGED_START,
        1,
    )
    agents_md.write_text(amended_intro, encoding="utf-8")

    # The framework ships a new canonical rule (simulated newer release):
    # edit the SOURCE template in this checkout, run adopt, then restore.
    source = REPO_ROOT / "docs" / "PRODUCT.md"
    original_source = source.read_text(encoding="utf-8")
    try:
        updated = original_source.replace(
            MANAGED_END,
            "- New canonical rule from the framework release.\n" + MANAGED_END,
            1,
        )
        assert updated != original_source
        source.write_text(updated, encoding="utf-8")

        result = run_scaffold("adopt", target)
        assert result.returncode == 0, result.stderr
    finally:
        source.write_text(original_source, encoding="utf-8")

    refreshed = product.read_text(encoding="utf-8")
    assert "New canonical rule from the framework release." in refreshed, (
        "framework update did NOT propagate into an installed repo — "
        "the upgrade-propagation bug is back"
    )
    assert "shipping weekly" in refreshed, "project region destroyed by refresh"

    kept = agents_md.read_text(encoding="utf-8")
    assert "House amendment" in kept and "Never deploy on Fridays." in kept, (
        "user introduction above the managed region was destroyed by refresh"
    )
    assert "## Before changing code" in kept, "canonical body vanished"


def test_legacy_v01_marker_file_is_migrated_with_regions(tmp_path: Path) -> None:
    """A v0.1-era file (single-line managed marker) migrates to region format."""
    target = make_fixture("empty", tmp_path)
    docs = target / "docs"
    docs.mkdir(parents=True)
    legacy = (
        docs / "LEGACY.md"
    )
    legacy.write_text(
        "# Legacy page\n\nIntro words worth keeping.\n\n"
        "<!-- ai-framework:managed file=\"docs/LEGACY.md\" version=\"1\" -->\n"
        "# Old canonical body\n\nStale rules.\n\n"
        "<!-- ai-framework:project-notes -->\nMy precious notes.\n",
        encoding="utf-8",
    )
    # LEGACY.md is not in the manifest, so exercise the migration helper via
    # adopt on AGENTS.md instead: overwrite the target AGENTS.md with a legacy-
    # shaped variant, then adopt and confirm migration.
    legacy_agents = (
        "# House AGENTS\n\nCustom intro.\n\n"
        "<!-- ai-framework:managed file=\"AGENTS.md\" version=\"1\" -->\n"
        "Old canonical content.\n\n"
        "<!-- ai-framework:project-notes -->\nKeep my notes.\n"
    )
    (target / "AGENTS.md").write_text(legacy_agents, encoding="utf-8")
    result = run_scaffold("adopt", target)
    assert result.returncode == 0, result.stderr
    migrated = (target / "AGENTS.md").read_text(encoding="utf-8")
    assert MANAGED_START in migrated and MANAGED_END in migrated, (
        "legacy file was not migrated to region format"
    )
    assert "Custom intro." in migrated, "introduction lost during legacy migration"
    assert "Keep my notes." in migrated, "project notes lost during legacy migration"
    assert "Before changing code" in migrated, "new canonical body absent after migration"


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
                or "***" in value
                # boolean/enum defaults and loopback hosts are safe placeholders
                or value in ("true", "false", "local", "sync", "debug", "localhost")
                or value.isdigit()
                # loopback URLs of any scheme
                or bool(re.match(r"^[a-z][a-z0-9+.-]*://(localhost|127\.0\.0\.1)\b", value))
                # RFC 2606/6761 reserved example domains/IPs
                or bool(re.search(r"@?(example\.(com|org|net|invalid|test)|127\.0\.0\.1)([:/\s]|$)", value))
            )
            assert placeholder_shaped, f"suspicious concrete value in .env.example: {line}"
