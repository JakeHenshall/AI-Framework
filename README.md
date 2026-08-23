# AI Framework

A reusable, technology-agnostic starter framework that can be dropped into any new or existing repository to give human developers and AI coding agents a consistent operating system: behavioural rules, source-of-truth documentation, native Cursor agent skills, reviewer subagents, enforcement hooks, working memory and a single verification entry point.

Every file ships with useful evergreen defaults that are safe across essentially all software projects. Unknown project-specific facts are marked `TODO: DEFINE` — never invented.

## What's in the box

| Path | Purpose |
| --- | --- |
| `AGENTS.md` | The constitution every agent/human follows |
| `docs/` | Source-of-truth documentation stubs (+ ADRs in `docs/decisions/`) |
| `.agents/skills/` | Native Cursor agent skills: security, performance, accessibility, architecture, testing, debugging |
| `.cursor/agents/` | Cursor subagents for independent review work |
| `.cursor/rules/` | Cursor rules enforcing the same core rules |
| `.cursor/hooks.json` + `.cursor/hooks/` | Agent hooks: dangerous-command blocking, secret checks, post-edit checks |
| `.githooks/` | Git hooks (opt-in via `core.hooksPath`) — pre-commit secret scan, pre-push verification |
| `.cursor/mcp.example.json` | Example-only MCP configuration shape |
| `tasks/`, `.ai/` | Task specs and disposable agent working memory |
| `scripts/scaffold.py` | Installer: `init` / `adopt` / `check` with managed-region refresh |
| `scripts/verify.sh` | Single verification entry point |
| `tests/` | Self-validation suite keeping the framework itself honest |

## Using this framework in another repository

```bash
# New (empty) repository:
python3 /path/to/AI-Framework/scripts/scaffold.py init /path/to/new-repo

# Existing repository (never overwrites your files):
python3 /path/to/AI-Framework/scripts/scaffold.py adopt /path/to/existing-repo

# Report only — changes nothing:
python3 /path/to/AI-Framework/scripts/scaffold.py check /path/to/target
```

The installer detects stack signals, preserves all user-owned content, records its version in `.framework-version`, and is safe to re-run. Canonical content lives inside `<!-- ai-framework:managed:start/end -->` regions; project additions live inside `<!-- ai-framework:project:start/end -->` regions. Re-running after a framework upgrade surgically replaces only the managed region — your project additions survive. Generated repos get a tailored `README.md` from `templates/README.md`.

## This repository itself

This repo is a Python-managed template project.

### Prerequisites

- Bash (macOS/Linux shell)
- Python 3.10+
- pytest (for self-validation)

### Setup & local development

```bash
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'   # or simply: .venv/bin/pip install pytest
```

### Verification & tests

```bash
scripts/verify.sh              # lint -> types -> tests (runs what exists; fails loudly)
.venv/bin/python -m pytest     # full self-validation suite directly
```

### Deployment

Not applicable — this repository produces files, not services. Generated repositories document their own deployment story in their `docs/DEPLOYMENT.md`.

---

## Working with AI agents

Before substantial work, an agent should:

1. Read `AGENTS.md`.
2. Read relevant `/docs` files.
3. Read the current task specification (`/tasks`) where present.
4. Inspect existing code/patterns before implementing.
5. Use relevant specialist skills/reviewer subagents for higher-risk changes.
6. Run the repository verification command before declaring completion.

## Source-of-truth model

There are two different kinds of statement in a repository:

**Implementation reality** — what exists right now:
- running code
- database schema and migrations as applied
- infrastructure and configuration as deployed

**Intended contract** — what should exist:
- accepted requirements
- accepted ADRs (`docs/decisions/`)
- documented API/data/auth/security contracts in `/docs`
- the currently accepted task spec (`/tasks`)

Working precedence *within* each category (for resolving ambiguity about what is documented or what is deployed): ADRs outrank general docs; accepted task specs outrank stale notes; `.ai/` working context is explicitly disposable; agent assumptions are lowest — verify before trusting.

When implementation reality conflicts with an intended contract, **do not automatically resolve the conflict in favour of either**. Surface it, then determine whether:

- **A. the implementation is wrong** — fix the code towards the contract;
- **B. the documentation is stale** — update the docs to match deliberate behaviour;
- **C. the requirement changed** — propose the contract change (ADR/task) before implementing;
- **D. the discrepancy is intentional and documented** — cite where.

A bug does not become policy by existing; security discrepancies are treated under the stricter interpretation until a human decides. `AGENTS.md` carries the operational version of this rule.

## Standard implementation workflow

Understand → inspect → read docs → define task → implement smallest coherent change → tests → verify → diff review → specialist review where applicable → remediate → update docs/ADR → handoff.

## Multi-model review default

The primary model owns implementation; secondary models challenge and review the diff using the subagents in `.cursor/agents/`. They report evidence-first findings — they do not silently mutate the code.

Trigger a specialist review when the diff touches:

| Reviewer subagent | Trigger |
| --- | --- |
| Security | auth, authorization, payments, uploads, webhooks, secrets, admin/privileged operations, tenant isolation, user-controlled URLs/process execution |
| Architecture | new services/boundaries/data ownership/dependencies, material contract changes |
| Performance | changed query patterns, high-volume loops, large payloads, background processing, hot paths |
| Accessibility | user-facing UI/interaction changes |
| Testing | non-trivial features and bug fixes |

General review applies to every change (`.cursor/agents/reviewer.md`).

## Enforcement layers

Instructions tell agents how to behave; hooks make violations loud or impossible:

1. **`.cursor/rules/`** — always-on rules injected into every Cursor conversation.
2. **`.cursor/hooks.json`** — active agent hooks: blocks destructive shell commands before they run (`beforeShellExecution`), scans edited files for secrets (`afterFileEdit`). Keep hook scripts fast, quiet on success, and fail-closed only for genuinely dangerous operations.
3. **`.githooks/`** — opt-in git hooks (`git config core.hooksPath .githooks`): pre-commit secret-pattern scan, pre-push full verification.
4. **Self-validation tests** — `tests/test_framework.py` keeps this framework itself honest.

## Context-efficiency rule

Instructions are never duplicated across files:

- `AGENTS.md` owns global behaviour.
- `/docs` owns permanent facts and contracts.
- `.agents/skills/` owns specialist procedure (native Cursor skills).
- `.cursor/agents/` owns reviewer roles and output format (Cursor subagents).
- `.cursor/rules` + `.cursor/hooks.json` own Cursor-specific enforcement (pointers and gates, not copies).
- `.ai/` owns current state.

If you find the same rule fully written in two places, one of them should become a link.
