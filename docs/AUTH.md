<!-- ai-framework:managed:start -->
# Auth

> How identity and permission work in this system. Authentication and authorization are documented separately because they answer different questions: **authentication proves who you are; authorization decides what you may do.**

## Authentication (who are you?)

| Question | Answer |
| --- | --- |
| Mechanism | TODO: DEFINE (session, JWT/OIDC, API keys, …) |
| Identity source | TODO: DEFINE |
| Session/token lifetime & rotation | TODO: DEFINE |
| MFA | TODO: DEFINE |

## Authorization (what may you do?)

| Question | Answer |
| --- | --- |
| Model | TODO: DEFINE (RBAC, ABAC, ownership checks, …) |
| Where enforced | Server-side, at every protected action/resource boundary — always |
| Policy definitions live | TODO: DEFINE |

## Rules

- Client-side checks (hidden buttons, disabled fields, route guards) are UX only — they are never the security control.
- Every new protected endpoint/action defines its authorization requirement explicitly before merge.
- Privilege escalation paths (role changes, impersonation, admin actions) get security review — see `../.agents/skills/security/SKILL.md`.
- Deny by default: absence of an allow rule means deny.

## Machine-to-machine

| Consumer | Credential type | Scope | Rotation |
| --- | --- | --- | --- |
| TODO: DEFINE | | | |

## Related

- Endpoint-level requirements: [API.md](API.md)
- Threats and review checklist: [SECURITY.md](SECURITY.md) and `../.agents/skills/security/SKILL.md`
- Tenant/user data isolation: [SECURITY.md](SECURITY.md)
<!-- ai-framework:managed:end -->

<!-- ai-framework:project:start -->
Add project-specific auth notes below. Everything above is framework-canonical.
<!-- ai-framework:project:end -->
