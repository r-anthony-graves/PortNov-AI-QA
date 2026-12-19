# Data Model: Technical support chat

## Overview

FB-045 does not add persistent business entities, EF Core models, tables, columns or Database project objects. The data model is limited to the request/response DTO and runtime UI-state current page-session.

## Runtime/View Models

### SupportChatMessageFormViewModel

| Field | Type | Required | Validation |
|---|---|---:|---|
| `Message` | string | Yes | Trimmed value must be non-empty and <= 1000 characters. |

**Notes**:

- Raw message text is accepted only for response generation and validation.
- Full message text must not be written to Serilog or persisted.

### SupportChatMessageResponseViewModel

| Field | Type | Required | Validation |
|---|---|---:|---|
| `Message` | string | Yes | Always exact `Message received` for FB-045. |
| `Role` | string | Yes | `support` for stub response. |
| `CreatedAtUtc` | DateTimeOffset | Yes | Server timestamp in UTC. |

**Notes**:

- Shape intentionally separates support reply from user message so future token streaming can update the support message without changing the user flow.

### SupportChatUiMessage

UI-only state managed in browser memory for the current page-session.

| Field | Type | Required | Validation |
|---|---|---:|---|
| `Role` | string | Yes | `user` or `support`. |
| `Text` | string | Yes | Render as text content, not HTML. |
| `CreatedAtUtc` | string | Yes | ISO timestamp or server-provided timestamp. |
| `Status` | string | Yes | `sending`, `sent`, `failed`, `received`. |

## State Transitions

```text
collapsed -> expanded
expanded + empty submit -> validation-error
expanded + valid submit -> sending
sending + server success -> user sent + support received
sending + server validation error -> validation-error
sending + server/network error -> failed/retryable
expanded -> collapsed -> expanded keeps current page-session history
reload/navigation -> history reset
```

## Database Impact

- **ApplicationDbContext changes**: none.
- **Database project objects**: none.
- **Schema diff**: none.
- **Backfill/data migration**: none.
- **Data retention**: no support message retention in FB-045.

## Privacy Constraints

- Full support message text must not be logged.
- No browser localStorage/sessionStorage persistence for message history in FB-045.
- Any future persistence, bot integration, or streaming transcript retention requires a separate feature/spec.
