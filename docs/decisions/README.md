<!-- ai-framework:managed:start -->
# Architecture Decision Records

Short-lived chat messages are where architectural context goes to die. Decisions that shape this codebase are recorded here as ADRs.

## When an ADR is required

Write one when a decision is significant and hard to reverse:

- New service, queue, datastore or major dependency.
- Changing a public contract (API shape, event schema, data ownership).
- Cross-cutting patterns: error handling strategy, auth architecture, caching layers.
- Anything that constrains future options.

Small, easily-reversible choices do not need one. When unsure, prefer writing it — a short ADR is cheap; relitigating context six months later is not.

## Index

<!-- Newest at the bottom; numbers are never reused. -->

| # | Title | Status | Date |
| --- | --- | --- | --- |
| [000](000-template.md) | ADR template | Template | — |

## Workflow

1. Copy `000-template.md` to the next free number (`001-…`, `002-…`).
2. Fill every section — "Alternatives considered" is mandatory, not decoration.
3. Status starts at `Proposed`; becomes `Accepted` when the team agrees.
4. Superseded ADRs stay in place with a link to their successor; they are history, not garbage.
<!-- ai-framework:managed:end -->
