---
name: security
description: Security review procedure. Use for authentication, authorization, external input, output encoding, injection, file handling, webhooks, payments, secrets, dependencies and tenant boundaries.
---

<!-- ai-framework:managed:start -->
# Skill: Security Review

## Purpose & when this applies

Use whenever a change touches authentication, authorization, input handling, output rendering, file handling, outbound requests, webhooks, secrets, admin flows, tenant boundaries or dependencies. Also use proactively before merging anything security-sensitive, even if nobody asked.

## Inputs to inspect

- The task and its acceptance criteria.
- The diff plus enough surrounding code to understand each changed flow end-to-end.
- Tests covering the changed paths.
- Authoritative docs: `docs/AUTH.md`, `docs/SECURITY.md`, `docs/API.md`, `docs/DATABASE.md`.

## Checklist

Work through every item; mark N/A explicitly where it does not apply (applicable ≠ irrelevant — say why it does not apply):

1. **Authentication correctness** — identity verified on protected paths; session/token validation not bypassed.
2. **Authorization** — enforced server-side at *every* protected action/resource boundary; deny by default; client-side checks are UX only and never the security control.
3. **Input validation & normalisation** — type, shape, range checked at trust boundaries.
4. **Output encoding / context safety** — correct encoding for HTML, attribute, JS, URL, CSS contexts.
5. **SQL/NoSQL/command/template injection** — parameterised/query-builder mechanisms only; executable input never constructed manually.
6. **XSS** — user-controlled content rendered safely everywhere it can appear.
7. **CSRF** — state-changing browser flows protected.
8. **SSRF** — user-controlled URLs/files/paths treated as security-sensitive; scheme/host validated.
9. **File upload/download/path traversal** — types and sizes constrained, names sanitized, storage outside web root or access-controlled, traversal impossible.
10. **Secrets/tokens/keys** — absent from code, logs, fixtures, examples and prompts; rotation considered.
11. **Privilege escalation & insecure defaults** — role changes guarded, debug modes off by default.
12. **Cross-user/cross-tenant isolation** — new queries/endpoints scoped to the requesting principal.
13. **Sensitive information exposure** — logs/errors/analytics free of secrets and personal data.
14. **Webhooks** — signature verification, replay protection, idempotent processing where relevant.
15. **Dependency/supply-chain changes** — additions justified, versions/lockfiles follow the ecosystem's established reproducibility strategy, sources trusted.
16. **Payment/admin/security-sensitive flows** — extra scrutiny on money, permissions and data export.

## Evidence rules

- Report evidence as file + location + explanation for every finding.
- Separate confirmed findings from speculation explicitly.
- Never invent framework behaviour, APIs or database fields to make a finding fit.
- Do not rewrite unrelated code while reviewing.
- Do not report an issue you cannot support with evidence.

## Severity

Findings are graded:

| Severity | Meaning |
| --- | --- |
| Critical | Exploitable now; data breach, auth bypass, RCE, tenant crossover |
| High | Real weakness needing a specific precondition an attacker may plausibly meet |
| Medium | Weakens defence-in-depth; exploitable only with additional failures |
| Low | Hardening opportunity |

## Output contract

For each finding:

```
### [Severity] Short title
Evidence: file + location
Impact: what could happen
Recommendation: concrete fix
```

Note positive observations where genuinely useful. End with exactly one line: `FINDINGS` (any finding exists) or `PASS` (checklist completed clean).
<!-- ai-framework:managed:end -->
