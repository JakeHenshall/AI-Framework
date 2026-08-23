# Handoff

> Fill this in at the end of a session so the next agent (or future you) can continue without archaeology. One handoff per work session; replace rather than append forever.

## Task

Post-review hardening of the framework towards the v1.0.0 starter (review feedback: Cursor-native placement, upgrade-propagation bug, source-of-truth model, over-absolute rules, native hooks, MCP location).

## What changed

- **Cursor-native layout**: skills moved to `.agents/skills/<name>/SKILL.md` with `name`/`description` YAML frontmatter (outside the managed region); reviewers to `.cursor/agents/*.md` with frontmatter; MCP example to `.cursor/mcp.example.json`; rules consolidated into five `.mdc` files (`core`, `architecture`, `database`, `security`, `testing`) — the old `coding-standards.mdc`/`documentation.mdc` are gone.
- **Managed regions everywhere**: every canonical md/mdc file now carries `<!-- ai-framework:managed:start/end -->` plus a `<!-- ai-framework:project:start/end -->` region. scaffold.py v1.0 compares and replaces ONLY the managed body — fixing the bug where post-marker canonical updates were reported "unchanged" and never propagated.
- **Source-of-truth model replaced** (AGENTS.md + README + core.mdc): "running code wins" hierarchy is gone; now *implementation reality* vs *intended contract*, with four explicit discrepancy outcomes (implementation wrong / docs stale / requirement changed / intentional) and a stricter-until-human-decides rule for security.
- **Absolute rules softened**: regression coverage is SHOULD + documented escape hatch (debugging skill, testing skill, docs/TESTING.md, AGENTS.md); "never log personal data" → secrets never / personal data minimised with documented operational need (OBSERVABILITY.md); "versions pinned" → ecosystem reproducibility strategy (security skill).
- **Native Cursor hooks**: `.cursor/hooks.json` wiring `beforeShellExecution` (destructive-command guard → `ask`), `afterFileEdit` (bash/py syntax nudge + secret-shape scan), `subagentStop` (appends review outcomes to `.ai/REVIEW_LOG.md`). Fail-open, dependency-light, verified against cursor.com/docs/hooks payloads.
- **framework.json v1.0.0**: paths updated, hooks registered; pyproject bumped to match.

## Files changed

See `git status` — ~40 files across `.agents/skills/`, `.cursor/{agents,rules,hooks}`, all of `docs/`, `AGENTS.md`, `README.md`, `scripts/scaffold.py`, `tests/test_framework.py`, `framework.json`, `pyproject.toml`.

## Decisions made

Choices made this session and their rationale (link an ADR if one exists):

- Frontmatter lives OUTSIDE managed regions so installer refreshes can never break Cursor's parsing of it.
- README.md stays ONCE_ONLY (no managed region): generated repos rewrite it immediately with real facts.
- Hook guards are deliberately narrow (`rm -rf /`-class, forced `git clean`, disk writes) and return `ask` not `deny`: starter hooks must not block legitimate work; policy belongs per-project.
- Empty project regions ship in rules files; skills/reviewers have none (their whole body is canonical).

## Tests/checks run — exact result

| Command | Result |
| --- | --- |
| `.venv/bin/python -m pytest tests/` | 117 passed |
| hand smoke: init → customise → simulated release adopt | canonical change propagated; intro/project-region additions survived |
| rerun idempotence after customisation (unchanged source) | byte-identical, zero churn |
| hook scripts: bash -n + behavioural probes (flagged vs allowed commands, secret detection) | pass |

**Never record a test as passed unless it was actually run in this session.** Separate clearly:

- Complete: everything above.
- Incomplete: none.
- Unverified: real-Cursor discovery of skills/subagents/hooks (needs Cursor itself; schema verified against official docs only).

## Remaining concerns / known failures

Preserve unresolved risks and assumptions for the next agent:

- Legacy migration path (`ai-framework:managed file=` single-line marker) is tested via fixture but no real v0.1 install exists yet in the wild to exercise it.
- `subagent-stop.sh` writes only when `CURSOR_PROJECT_DIR` is set by Cursor; standalone runs fall back to cwd.

## Documentation updated

- README (layout table, enforcement layers incl. hooks, MCP location), AGENTS.md, docs/CODEBASE/AUTH/SECURITY/INTEGRATIONS/TESTING/OBSERVABILITY, templates/README.md.

## Recommended next action

The single most useful thing the next session should do first:

Open the repo in Cursor and confirm the six skills appear under Agent Skills, the six subagents are offered, and hooks fire (Hooks tab shows executions).
