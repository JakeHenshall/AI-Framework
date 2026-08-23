<!-- ai-framework:managed:start -->
# Tasks

Task specifications live here — short, self-contained documents that give any agent (or human) everything needed to do one piece of work well.

## How this works

- One file per task: `YYYY-MM-DD-short-name.md` (or your team's existing convention).
- Start every task from [TEMPLATE.md](TEMPLATE.md).
- Delete sections that genuinely don't apply rather than leaving empty headers.
- When done, move the file to `completed/` — completed specs are records, not landfill; they should still make sense when read later.

## Rules

- Requirements describe observable behaviour, not implementation trivia.
- Unknown dependencies/constraints are investigated *before* implementation starts.
- If a requirement conflicts with authoritative architecture/contracts (`docs/`, ADRs), surface the conflict immediately — don't silently pick a side.
- Don't broaden scope beyond what's written without evidence it is required.

## Files

| Path | Purpose |
| --- | --- |
| [TEMPLATE.md](TEMPLATE.md) | Copy for each new task |
| `completed/` | Finished task specs |
<!-- ai-framework:managed:end -->
