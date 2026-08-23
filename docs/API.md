<!-- ai-framework:managed:start -->
# API

> The public contract of this system: endpoints, payloads, errors and expectations for consumers. Describes what **is** shipped; drafts belong under "Proposed".

## Surface

| Style | Base location | Auth |
| --- | --- | --- |
| TODO: DEFINE (REST/GraphQL/RPC/internal) | TODO: DEFINE | See [AUTH.md](AUTH.md) |

## Conventions

### Validation

- Every external input is validated explicitly at the boundary — type, shape, range, length. Reject early with a clear error.
- Validation happens server-side regardless of any client-side checks.

### Errors

<!-- Define the error envelope once; every endpoint reuses it. -->

| Aspect | Convention |
| --- | --- |
| Error format | TODO: DEFINE |
| Status code usage | TODO: DEFINE |
| What is safe to expose | Never leak stack traces, internals or secrets in responses |

### Versioning & compatibility

- Public contracts are preserved unless a change intentionally updates them; breaking changes require a versioning strategy: TODO: DEFINE
- Consumers must be considered before changing response shapes — additive is safe, breaking needs a plan.

### Authorization

- Every endpoint states its authorization requirement. Authorization is enforced server-side at the resource/action boundary, never inferred from UI hiding — client-side checks are UX only and never the security control.

## Endpoints

<!-- One entry per endpoint group. Keep examples minimal and synthetic — never real user data. -->

### TODO: DEFINE

- Purpose:
- Method/path:
- Auth:
- Request/response sketch:
- Errors:

## Proposed (not yet built)

- None documented.

## Related

- Auth model: [AUTH.md](AUTH.md)
- Underlying data: [DATABASE.md](DATABASE.md)
- Rate limits & quotas: TODO: DEFINE
<!-- ai-framework:managed:end -->

<!-- ai-framework:project:start -->
Add project-specific API notes below. Everything above is framework-canonical.
<!-- ai-framework:project:end -->
