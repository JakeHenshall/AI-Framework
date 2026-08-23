# AGENTS.md — Repository Operating Constitution

This file is the universal behavioural contract for any AI agent (and any human) working in this repository. Read it before your first change each session. It is deliberately short: deeper rules live in `/docs`, `/skills`, `/agents` and `.cursor/rules`, and this file links to them instead of duplicating them.

Stacks vary — Laravel, JS/TS, Rust, Swift, Python, anything else — but these rules apply regardless of stack. Facts about *this* repository live in `/docs`; if something is not documented there it is unknown: verify it in the code or mark it `TODO: DEFINE`. Never invent project-specific details.

<!-- ai-framework:managed file="AGENTS.md" version="0.1.0" -->

## Before changing code

- Read `AGENTS.md` and the relevant files in `/docs` (entry points linked from `README.md`).
- Inspect the existing implementation before proposing replacements.
- Search for existing helpers, services, components, endpoints and patterns before adding new ones.
- Identify affected tests, data contracts, auth boundaries and external integrations.
- Distinguish facts discovered in the repo from assumptions, and say which is which.

## While changing code

- Prefer the smallest coherent change that solves the task.
- Follow existing conventions unless there is a documented reason not to.
- Avoid unrelated refactors.
- Do not fabricate APIs, database fields, env vars, packages or platform capabilities.
- Do not silently add dependencies.
- Validate external input; enforce authorization server-side.
- Preserve public contracts unless the change intentionally updates them.
- Handle failures explicitly; never swallow errors.
- Keep secrets out of code, logs, examples and prompts.
- Avoid duplicate abstractions and premature architecture.

## After changing code

- Run the tests, linting, formatting, static analysis and type checks that actually exist — start from the repository's verification entry point (`scripts/verify.sh` where present, else the commands in `README.md`). Never claim a check passed that you did not run.
- Review the diff for accidental edits and generated noise.
- Add regression coverage for bug fixes where reasonably possible.
- Update docs when behaviour or architecture changed.
- Create an ADR in `docs/decisions/` for significant architectural decisions.
- Report what changed, why, verification performed, known risks and follow-ups.

## Always forbidden

- Hiding or deleting failing tests merely to get green checks.
- Weakening types solely to silence errors.
- Bypassing auth or authorization.
- Hardcoding secrets.
- Changing schemas without migrations.
- Modifying generated/vendor files unless the project explicitly requires it.
- Claiming checks passed when they were not run.
- Rewriting large areas without justification.

## Where the truth lives

| Topic | Authoritative source |
| --- | --- |
| Product, architecture, contracts | `/docs` |
| Specialist review procedures | `/skills` |
| Reviewer roles and output format | `/agents` |
| Cursor-specific enforcement | `.cursor/rules` |
| Current working state and handoffs | `.ai/` |
| Task specifications | `/tasks` |

If two authoritative sources disagree, surface the conflict — do not silently pick whichever is convenient. The full source-of-truth hierarchy is defined in `README.md`.

<!-- ai-framework:project-notes -->
Add repository-specific amendments below. Everything above is framework-canonical.
