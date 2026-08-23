# Current State

> Snapshot of work in flight. Describe state, not chat transcripts. Remove stale items rather than accumulating history — detail lives in issues/tasks/ADRs, linked below.

## Last updated

2026-08-23

## Currently working on

- Nothing in flight — v1.0.0 release hardening is complete and verified.

## Recently completed

- v1.0.0 (first canonical release): Cursor-native layout (`.agents/skills/`, `.cursor/agents/`, `.cursor/mcp.example.json`), managed-region upgrader fix, implementation-reality vs intended-contract model, rule softenings, native Cursor hooks (`.cursor/hooks.json`), framework.json/pyproject version bump.

## Known issues

- None documented. (Real-Cursor discovery of skills/subagents/hooks not yet exercised — schema verified against cursor.com/docs/hooks only.)

## Blockers

- None.

## Next likely work

- Open the repo in Cursor and confirm skill/subagent discovery + hook executions.
- First real `adopt` onto a live project to exercise the legacy-marker migration path.

## Verification state

Last verification run: `.venv/bin/python -m pytest tests/` → 117 passed (2026-08-23, re-run green after the version bump to 1.0.0). Hand smoke of upgrade propagation (init → customise → simulated release adopt → idempotent rerun) passed the same day.
