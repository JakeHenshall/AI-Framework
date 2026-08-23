---
name: architecture
description: Architecture review procedure. Use when a change introduces or moves services, layers, abstractions, data ownership or public contracts.
---

<!-- ai-framework:managed:start -->
# Skill: Architecture Review

## Purpose & when this applies

Use when a change introduces or moves services, layers, abstractions, data ownership or public contracts — or when you suspect it quietly did. The job is to keep the design coherent without demanding speculative architecture.

## Inputs to inspect

- The task and its acceptance criteria.
- The diff plus surrounding structure for every touched boundary.
- Existing patterns in the repo the change sits next to.
- Authoritative docs: `docs/ARCHITECTURE.md`, `docs/CODEBASE.md`, relevant ADRs in `docs/decisions/`.

## Checklist

Mark N/A explicitly per item:

- Responsibilities live in the correct layer/domain.
- Dependency direction follows the existing architecture (no shortcuts across boundaries).
- New abstraction is justified by current need and does not duplicate an existing one.
- Coupling reduced or unchanged; cohesion sensible.
- Public contracts and boundaries remain explicit — no accidental contract changes.
- Data ownership clear: one owner per entity; access paths respect ownership.
- Cross-cutting behaviour (auth, logging, errors) handled consistently with existing patterns.
- Failure modes observable and consistent with existing error strategy.
- Complexity proportional to current need.
- Significant architectural change captured in `docs/decisions/` ADR and reflected in docs.

## Evidence rules

- Findings cite file + location plus the architectural principle affected.
- Separate confirmed structural problems from taste preferences explicitly — taste is noted as opinion, not finding.
- Do not invent layers "for cleanliness"; justify by evidence of current pain or drift.
- Do not rewrite unrelated code while reviewing.

## Severity

| Severity | Meaning |
| --- | --- |
| High | Boundary/ownership violated; drift compounds from here |
| Medium | Localised structural debt; cheap now, expensive later |
| Low | Style-of-structure preference |

## Output contract

For each finding:

```
### [Severity] Short title
Evidence: file + location
Impact: how the design degrades
Recommendation: concrete realignment
```

End with exactly one line: `FINDINGS` or `PASS`.
<!-- ai-framework:managed:end -->
