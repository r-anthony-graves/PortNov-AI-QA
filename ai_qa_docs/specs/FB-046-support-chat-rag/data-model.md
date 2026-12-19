# Data Model: RAG support bot

FB-046 does not add persistent entities, EF Core models, Database tables, columns, indexes or seed data. All models below are runtime DTOs/view models and request/stream contracts.

## SupportChatStreamRequestViewModel

Runtime request accepted by Portal from the support-chat widget.

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `Message` | string | Yes | Trimmed, non-empty, max 1000 characters. |
| `CurrentPage` | string | No | Sanitized client-side, then server-side bounded/sanitized; max 65,536 characters after sanitization/truncation. |
| `HistoryJson` | string | No | JSON array of bounded current page-session support-chat messages; invalid JSON produces HTTP 400 validation response before streaming starts and before any LiteLLM call. |

## SupportChatHistoryItem

Runtime-only history item from the current widget page-session.

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `Role` | string | Yes | `user` or `support`; unknown roles ignored. |
| `Text` | string | Yes | Trimmed, non-empty, bounded per message. |
| `Sequence` | int | No | Used only for ordering if supplied; otherwise request order. |

Rules:

- Use only recent bounded history (for example last 20 items) to control prompt size.
- Do not include DOM HTML, tokens or provider payload in history.
- History is not persisted beyond current page-session.

## SupportChatStreamEventViewModel

Server-sent event payload emitted by Portal to the widget.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `Type` | string | Yes | `accepted`, `token`, `completed`, `error`, `interrupted`. |
| `Role` | string | No | `support` for assistant stream events. |
| `Sequence` | int | No | Token/chunk sequence for `token` events. |
| `Text` | string | No | Displayable chunk text for `token` events. |
| `Code` | string | No | Stable error/interruption code. |
| `Message` | string | No | User-safe recoverable message; no raw upstream error. |
| `CreatedAtUtc` | DateTimeOffset | Yes | Server timestamp for the event. |

State transitions:

```text
accepted -> token* -> completed
accepted -> token* -> interrupted
accepted -> error
error
```

UI state rules:

- `accepted`: user message is considered submitted and a support placeholder can be created.
- `token`: append/update one support message, status `streaming`.
- `completed`: mark the support message `received`.
- `interrupted`: mark the partial support message `interrupted` and show recoverable inline error.
- `error`: do not mark partial content as a successful final response.

## BotOptions

Runtime configuration resolved from environment/configuration.

| Field | Source | Required | Default/Fallback |
|-------|--------|----------|------------------|
| `BaseUrl` | `Bot__BaseUrl` / `Bot:BaseUrl` | Yes after fallback | `LiteLlm__BaseUrl` / `LiteLlm:BaseUrl`; documented value `http://192.168.0.234:4000`. |
| `Model` | `Bot__Model` / `Bot:Model` | Yes | `support`. |
| `ApiKey` | `LiteLlm__ApiKey` / `LiteLlm:ApiKey` | Yes for real provider calls | No default; secret. |

Validation:

- `BaseUrl` must be absolute HTTP/HTTPS and normalized without trailing slash.
- `Model` must be non-empty; expected support value is `support`.
- `ApiKey` must never be logged or returned to the browser.

## SupportBotRequest

Portal-to-LiteLLM OpenAI-compatible JSON body.

| Field | Type | Required | Value |
|-------|------|----------|-------|
| `model` | string | Yes | `BotOptions.Model`, expected `support`. |
| `stream` | bool | Yes | `true`. |
| `messages` | array | Yes | system prompt, bounded history, current user message. |
| `tools` | array | Yes | `[{ "type": "file_search", "vector_store_ids": ["pgvector-local"] }]`. |
| `current_page` | string | Yes | Sanitized/bounded HTML snapshot, max 65,536 characters. |

## SupportBotMessage

Provider message item.

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `role` | string | Yes | `system`, `user`, or `assistant`. |
| `content` | string | Yes | Non-empty after trim. |

## Database Impact

- `Database/`: no changes.
- `Portal/Data/ApplicationDbContext.cs`: no changes.
- No schema compare/sync required.
- No backfill or data retention migration required.
