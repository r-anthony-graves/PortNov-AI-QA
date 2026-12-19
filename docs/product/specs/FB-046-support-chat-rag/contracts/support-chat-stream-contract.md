# Contract: Support Chat Streaming

## Browser -> Portal

### POST `/SupportChat/Message`

**Authentication**: required through existing ASP.NET Core Identity session.  
**Antiforgery**: required.  
**Request format**: `multipart/form-data` or `application/x-www-form-urlencoded` from the existing widget form.

Request fields:

| Field | Required | Description |
|-------|----------|-------------|
| `Message` | Yes | User message; server trims, validates non-empty and max length. |
| `CurrentPage` | No | Client-sanitized HTML snapshot of current page; server sanitizes again and truncates to max 65,536 characters before upstream use. |
| `HistoryJson` | No | JSON array of bounded current page-session messages; invalid JSON returns HTTP 400 before streaming starts and before any LiteLLM call. |
| `__RequestVerificationToken` | Yes | Existing antiforgery token. |

Success response:

- HTTP 200
- `Content-Type: text/event-stream`
- Body contains SSE events in this form:

```text
data: {"type":"accepted","createdAtUtc":"2026-06-14T00:00:00Z"}

data: {"type":"token","role":"support","sequence":1,"text":"Hello","createdAtUtc":"2026-06-14T00:00:00Z"}

data: {"type":"completed","role":"support","createdAtUtc":"2026-06-14T00:00:00Z"}
```

Validation failure:

- HTTP 400
- JSON response is allowed before streaming starts:

```json
{
  "error": "Message is required."
}
```

Invalid `HistoryJson` is a validation failure and uses the same HTTP 400 response path; Portal must not call LiteLLM for that request.

Integration failure before useful stream:

```text
data: {"type":"error","code":"ProviderUnavailable","message":"Support chat is temporarily unavailable. Please try again.","createdAtUtc":"2026-06-14T00:00:00Z"}
```

Interrupted stream after one or more tokens:

```text
data: {"type":"interrupted","code":"ProviderStreamInterrupted","message":"Support chat response was interrupted. Please try again.","createdAtUtc":"2026-06-14T00:00:00Z"}
```

## Portal -> LiteLLM

### POST `{Bot__BaseUrl}/v1/chat/completions`

`Bot__BaseUrl` documented implementation value: `http://192.168.0.234:4000`.

Headers:

| Header | Required | Description |
|--------|----------|-------------|
| `Authorization: Bearer <LiteLlm__ApiKey>` | Yes | Server-side secret only. |
| `Content-Type: application/json` | Yes | OpenAI-compatible JSON request. |

Request body:

```json
{
  "model": "support",
  "stream": true,
  "messages": [
    {
      "role": "system",
      "content": "..."
    },
    {
      "role": "user",
      "content": "..."
    }
  ],
  "tools": [
    {
      "type": "file_search",
      "vector_store_ids": ["pgvector-local"]
    }
  ],
  "current_page": "<sanitized html, max 65,536 characters>"
}
```

Provider response:

- OpenAI-compatible streaming `data:` lines.
- `[DONE]` marks final completion.
- Delta text should be read from `choices[0].delta.content`; implementation may also tolerate `choices[0].message.content`.

## Frontend Behavior

1. On submit, client validates message and builds `CurrentPage` bounded to max 65,536 characters after client-side sanitization.
2. Client posts to Portal, not LiteLLM.
3. Client appends one user message for the submit.
4. On `accepted` or first `token`, client creates one support message with status `streaming`.
5. On every `token`, client appends text to the same support message.
6. On `completed`, client marks support message status `received`.
7. On `error` or `interrupted`, client shows inline recoverable error and does not mark partial text as final successful response.

## Forbidden

- Browser-to-LiteLLM requests.
- Logging raw `Message`, full `CurrentPage`, raw provider request/response, API key, cookies, antiforgery token or full request bodies.
- Persisting support-chat messages/current_page/provider payloads to Database, files, localStorage or sessionStorage.
