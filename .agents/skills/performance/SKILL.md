---
name: performance
description: Performance review procedure. Use when changes touch query patterns, hot paths, loops over collections, payload sizes, background processing, caching or frontend rendering.
---

<!-- ai-framework:managed:start -->
# Skill: Performance Review

## Purpose & when this applies

Use when a change affects query patterns, hot paths, loops over collections, payload sizes, background processing, caching or frontend rendering. Skip the theatre: only flag what evidence supports.

## Inputs to inspect

- The task and its acceptance criteria.
- The diff plus surrounding code for each changed execution path.
- Tests that exercise volume/iteration behaviour, if any.
- Authoritative docs: `docs/PERFORMANCE.md`, `docs/DATABASE.md`.

## Checklist

Mark N/A explicitly where an item does not apply:

- Algorithmic complexity and avoidable repeated work.
- N+1 database/network request patterns (queries inside loops; per-item remote calls).
- Missing/ineffective indexes for changed query access patterns.
- Over-fetching (columns/rows/fields pulled beyond need) and oversized payloads.
- Blocking work in request paths that belongs asynchronously.
- Cache opportunities — always paired with a correct invalidation story.
- Memory growth/leaks; unbounded collections; unbounded result sets without pagination/streaming.
- Concurrency/contention/race implications under realistic load.
- Frontend: unnecessary re-renders, bundle growth, asset weight (where relevant).
- Repeated serialization/deserialization or redundant network round trips.

## Evidence rules

- Every finding names its evidence: file + location + why the cost is real at plausible scale.
- Never recommend complexity solely for theoretical scale without identifying an actual, articulable risk.
- Separate confirmed findings from speculation explicitly.
- Do not rewrite unrelated code while reviewing.
- An optimisation without measurable or clearly reasoned impact is a suggestion, not a finding.

## Severity

| Severity | Meaning |
| --- | --- |
| High | Degrades user-visible latency/cost at current scale |
| Medium | Will degrade as usage grows; cheap to fix now |
| Low | Micro-optimisation; take it or leave it |

## Output contract

For each finding:

```
### [Severity] Short title
Evidence: file + location (+ measured numbers where available)
Impact: expected cost at realistic load
Recommendation: concrete change
```

Note positive observations where genuinely useful. End with exactly one line: `FINDINGS` or `PASS`.
<!-- ai-framework:managed:end -->
