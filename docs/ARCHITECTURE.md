<!-- ai-framework:managed:start -->
# Architecture

> How this system is actually structured today. This document describes **current reality**; proposals belong under a clearly labelled "Proposed" heading and become real only together with code, tests and an ADR.

## System overview

TODO: DEFINE — a short prose walkthrough of how a request/job travels through the system (client → entry point → services → data → response). Replace this section once known.

## Components

<!-- One row per deployable or meaningful module. Keep boundaries explicit; if you cannot name the boundary, that is a finding for an ADR. -->

| Component | Responsibility | Technology | Entry points |
| --- | --- | --- | --- |
| TODO: DEFINE | | | |

## Key design decisions

<!-- Significant architectural decisions must be recorded as ADRs in decisions/. Summarise them here with links; do not duplicate their content. -->

- TODO: DEFINE — see [decisions/](decisions/)

## Boundaries and contracts

- Public API contract: [API.md](API.md)
- Data model and ownership: [DATABASE.md](DATABASE.md)
- Identity and permission model: [AUTH.md](AUTH.md)
- External dependencies: [INTEGRATIONS.md](INTEGRATIONS.md)

## Rules

- Inspect existing boundaries before adding new layers or services.
- Responsibilities live in the layer/domain that owns them; do not move responsibilities across layers casually.
- New abstractions must be justified by current need, not speculation.
- Failure modes must be observable (see [OBSERVABILITY.md](OBSERVABILITY.md)).
- Complexity stays proportional to current need.
- Any significant architecture change requires an ADR in [decisions/](decisions/).

## Proposed (not yet built)

- None documented.
<!-- ai-framework:managed:end -->

<!-- ai-framework:project:start -->
Add project-specific architecture notes below. Everything above is framework-canonical.
<!-- ai-framework:project:end -->
