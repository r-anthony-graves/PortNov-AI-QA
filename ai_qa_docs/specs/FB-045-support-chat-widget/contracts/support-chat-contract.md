# Contract: Support Chat Widget

## UI Contract

### Placement

- Launcher is fixed in the lower-left viewport corner on authorized Portal pages using `_Layout.cshtml`.
- Expanded chat box opens above/near the launcher, stays within desktop and mobile viewport bounds, and does not shift page layout.
- Public auth pages and ChatWebApp pages do not render the widget.

### Selectors

Planned stable selectors for UI tests:

| Selector | Purpose |
|---|---|
| `[data-testid="fb045-support-chat-launcher"]` | Open/close launcher button. |
| `[data-testid="fb045-support-chat-panel"]` | Expanded chat panel. |
| `[data-testid="fb045-support-chat-input"]` | Message input. |
| `[data-testid="fb045-support-chat-send"]` | Send button. |
| `[data-testid="fb045-support-chat-messages"]` | Message history container. |
| `[data-testid="fb045-support-chat-error"]` | Inline validation/runtime error. |

### Client Behavior

1. User opens launcher.
2. User enters trimmed non-empty message.
3. Client submits POST to `/SupportChat/Message` with antiforgery token.
4. Client appends one user message and one support message on success.
5. Support message text is exactly `Message received`.
6. Empty/too-long messages show inline error and do not create message items.

## Endpoint Contract

### POST `/SupportChat/Message`

**Authentication**: required via ASP.NET Core Identity.

**Antiforgery**: required.

**Content-Type**: `application/x-www-form-urlencoded` or equivalent form submit from widget.

**Request fields**:

| Field | Required | Description |
|---|---:|---|
| `Message` | Yes | User message. Server trims and validates non-empty, max 1000 characters. |

### Success Response

HTTP `200 OK`

```json
{
  "message": "Message received",
  "role": "support",
  "createdAtUtc": "2026-06-06T00:00:00Z"
}
```

### Validation Failure

HTTP `400 Bad Request`

```json
{
  "error": "Message is required."
}
```

or

```json
{
  "error": "Message must be 1000 characters or fewer."
}
```

### Unauthorized

Unauthenticated requests follow standard Portal authorization behavior for `[Authorize]` MVC endpoints.

### Logging Contract

Allowed metadata:

- event name/outcome;
- authenticated user id or stable correlation id;
- message length;
- validation reason;
- exception type for failures.

Forbidden in logs:

- full support message text;
- secrets, tokens, passwords;
- large raw request bodies.

## Non-Goals

- No persistence contract.
- No streaming protocol.
- No operator inbox API.
- No attachments.
