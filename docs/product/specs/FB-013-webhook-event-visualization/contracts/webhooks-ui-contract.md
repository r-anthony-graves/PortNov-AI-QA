# Contract: Webhooks Tab UI

## Navigation

- Existing chat template editor adds a separate tab header `Webhooks` alongside existing `Template`, `Links`, `Client notification templates` and `Events`.
- Tab id: `webhooks-tab`.
- URL state follows existing chat editor tab behavior, using `tab=webhooks`.
- No sidebar/topbar/global search item is added.
- The tab is visible in both Create and Edit editor contexts.
- In `Chats/Create` or any unsaved template state, the tab is disabled/read-only and must not expose editable webhook controls.
- Controls become editable only for persisted templates in `Chats/Edit/{id}`.

## Layout

`Webhooks` tab contains:

- Endpoint list and endpoint add/edit form.
- Event delivery settings matrix for all six shared events.
- Placeholder help for JSON payload body.
- Receiver-facing help for webhook signature headers and static custom header behavior.
- Recent delivery attempts visualization.
- Empty/disabled states for no endpoints and disabled entitlement.

The tab uses existing `ibox`, Bootstrap form/table classes and Font Awesome icons.

## Endpoint Form

Fields:

- `Name`: text, required, max 160.
- `Endpoint URL`: URL text, required, HTTPS by default, max 1000.
- `Enabled`: checkbox/toggle.
- `HMAC secret`: secret/password input; required on create, optional replace on edit.
- `Custom headers`: repeatable rows with header name and secret value.

Rules:

- Raw HMAC secret and raw header values are never redisplayed after save.
- Saved values show masked preview only.
- Duplicate active endpoint URLs within one template are invalid.
- Disable/remove endpoint uses shared Portal confirmation dialog.

## Event Settings

Required event rows:

- `Chat Started`
- `Chat Completed`
- `Chat Abandoned / Inactivity Timeout`
- `Attachment Uploaded`
- `Operator Attention Needed`
- `Chat Failed`

Each row shows:

- event display name and description;
- enabled checkbox/toggle;
- JSON POST body textarea;
- validation state;
- last delivery summary for that event if available.

## Recent Attempts Visualization

Each row shows:

- event display name;
- endpoint display name or masked host;
- status badge;
- attempt number / max attempts;
- HTTP status code when safe;
- next retry time or final failure state;
- created/completed timestamp;
- test/sample marker when applicable.

Failure details must show safe categories, not raw response body, full payload or secrets.

## Actions

- Save endpoint.
- Disable endpoint.
- Remove endpoint.
- Save event webhook settings.
- Test send sample payload.

Result messages use the Portal notification stack. Inline validation stays near the relevant field/row.

## Accessibility And Responsiveness

- Actions are keyboard reachable.
- Inputs have labels.
- Long URLs, JSON and status text wrap without overlapping controls.
- Desktop and mobile Playwright checks cover empty, configured, success, retry-pending, final-failed, invalid URL, invalid JSON and masked secret/header states.
