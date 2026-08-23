<!-- ai-framework:managed:start -->
# Security

> The standing security posture of this system and the rules every change must uphold. Deep-dive procedures live in `../.agents/skills/security/SKILL.md`; this page records decisions and current reality.

## Principles

- Least privilege — every identity, process and integration gets the minimum access it needs.
- Deny by default — access requires an explicit allow.
- All external/user-controlled input is untrusted until validated.
- Output is encoded for its destination context (HTML, SQL, shell, URL, header).
- Secrets never live in source, logs, fixtures, examples or prompts.
- Tenant/user isolation is preserved everywhere data crosses a boundary.
- Dependency risk is managed: additions are deliberate, versions are kept current, lockfiles are committed.

## Standing checklist (applies to every change)

1. Input validation and normalisation at every trust boundary.
2. Authorization enforced server-side at resource/action boundaries.
3. Injection safety (SQL/NoSQL/command/template) via parameterised/query-builder mechanisms — executable input is never constructed manually.
4. XSS-safe output encoding; CSRF protection for state-changing browser flows.
5. SSRF: user-controlled URLs, files and paths treated as security-sensitive.
6. Upload/download path traversal protections.
7. Secret handling: no credentials in code, logs, fixtures or examples; `.env` values never copied into templates.
8. Cross-user/cross-tenant isolation verified for new queries/endpoints.
9. Sensitive information excluded from logs, errors and analytics (see [OBSERVABILITY.md](OBSERVABILITY.md)).
10. Webhook authenticity, replay and idempotency handled where relevant.
11. Insecure defaults flagged; privilege escalation paths reviewed.

## Known risks / accepted trade-offs

<!-- Record accepted risks here with an owner and revisit date. Empty is fine; honesty is required. -->

- None documented.

## Incident response

TODO: DEFINE — who to notify, how to rotate secrets, how to communicate during an incident.

## Related

- Auth model: [AUTH.md](AUTH.md)
- Review procedure: `../.agents/skills/security/SKILL.md`
- What must never be logged: [OBSERVABILITY.md](OBSERVABILITY.md)
<!-- ai-framework:managed:end -->

<!-- ai-framework:project:start -->
Add project-specific security notes below. Everything above is framework-canonical.
<!-- ai-framework:project:end -->
