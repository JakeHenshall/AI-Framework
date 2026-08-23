<!-- ai-framework:managed:start -->
# Deployment

> How builds reach each environment, and how they come back. Describes what **is** wired up today.

## Pipeline overview

TODO: DEFINE — from merge to production: CI, artefact build, promotion steps, who/what approves.

| Stage | Trigger | Performed by | Notes |
| --- | --- | --- | --- |
| Build | TODO: DEFINE | | Compile/bundle, produce artefact |
| Migrations | TODO: DEFINE | | Backwards-compatible first — see [DATABASE.md](DATABASE.md) |
| Workers/schedulers | TODO: DEFINE | | Restart strategy after deploy |
| Release | TODO: DEFINE | | Rollout method |
| Verify | TODO: DEFINE | | Health checks / smoke tests post-deploy |

## Environments

Differences between environments (config, data, credentials, scale) are documented in [ENVIRONMENTS.md](ENVIRONMENTS.md).

## Rollout

- Deploy incrementally where possible; watch error rates and health signals during rollout (see [OBSERVABILITY.md](OBSERVABILITY.md)).
- Feature flags for risky changes: TODO: DEFINE

## Rollback

| Scenario | Procedure |
| --- | --- |
| Bad release, compatible schema | Redeploy previous artefact: TODO: DEFINE |
| Migration already applied | Forward-fix or explicit revert migration — decide deliberately, never assume automatic safety |

## Rules

- Never ship secrets with artefacts; configuration comes from the environment (see `.env.example` conventions).
- A deploy that cannot be rolled back needs an explicit, written justification.
- Post-deploy verification runs after every production release.
<!-- ai-framework:managed:end -->

<!-- ai-framework:project:start -->
Add project-specific deployment notes below. Everything above is framework-canonical.
<!-- ai-framework:project:end -->
