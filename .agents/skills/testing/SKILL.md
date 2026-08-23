---
name: testing
description: Testing review procedure. Use when reviewing test changes or judging whether an implementation diff carries adequate coverage.
---

<!-- ai-framework:managed:start -->
# Skill: Testing Review

## Purpose & when this applies

Use when reviewing test changes, or when judging whether an implementation diff carries adequate coverage. Tests are evidence infrastructure — weak tests are false comfort.

## Inputs to inspect

- The task and its acceptance criteria.
- The implementation diff and its accompanying tests together.
- Existing test suite structure and conventions.
- Authoritative docs: `docs/TESTING.md`.

## Checklist

Mark N/A explicitly per item:

- Changed behaviour has appropriate tests.
- Bug fixes include a regression test that fails before the fix and passes afterwards. Where automated regression coverage is genuinely not reasonably possible, the diff documents why, how the fix was verified, and what residual regression risk remains.
- Happy path plus meaningful unhappy paths covered.
- Validation failures and boundary values exercised.
- Authorization/ownership boundaries tested (who may not do what).
- External dependency failures/timeouts/retries covered where relevant.
- Tests assert behaviour, not incidental implementation details.
- Mocks simulate reality; they don't make impossible states look valid.
- Tests deterministic and isolated — no ordering, shared state or wall-clock dependence without control.
- No existing test weakened or deleted without stated reason in the diff.
- Concurrency/idempotency/time-sensitive behaviour covered where risk exists.

## Evidence rules

- Cite test file + case name as evidence for every claim about coverage.
- Separate confirmed gaps from "worth adding if convenient".
- Never claim tests pass without having run them; report exact command and result.
- Do not rewrite unrelated tests while reviewing.

## Severity

| Severity | Meaning |
| --- | --- |
| High | Core behaviour unprotected; regression would ship silently |
| Medium | Meaningful unhappy path uncovered |
| Low | Nice-to-have additional case |

## Output contract

For each finding:

```
### [Severity] Short title
Evidence: test file + case / missing coverage location
Impact: what could regress undetected
Recommendation: concrete test to add/change
```

Note positive observations where genuinely useful. End with exactly one line: `FINDINGS` or `PASS`.
<!-- ai-framework:managed:end -->
