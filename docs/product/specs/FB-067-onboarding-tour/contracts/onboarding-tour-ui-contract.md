# Contract: Onboarding tour UI

## Anchors

Add stable data attributes to existing elements. These attributes are part of the UI test contract.

| Page group | Step key | Selector |
|------------|----------|----------|
| `portal-shell` | `chat-templates-nav` | `[data-onboarding-tour-anchor='chat-templates-nav']` |
| `chat-templates-index` | `new-template` | `[data-onboarding-tour-anchor='chat-template-new-template']` |
| `chat-template-create` | `title` | `[data-onboarding-tour-anchor='chat-template-title']` |
| `chat-template-create` | `bot-initiator` | `[data-onboarding-tour-anchor='chat-template-bot-initiator']` |
| `chat-template-create` | `opening-message` | `[data-onboarding-tour-anchor='chat-template-opening-message']` |

Rules:

- The `Chat Templates` sidebar anchor is available from the authenticated shared layout.
- The `New template` anchor is attached to the top action button only when it is available; if only a disabled CTA is present, do not render the active anchor.
- Create page anchors should be close to the label/control wrapper, not inside validation message spans.
- Anchors must not change form values, validation state, selected tab or save behavior.

## Page keys

Expose the current tour page key through the shared onboarding partial or a `data-onboarding-tour-page` attribute:

- authenticated layout default: `portal-shell`
- `Views/Chats/Index.cshtml`: `chat-templates-index`
- `Views/Chats/Create.cshtml` or `_Editor.cshtml` in Create mode: `chat-template-create`

The runtime may prioritize `portal-shell` before page-specific groups for newly enrolled users.

## Bootstrap Tour behavior

Use `Tour({ framework: "bootstrap4", ... })` following `UILib/tour.html`, with a custom template for Portal button ordering.

Required controls:

- Single-step page: `OK` and `End Tour`; no `Prev`/`Next`.
- Multi-step page: `Prev`/`Next` left, `OK` right, `End Tour` on a new row.
- `End Tour` uses Bootstrap warning/orange style, for example `btn btn-warning`, and disables the entire tour for the user.

Required order:

```text
[Prev] [Next]                         [OK]
[End Tour]
```

Interaction rules:

- `OK` hides the current popover.
- On a multi-step page, `OK` immediately advances to the next eligible step.
- On the last multi-step item or any single-step page, `OK` ends the current page view without globally disabling the tour.
- `Prev`/`Next` navigate among eligible steps already returned for that page.
- `End Tour` posts to the state API and stops all current/future steps.
- `onShown` posts `StepShown` only after the target popover exists and is visible.
- If a target is missing, hidden, detached, disabled or outside a usable viewport, skip/defer without posting `StepShown`.

## Visual and accessibility rules

- Preserve INSPINIA/Bootstrap styling, existing sidebar/content layout and `body.tour-open` behavior where compatible.
- Avoid duplicate `.tour-backdrop`, stale popovers or body classes after navigation/back/forward.
- Buttons must be keyboard reachable and have accessible names from resource labels.
- Text must fit on desktop and mobile; no clipped `End Tour` row.
- Resource text is rendered as plain text, not HTML.

## Initial copy

The default English strings are defined in `data-model.md`. UI tests should assert exact required body text for:

- `Configure your first chat template`
- `Create new chat template`
- the `Opening message` greeting example

Button text is also resource-backed and should default to `Prev`, `Next`, `OK`, `End Tour`.
