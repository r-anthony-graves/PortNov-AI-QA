# Contract: Events Tab UI

## Navigation

- Existing chat template editor adds tab header `Events` alongside `Template` and `Links`.
- Tab id: `events-tab`.
- URL state follows the existing chat editor tab behavior; no new sidebar item is added.
- On create/unsaved template, the tab is visible but event controls are disabled with a short inactive state because event settings require a persisted `ChatTemplateId`.

## Layout

`Events` tab contains:

- Event list/settings section.
- Template-level email recipients section.
- Placeholder help section.
- Optional recent delivery summary section if it remains compact and owner-scoped.

The tab uses existing `ibox`, Bootstrap form/table classes and Font Awesome icons.

## Event List

Each row shows:

- event display name;
- event description;
- email enabled checkbox/toggle;
- subject field;
- body textarea;
- validation state;
- last saved timestamp or delivery summary if available.

Required catalog rows:

- `Chat Started`
- `Chat Completed`
- `Chat Abandoned / Inactivity Timeout`
- `Attachment Uploaded`
- `Operator Attention Needed`
- `Chat Failed`

## Recipient List

Recipients are template-level.

Columns:

- masked email;
- status: `Pending confirmation`, `Confirmed`, `Disabled`;
- confirmation/disabled timestamp where relevant;
- actions: `Confirm`, `Resend code`, `Disable`, `Remove`.

Behavior:

- Add recipient creates pending state and sends a one-time code.
- Pending recipients do not receive event emails.
- Confirmed recipients receive all enabled email events for this template.
- Disable/remove confirmed recipient uses the shared confirmation dialog.
- Result messages use the Portal notification stack.

## Validation

- Invalid email shows inline error.
- Unsupported placeholders show inline error on the specific event row.
- Empty subject/body for enabled event is invalid.
- Disabled plan capability shows disabled state and server-side enforcement.

## Accessibility And Responsiveness

- Actions are keyboard reachable.
- Inputs have labels.
- Long placeholder/body text wraps without overlapping controls.
- Desktop and mobile Playwright checks must cover unsaved, empty, pending, confirmed and validation-error states.
