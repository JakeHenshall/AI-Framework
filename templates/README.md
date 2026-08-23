# <PROJECT NAME>

> TODO: DEFINE — one sentence describing what this project is.

This repository uses the **AI Framework**: a shared operating system of docs, rules, skills and reviewer agents for humans and AI coding agents. The framework files were scaffolded from AI Framework v0.1.0.

## Core stack

Detected at scaffold time — correct anything that is wrong:

- Languages/runtimes: TODO: DEFINE
- Package management: TODO: DEFINE
- Datastore: TODO: DEFINE
- Prerequisites: TODO: DEFINE (toolchain versions, services needed locally)

## Setup

Real commands only — never invent steps:

```bash
TODO: DEFINE  # install dependencies, e.g. actual install command for this stack
```

## Local development

```bash
TODO: DEFINE  # run the app locally
```

## Verification & tests

```bash
scripts/verify.sh        # format -> lint -> static analysis -> tests -> build
```

`verify.sh` runs only checks that exist here and fails loudly. Add project-specific invocations to `docs/TESTING.md` as they land.

## Deployment

Summary: TODO: DEFINE

Details: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) · Environments: [docs/ENVIRONMENTS.md](docs/ENVIRONMENTS.md)

## Documentation map

| Start here | To learn |
| --- | --- |
| [AGENTS.md](AGENTS.md) | The behavioural contract every agent/human follows here |
| [docs/PRODUCT.md](docs/PRODUCT.md) | What this product is and who it serves |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | How the system is structured today |
| [docs/CODEBASE.md](docs/CODEBASE.md) | Where things live in this repo |
| [docs/decisions/](docs/decisions/) | Architecture decision records |

## Working with AI agents

Before substantial work, an agent should:

1. Read `AGENTS.md`.
2. Read relevant `/docs` files.
3. Read the current task specification in `/tasks`, where present.
4. Inspect existing code/patterns before implementing.
5. Use relevant specialist skills (`/skills`) and reviewers (`/agents`) for higher-risk changes.
6. Run the repository verification command (`scripts/verify.sh`) before declaring completion.

The full source-of-truth hierarchy lives below.

<!-- ai-framework:project-notes -->
Add repository-specific notes below. Everything above is framework-canonical template content.
