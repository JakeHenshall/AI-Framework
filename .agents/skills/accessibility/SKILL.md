---
name: accessibility
description: Accessibility review procedure. Use whenever a change affects user-facing UI: markup, components, styling of interactive elements, forms, dialogs, navigation or motion.
---

<!-- ai-framework:managed:start -->
# Skill: Accessibility Review

## Purpose & when this applies

Use whenever a change affects user-facing UI: markup, components, styling of interactive elements, forms, dialogs, navigation or motion. Default target is WCAG 2.2 AA unless `docs/ACCESSIBILITY.md` states otherwise.

## Inputs to inspect

- The task and its acceptance criteria.
- The diff plus rendered context (templates/components/styles) for each changed surface.
- Keyboard/screen-reader test notes, if any exist.
- Authoritative docs: `docs/ACCESSIBILITY.md`, `docs/PRODUCT.md` (who the users are).

## Checklist

Default target: **WCAG 2.2 AA**. Mark N/A explicitly per item:

- Semantic elements used before ARIA; native controls before custom reimplementations.
- Complete keyboard operability — every action reachable, no keyboard traps outside intentional modal handling.
- Visible focus indicator; logical focus order; focus managed on route/component changes.
- Accessible names/labels/instructions present on every control (not placeholder-only).
- Form errors identified in text, associated with fields, announced on validation.
- Heading hierarchy sequential; landmarks/page structure coherent.
- Contrast meets AA; information never conveyed by colour alone.
- `prefers-reduced-motion` respected for non-essential animation.
- Dynamic updates (loading/results/errors) announced via appropriate live-region semantics where relevant.
- Dialog/menu/popover focus behaviour: moved in, contained while modal, restored on close.
- Touch target sizes met; usable at 200% zoom / narrow viewports.
- Images/icons/media carry appropriate alternatives; decorative elements hidden from assistive tech.
- No invalid or redundant ARIA that would break assistive tech.

## Evidence rules

- Cite file + location for each finding; describe the actual barrier a user would hit.
- Separate confirmed failures from "worth verifying manually" items.
- Do not demand ARIA where semantics already suffice — wrong/redundant ARIA harms.
- Do not rewrite unrelated code while reviewing.

## Severity

| Severity | Meaning |
| --- | --- |
| Critical | Core task impossible for a class of users (keyboard/AT) |
| High | Significant barrier; workaround exists but is painful |
| Medium | AA failure with limited scope |
| Low | Polish beyond AA |

## Output contract

For each finding:

```
### [Severity] Short title
Evidence: file + location
Impact: which users hit what barrier
Recommendation: concrete fix
```

End with exactly one line: `FINDINGS` or `PASS`.
<!-- ai-framework:managed:end -->
