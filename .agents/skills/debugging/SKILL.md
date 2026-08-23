---
name: debugging
description: Debugging procedure for any failure: bug report, flaky test, production error or inexplicable behaviour. Mandatory reproduce-hypothesise-root-cause process.
---

<!-- ai-framework:managed:start -->
# Skill: Debugging

## Purpose & when this applies

Use when investigating any failure: bug report, flaky test, production error, inexplicable behaviour. This is a mandatory process, not a suggestion — shotgun debugging is prohibited.

## Inputs to inspect

- The failure evidence itself: logs, stack traces, failing test output, reproduction steps.
- The code paths implicated by the evidence (not the ones you assume).
- Recent changes near the failing boundary.
- Authoritative docs for expected behaviour (`docs/`), plus `docs/TESTING.md` for how tests run.

## Mandatory process

1. **Reproduce** or establish reliable evidence of the failure — no fix work before this exists.
2. **Capture** expected vs actual behaviour explicitly.
3. **Narrow** the failing boundary: which layer, which function, which input class?
4. Form explicit hypotheses, written down.
5. Test hypotheses one at a time, each against evidence.
6. Identify root cause — not merely the first symptom that responds to a change.
7. Implement the smallest safe fix at the correct layer.
8. Add regression coverage — every bug fix should include a regression test that fails before the fix and passes afterwards. Where automated regression coverage is genuinely not reasonably possible, document why, how the fix was verified, and what residual regression risk remains.
9. Re-run relevant checks and adjacent behaviour (the fix's blast radius).
10. Document unresolved uncertainty in the handoff.

## Prohibited

- Shotgun debugging: changing multiple things at once hoping something works.
- Unrelated dependency upgrades "while we're here".
- Random config edits without a hypothesis.
- Broad rewrites without evidence the local fix cannot work.
- Declaring success on a reproduction you never actually ran.

## Evidence rules

- Every step concludes with what was learned, not just what was done.
- Separate confirmed causes from remaining suspects explicitly.
- If forced to stop early, record exact state: what was ruled out, how.

## Output contract

```
### Root cause
Evidence chain: observation → hypothesis → test → result
Fix: file + location + rationale
Verification: commands run + results
Residual risk / uncertainty:
```

End with exactly one line: `RESOLVED` or `UNRESOLVED` (with documented uncertainty).
<!-- ai-framework:managed:end -->
