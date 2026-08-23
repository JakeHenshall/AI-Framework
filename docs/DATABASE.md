<!-- ai-framework:managed:start -->
# Database

> The authoritative data model. **Migrations/schema are the source of truth** — if this document and a migration disagree, the migration wins and this doc gets updated.

## Engines

| Purpose | Technology | Version |
| --- | --- | --- |
| Primary datastore | TODO: DEFINE | |
| Cache | TODO: DEFINE | |
| Queue | TODO: DEFINE | |

## Where the schema lives

- Migrations directory: TODO: DEFINE
- Schema is changed only through migrations; never by editing a shared database ad hoc.
- Destructive changes (drops, type narrowing, lossy renames) require explicit review before merge — call them out in the PR description.

## Rules

- Never fabricate tables, columns or relationships — inspect the migrations/schema first.
- Preserve constraints and data integrity; every foreign key and uniqueness rule exists for a reason.
- Consider indexes for changed query access patterns; verify with real query plans where practical.
- Use transactions when a set of writes must succeed or fail together.
- Long-running or lock-heavy migrations get a rollout plan (batching, `deploy`/`pre-deploy` split, or online schema change) — see [DEPLOYMENT.md](DEPLOYMENT.md).

## Entities

<!-- One subsection per aggregate/entity. Keep it terse: name, purpose, key fields, relationships. Full field lists live in the schema itself. -->

### TODO: DEFINE

- Purpose:
- Key fields:
- Relationships:

## Data lifecycle

| Concern | Approach |
| --- | --- |
| Backups | TODO: DEFINE |
| Retention & deletion | TODO: DEFINE |
| PII classification | TODO: DEFINE |

## Related

- Query performance expectations: [PERFORMANCE.md](PERFORMANCE.md)
- Schema-touching review checklist: `../skills/architecture/SKILL.md`
<!-- ai-framework:managed:end -->

<!-- ai-framework:project:start -->
Add project-specific database notes below. Everything above is framework-canonical.
<!-- ai-framework:project:end -->
