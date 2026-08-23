<!-- ai-framework:managed:start -->
# Accessibility

> How this project makes user-facing interfaces usable by everyone. Default target: **WCAG 2.2 AA** unless the repository explicitly states a different standard here.

## Target

| Standard | Level | Scope |
| --- | --- | --- |
| WCAG 2.2 | AA | All user-facing interfaces |

## Standing considerations (check per UI change)

- Semantic elements before ARIA; native controls before custom ones.
- Complete keyboard operation — every action reachable and operable without a pointer.
- Visible, logical focus order; focus never lost or trapped unintentionally.
- Accessible names, labels and instructions on every control.
- Form errors identified in text, tied to their fields, with validation feedback that is announced.
- Heading hierarchy, reading order and landmark structure make sense.
- Contrast meets AA; meaning is never conveyed by colour alone.
- Reduced-motion preferences respected for animation.
- Dynamic state changes (loading, updates, errors) are announced to screen readers where relevant.
- Dialogs/menus/popovers manage focus: move in, trap while modal, restore on close.
- Touch targets meet size guidance; layouts remain usable at zoom and small viewports.
- Images/icons/media have appropriate alternatives; decorative elements are hidden from assistive tech.
- No invalid or redundant ARIA — wrong ARIA is worse than none.

## Testing approach

| Check | Tool/method |
| --- | --- |
| Keyboard-only pass | Manual |
| Screen reader spot-check | TODO: DEFINE |
| Automated scan | TODO: DEFINE |

Known gaps are recorded honestly below rather than hidden.

## Known gaps

- None documented.

## Related

- Review checklist: `../skills/accessibility/SKILL.md`
- Product users/roles: [PRODUCT.md](PRODUCT.md)
<!-- ai-framework:managed:end -->

<!-- ai-framework:project:start -->
Add project-specific accessibility notes below. Everything above is framework-canonical.
<!-- ai-framework:project:end -->
