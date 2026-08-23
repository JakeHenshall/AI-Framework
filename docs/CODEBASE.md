<!-- ai-framework:managed:start -->
# Codebase

> A map of this repository: where things live and the conventions a newcomer must follow to feel at home. Describes what **is**, verified against the tree — not what should be.

## Layout

<!-- Regenerate this table whenever top-level structure changes. -->

| Path | Purpose |
| --- | --- |
| `AGENTS.md` | Behavioural contract for AI agents and humans |
| `docs/` | Source-of-truth documentation (this folder) |
| `docs/decisions/` | Architecture Decision Records |
| `.agents/skills/` | Specialist review procedures (native Cursor agent skills) |
| `.cursor/agents/` | Reviewer subagents for secondary models |
| `.cursor/rules/`, `.cursor/hooks.json` | Cursor-specific rule enforcement and agent hooks |
| `.ai/` | Disposable working context for agents |
| `tasks/` | Task specifications |
| `scripts/` | Operational scripts (verification, scaffolding) |
| TODO: DEFINE | Application source code location(s) |

## Languages and runtimes

| Language | Version | Where used |
| --- | --- | --- |
| TODO: DEFINE | | |

## Conventions

- Formatting and linting are enforced by the project toolchain; run the repository verification command rather than hand-formatting.
- Names should be clear enough to reduce the need for comments; comments explain *why*, constraints or non-obvious behaviour — never restate code.
- Prefer existing helpers and patterns in this repo over introducing new ones.
- Generated/vendor files are never edited by hand unless the project explicitly requires it.

## Where to make common changes

| Task | Start here |
| --- | --- |
| Add an endpoint/route | TODO: DEFINE |
| Change data model | Migrations first — see [DATABASE.md](DATABASE.md) |
| Add a dependency | Only when existing platform/library functionality is inadequate; document why in the PR |
- Fix a bug | Evidence-first process in [../.agents/skills/debugging/SKILL.md](../.agents/skills/debugging/SKILL.md) |

## Related

- Architecture overview: [ARCHITECTURE.md](ARCHITECTURE.md)
- Testing how-to: [TESTING.md](TESTING.md)
- Local environment setup: [ENVIRONMENTS.md](ENVIRONMENTS.md)
<!-- ai-framework:managed:end -->

<!-- ai-framework:project:start -->
Add project-specific codebase notes below. Everything above is framework-canonical.
<!-- ai-framework:project:end -->
