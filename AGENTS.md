# AGENTS.md — Repository Operating Constitution

This file is the universal behavioural contract for any AI agent (and any human) working in this repository. Read it before your first change each session. It is deliberately short: deeper rules live in `/docs`, specialist procedures in `.agents/skills/`, reviewer subagents in `.cursor/agents/`, and Cursor-specific enforcement in `.cursor/rules/` and `.cursor/hooks.json`. This file links to them instead of duplicating them.

Stacks vary — Laravel, JS/TS, Rust, Swift, Python, anything else — but these rules apply regardless of stack. Facts about *this* repository live in `/docs`; if something is not documented there it is unknown: verify it in the code or mark it `TODO: DEFINE`. Never invent project-specific details.

<!-- ai-framework:managed:start -->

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
- Every bug fix should include a regression test that fails before the fix and passes afterwards. Where automated regression coverage is genuinely not reasonably possible, document why, how the fix was verified, and what residual regression risk remains.
- Update docs when behaviour or architecture changed.
- Create an ADR in `docs/decisions/` for significant architectural decisions.
- Report what changed, why, verification performed, known risks and follow-ups.

## When implementation reality and intended contracts disagree

Two different kinds of statement live in this repository:

- **Implementation reality** — what exists right now: running code, database schema, infrastructure. It can be observed, but observation does not make it *correct*.
- **Intended contract** — what *should* exist: accepted requirements, accepted ADRs, documented API/data/auth/security contracts in `/docs`, and the currently accepted task specification.

If implementation reality conflicts with an intended contract, **do not automatically resolve the conflict in favour of either side**. Surface the discrepancy, then determine which of these holds:

1. **A. The implementation is wrong** — fix the code (with tests) to satisfy the contract.
2. **B. The documentation is stale** — update the docs to match deliberate, already-accepted behaviour.
3. **C. The requirement changed** — propose the contract change through an ADR or task update before implementing it.
4. **D. The discrepancy is intentional and documented** — cite where it is documented; change nothing.

A bug in the code does not become policy by existing. Conversely, do not "fix" code towards a contract without checking whether the contract itself was superseded. For security and authorization discrepancies specifically: treat the stricter interpretation as binding until a human decides, and raise the discrepancy prominently rather than quietly picking a side.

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
| Specialist review procedures | `.agents/skills/` |
| Reviewer subagents and output format | `.cursor/agents/` |
| Cursor rules / hooks / subagent enforcement | `.cursor/` |
| Current working state and handoffs | `.ai/` |
| Task specifications | `/tasks` |

If two authoritative sources disagree, surface the conflict and follow *When implementation reality and intended contracts disagree* above — do not silently pick whichever is convenient. The full source-of-truth model is defined in `README.md`.

<!-- ai-framework:managed:end -->

<!-- ai-framework:project:start -->
Add repository-specific amendments below. Everything above is framework-canonical.
<!-- ai-framework:project:end -->
