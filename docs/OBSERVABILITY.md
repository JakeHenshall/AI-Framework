<!-- ai-framework:managed:start -->
# Observability

> How we know the system is healthy and what it is doing — logging, errors, metrics/health signals, and the hard line on what must never be logged.

## Logging

| Question | Answer |
| --- | --- |
| Library/framework | TODO: DEFINE |
| Levels & usage convention | TODO: DEFINE |
| Structured or plain | TODO: DEFINE |
| Correlation/request IDs | TODO: DEFINE |

### Never log

- Secrets, tokens, API keys, passwords, session identifiers — never, no exception.
- Full request/response bodies containing personal or sensitive user data. Minimise such data in logs; log it only where a documented operational requirement exists and applicable policy allows it.
- Payment details beyond truncated, non-reversible references.
- Anything a user could not reasonably expect to be recorded.

When debugging requires temporarily logging sensitive detail, redact first and remove promptly.

## Errors

- Errors are reported with enough context to act on (message, correlation ID, operation) without leaking secrets.
- Failures are never swallowed silently; handled errors still surface metrics/alerts where they matter.
- Unhandled errors reach a central sink: TODO: DEFINE

## Metrics & health

| Signal | What it tells you | Where to see it |
| --- | --- | --- |
| Health/readiness endpoint | Instance is up and dependencies reachable | TODO: DEFINE |
| Error rate | Correctness in production | TODO: DEFINE |
| Latency (p50/p95/p99) | User experience | TODO: DEFINE |
| Queue depth / job failures | Background health | TODO: DEFINE |

## Alerting

TODO: DEFINE — who gets paged for what, and the expected response.

## Related

- Deployment verification: [DEPLOYMENT.md](DEPLOYMENT.md)
- Sensitive-data rules: [SECURITY.md](SECURITY.md)
<!-- ai-framework:managed:end -->

<!-- ai-framework:project:start -->
Add project-specific observability notes below. Everything above is framework-canonical.
<!-- ai-framework:project:end -->
