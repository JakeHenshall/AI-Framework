<!-- ai-framework:managed:start -->
# Testing

> How this repository proves behaviour. Tests are part of the definition of done, not an afterthought.

## Commands

<!-- Only real commands belong here. If a command does not exist yet, mark it TODO: DEFINE instead of inventing one. -->

| Level | Command | Notes |
| --- | --- | --- |
| All checks | `scripts/verify.sh` (if present) | Formatting → lint → static analysis → unit → integration → build |
| Unit tests | TODO: DEFINE | |
| Integration/feature tests | TODO: DEFINE | |
| Coverage | TODO: DEFINE | Optional/expensive checks documented separately |

## Expectations

- Changed behaviour gets proportionate coverage.
- Every bug fix gets a regression test that fails before the fix and passes afterwards. Where automated regression coverage is genuinely not reasonably possible, document why, how the fix was verified, and what residual regression risk remains.
- Cover meaningful unhappy paths: validation failures, boundary values, authorization and ownership boundaries, external dependency failures/timeouts/retries where relevant.
- Concurrency, idempotency and time-sensitive behaviour get coverage where risk exists.

## Test quality rules

- Tests assert behaviour, not incidental implementation details.
- Mocks simulate reality — they must not make impossible states look valid.
- Tests are deterministic and isolated: no ordering dependencies, no shared mutable state, no reliance on wall-clock timing without control.
- Existing tests are never removed or weakened purely to obtain green checks. If a test is wrong, change it deliberately with a stated reason in the diff.
- Flaky tests are fixed or explicitly quarantined with an owner — never ignored silently.

## What lives where

| Kind of test | Location |
| --- | --- |
| TODO: DEFINE | |

## Related

- Review checklist for test changes: `../skills/testing/SKILL.md`
- Verification entry point: [../scripts/verify.sh](../scripts/verify.sh)
<!-- ai-framework:managed:end -->

<!-- ai-framework:project:start -->
Add project-specific testing notes below. Everything above is framework-canonical.
<!-- ai-framework:project:end -->
