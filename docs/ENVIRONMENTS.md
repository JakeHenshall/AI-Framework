<!-- ai-framework:managed:start -->
# Environments

> The environments this system runs in and how they differ. Secrets live in secret managers/real `.env` files that are never committed — only `.env.example` placeholders belong in git.

## Environments

| Environment | Purpose | URL | Data | Deploy method |
| --- | --- | --- | --- | --- |
| Local | Development | localhost | Synthetic/local | Manual |
| TODO: DEFINE (staging) | | | | |
| TODO: DEFINE (production) | | | | |

## Configuration differences

<!-- Document what differs between environments so agents stop guessing. Never paste real secret values here — reference variable names from .env.example. -->

| Variable / setting | Local | Staging | Production |
| --- | --- | --- | --- |
| TODO: DEFINE | | | |

## Rules

- Environment-specific values come from environment configuration, not code branches.
- If behaviour must differ per environment, the difference is documented above and configured explicitly.
- Debug/test modes are impossible to enable accidentally in production.

## Local setup

Real setup steps based on actual tooling live in the root `README.md`; keep them there, not duplicated here.

## Related

- Variable inventory: `.env.example`
- Deployment pipeline: [DEPLOYMENT.md](DEPLOYMENT.md)
<!-- ai-framework:managed:end -->

<!-- ai-framework:project:start -->
Add project-specific environment notes below. Everything above is framework-canonical.
<!-- ai-framework:project:end -->
