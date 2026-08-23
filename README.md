# AI Framework

A reusable, technology-agnostic starter framework that can be dropped into any new or existing repository to give human developers and AI coding agents a consistent operating system: behavioural rules, source-of-truth documentation, specialist review skills, reviewer agents, working memory and a single verification entry point.

Every file ships with useful evergreen defaults that are safe across essentially all software projects. Unknown project-specific facts are marked `TODO: DEFINE` — never invented.

## What's in the box

| Path | Purpose |
| --- | --- |
| `AGENTS.md` | The constitution every agent/human follows |
| `docs/` | Source-of-truth documentation stubs (+ ADRs in `docs/decisions/`) |
| `skills/` | Specialist procedures: security, performance, accessibility, architecture, testing, debugging |
| `agents/` | Reviewer prompts for secondary models |
| `.cursor/rules/` | Cursor-specific enforcement of the same core rules |
| `tasks/`, `.ai/` | Task specs and disposable agent working memory |
| `scripts/scaffold.py` | Installer: `init` / `adopt` / `check` |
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

The installer detects stack signals, preserves all user-owned content, records its version in `.framework-version`, and is safe to re-run. Generated repos get a tailored `README.md` from `templates/README.md`.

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
5. Use relevant specialist skills/reviewers for higher-risk changes.
6. Run the repository verification command before declaring completion.

## Source-of-truth hierarchy

When sources disagree, higher wins — but surface the conflict rather than silently choosing whichever is convenient:

1. **Running code + database schema/migrations**
2. **Accepted ADRs** (`docs/decisions/`)
3. **`/docs`** architecture and contracts
4. **`AGENTS.md`**
5. **Current task spec** (`/tasks`)
6. **`.ai/` working context** — explicitly disposable
7. **Agent assumptions** — lowest; verify before trusting

## Standard implementation workflow

Understand → inspect → read docs → define task → implement smallest coherent change → tests → verify → diff review → specialist review where applicable → remediate → update docs/ADR → handoff.

## Multi-model review default

The primary model owns implementation; secondary models challenge and review the diff using the prompts in `/agents`. They report evidence-first findings — they do not silently mutate the code.

Trigger a specialist review when the diff touches:

| Reviewer | Trigger |
| --- | --- |
| Security | auth, authorization, payments, uploads, webhooks, secrets, admin/privileged operations, tenant isolation, user-controlled URLs/process execution |
| Architecture | new services/boundaries/data ownership/dependencies, material contract changes |
| Performance | changed query patterns, high-volume loops, large payloads, background processing, hot paths |
| Accessibility | user-facing UI/interaction changes |
| Testing | non-trivial features and bug fixes |

General review applies to every change (`agents/reviewer.md`).

## Context-efficiency rule

Instructions are never duplicated across files:

- `AGENTS.md` owns global behaviour.
- `/docs` owns permanent facts and contracts.
- `/skills` owns specialist procedure.
- `/agents` owns reviewer roles and output format.
- `.cursor/rules` owns Cursor-specific enforcement (pointers, not copies).
- `.ai/` owns current state.

If you find the same rule fully written in two places, one of them should become a link.
