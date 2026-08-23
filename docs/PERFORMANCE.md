<!-- ai-framework:managed:start -->
# Performance

> Performance expectations and how changes are judged. Evidence over intuition: optimisations are justified by measured or clearly evidenced risk, not theory.

## Expectations by area

| Area | Target | How measured |
| --- | --- | --- |
| TODO: DEFINE (e.g. page load) | | |
| TODO: DEFINE (e.g. API p95) | | |
| TODO: DEFINE (e.g. background job duration) | | |

## Standing considerations (check per change)

- **Queries**: query count stays bounded; N+1 patterns are eliminated; indexes exist for changed query access patterns.
- **Payloads**: no over-fetching; payloads sized to need; pagination/streaming for potentially unbounded datasets.
- **Network**: round trips minimised; repeated serialization/deserialization avoided.
- **Blocking work**: work that belongs asynchronously does not block requests; queues used where appropriate.
- **Caching**: cache opportunities identified *with* correct invalidation strategy — an uninvalidated cache is a correctness bug.
- **Memory**: no unbounded collections; long-lived processes checked for growth/leaks.
- **Concurrency**: contention and race implications considered under realistic load.
- **Frontend** (where relevant): unnecessary renders avoided; bundle growth and asset size watched; rendering cost of new UI considered.

## Rules

- Never recommend complexity solely for theoretical scale — name the actual risk first.
- Benchmarks/profiles beat speculation; link evidence next to any optimisation claim.
- A change that regresses a stated target needs either a fix or an explicit, documented acceptance.

## Related

- Query/index guidance: [DATABASE.md](DATABASE.md)
- Review checklist: `../skills/performance/SKILL.md`
<!-- ai-framework:managed:end -->

<!-- ai-framework:project:start -->
Add project-specific performance notes below. Everything above is framework-canonical.
<!-- ai-framework:project:end -->
