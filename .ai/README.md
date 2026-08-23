# .ai/ — Working Context for Agents

This directory is the **navigation/index layer** between long-lived docs and the current chat. It gives agents enough durable context to continue work across sessions without polluting `docs/` or `AGENTS.md`.

## Files

| File | Purpose |
| --- | --- |
| [CONTEXT.md](CONTEXT.md) | Index of authoritative docs + current priorities/constraints/terminology |
| [CURRENT_STATE.md](CURRENT_STATE.md) | What's in flight right now — lightweight and disposable |
| [HANDOFF.md](HANDOFF.md) | End-of-session record: what changed, what was verified, what remains |

## Rules

- These files are **working memory, intentionally disposable** — `/docs` is where permanent truth lives. When a fact becomes durable (a decision, a contract), promote it into `/docs` or an ADR and delete it here.
- Describe state; don't accumulate transcripts. Remove stale items rather than growing history forever.
- **Never store secrets, credentials, private keys, production tokens or sensitive user data in this directory.** No exceptions.
- Mark uncertain facts explicitly as assumptions.
- Link to issues/tasks/ADRs for detail instead of duplicating it.
