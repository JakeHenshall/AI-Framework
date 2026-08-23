<!-- ai-framework:managed:start -->
# Integrations

> Every external system this product talks to. If it is not listed here, it does not exist — new integrations are added here as part of the change that introduces them.

## Active integrations

| Integration | Purpose | Direction | Auth method | Where configured |
| --- | --- | --- | --- | --- |
| TODO: DEFINE | | inbound/outbound | | env var / config reference |

## Rules

- Credentials live in the environment, never in code, docs or fixtures (see `.env.example` conventions).
- Every outbound call has an explicit timeout, and defined behaviour for failure: retry policy, circuit-breaking or graceful degradation.
- Webhooks in: verify authenticity (signature), handle replays, make processing idempotent.
- Rate limits of providers are known and respected; backoff is implemented, not assumed.
- User-controlled URLs used for outbound requests are security-sensitive — validate scheme/host against an allow-list where possible (SSRF).
- Each integration documents what data leaves the system and whether it includes personal/sensitive data.

## Failure modes

| Integration breaks | User-visible effect | Mitigation |
| --- | --- | --- |
| TODO: DEFINE | | |

## Proposed (not yet built)

- None documented.

## Related

- Environment variables for integrations: `.env.example`
- Security review of external calls: `../.agents/skills/security/SKILL.md`
<!-- ai-framework:managed:end -->

<!-- ai-framework:project:start -->
Add project-specific integration notes below. Everything above is framework-canonical.
<!-- ai-framework:project:end -->
