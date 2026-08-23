<!-- ai-framework:managed:start -->
# Task: <short name>

> Copy this file for each new task. Delete sections that genuinely don't apply; keep the rest honest and specific.

## Goal

The observable end state — what will be true when this is done. (Behaviour, not implementation trivia.)

## Context

Why this task exists: the problem, who hit it, links to issues/discussions.

## Requirements

- Concrete behaviour, each item verifiable.
- Do not broaden scope without evidence it is required.

## Non-goals

Explicitly excluded work. If it comes up later, it gets its own task.

## Relevant files/docs

- Files expected to change:
- Authoritative docs/ADRs this task must respect:

## Existing patterns to follow

Prior art in this repo this task should reuse or imitate:

## Impact surfaces

| Surface | Affected? | Notes |
| --- | --- | --- |
| Database schema/migrations | | |
| API contracts | | |
| Auth boundaries | | |
| External integrations | | |

## Security considerations

Input validation, authorization changes, secrets exposure, tenant isolation:

## Edge cases & failure paths

What happens on invalid input, dependency failure, empty/concurrent state:

## Acceptance criteria

- [ ] Each criterion describes behaviour a reviewer could verify independently.

## Verification commands

Exact commands that prove the criteria (only commands that really exist):

```
TODO: DEFINE
```

## Documentation / ADR impact

Which docs change with this task; whether an ADR is required.

---

Defaults that always apply:

- Investigate unknown dependencies/constraints before implementing.
- If requirements conflict with authoritative architecture/contracts, surface the conflict instead of resolving silently.
<!-- ai-framework:managed:end -->
