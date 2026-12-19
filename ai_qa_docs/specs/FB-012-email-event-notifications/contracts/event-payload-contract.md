# Contract: Shared Event Payload And Placeholders

## Purpose

FB-012 email templates and FB-013 webhook POST bodies use the same event payload dictionary. FB-012 must not introduce email-only event keys that cannot be reused by webhook delivery.

## Event Types

| Event key | Display name | Occurrence key |
|-----------|--------------|----------------|
| `ChatStarted` | `Chat Started` | `session:{sessionId}:started` |
| `ChatCompleted` | `Chat Completed` | `session:{sessionId}:completed` |
| `ChatAbandoned` | `Chat Abandoned / Inactivity Timeout` | `session:{sessionId}:abandoned` |
| `AttachmentUploaded` | `Attachment Uploaded` | `session:{sessionId}:attachment:{attachmentId}` |
| `OperatorAttentionNeeded` | `Operator Attention Needed` | `session:{sessionId}:operator-attention:{sourceId}` |
| `ChatFailed` | `Chat Failed` | `session:{sessionId}:failed` |

## Fixed Placeholders

- `{{event.name}}`
- `{{event.key}}`
- `{{event.occurredUtc}}`
- `{{chat.title}}`
- `{{session.id}}`
- `{{session.status}}`
- `{{session.startedUtc}}`
- `{{session.completedUtc}}`
- `{{session.lastActivityUtc}}`
- `{{session.ownerPortalUrl}}`
- `{{session.collectedDataJson}}`
- `{{attachment.id}}`
- `{{attachment.fileName}}`
- `{{attachment.contentType}}`
- `{{failure.category}}`

## Dynamic Collected Data Placeholders

Top-level fields from `ChatSessionStructuredDataState.BusinessDataJson` are exposed as:

```text
{{data.fieldName}}
```

Rules:

- `fieldName` matches a top-level JSON property name.
- Missing values render as empty string or a safe fallback.
- Nested JSONPath is not part of FB-012.
- Values are encoded/sanitized according to email body format.

## Payload Shape For Services

```json
{
  "event": {
    "key": "ChatCompleted",
    "name": "Chat Completed",
    "occurredUtc": "2026-05-17T18:00:00Z",
    "occurrenceKey": "session:{sessionId}:completed"
  },
  "chat": {
    "templateId": "uuid",
    "title": "Example chat"
  },
  "session": {
    "id": "uuid",
    "status": "Completed",
    "startedUtc": "2026-05-17T17:55:00Z",
    "completedUtc": "2026-05-17T18:00:00Z",
    "lastActivityUtc": "2026-05-17T18:00:00Z",
    "ownerPortalUrl": "https://portal.example/ChatSessions/Details/uuid",
    "collectedDataJson": "{\"customerName\":\"Alex\"}"
  },
  "attachment": {
    "id": "uuid-or-null",
    "fileName": "masked-or-safe-name",
    "contentType": "application/pdf"
  },
  "failure": {
    "category": "ProviderFailed"
  },
  "data": {
    "customerName": "Alex"
  }
}
```

## Security Rules

- Public chat link passwords are never included.
- Raw provider/internal exception details are never included.
- Owner portal URL must require authenticated owner access.
- Full payload is not logged.
