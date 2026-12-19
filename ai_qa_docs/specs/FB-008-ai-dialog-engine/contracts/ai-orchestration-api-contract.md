# Contract: Portal-hosted AI Orchestration API

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Purpose

`ChatWebApp` uses this backend boundary to submit a client message and receive a streamed AI reply. `ChatWebApp` never calls LiteLLM directly.

## Endpoint

```http
POST /api/chat-sessions/{sessionId}/messages/stream
Content-Type: application/json
Accept: text/event-stream
```

Route names may be adjusted to match existing Portal API style, but the behavior below is required.

## Request

```json
{
  "sessionToken": "browser-session-token",
  "messageBody": "Client text",
  "clientMessageId": "optional-idempotency-key"
}
```

Rules:

- `sessionId` must identify an existing active public chat session.
- `sessionToken` is verified server-side and must not be logged raw.
- `messageBody` is required and validated using existing message rules.
- `clientMessageId` or equivalent idempotency key should suppress duplicate submits.

## Stream Events

Transport may be Server-Sent Events, chunked JSON lines, or another standard ASP.NET Core streaming mechanism chosen in implementation. The event vocabulary must remain equivalent.

### `accepted`

Message accepted and AI run created.

```json
{
  "type": "accepted",
  "sessionId": "guid",
  "clientMessageId": "guid",
  "aiRunId": "guid"
}
```

### `token`

One streamed token/chunk from backend relay.

```json
{
  "type": "token",
  "aiRunId": "guid",
  "text": "partial text",
  "sequence": 1
}
```

Rules:

- Tokens/chunks are display text only.
- No provider secrets or internal prompt text are sent.

### `state`

Optional field/validation/session state update.

```json
{
  "type": "state",
  "aiRunId": "guid",
  "fieldStates": [
    {
      "fieldKey": "email",
      "state": "Collected"
    }
  ],
  "sessionState": "AwaitingClient"
}
```

Rules:

- No raw PII values are required in UI state events unless explicitly needed for public client feedback.

### `completed`

AI stream finalized and assistant message persisted.

```json
{
  "type": "completed",
  "aiRunId": "guid",
  "assistantMessageId": "guid",
  "sessionState": "AwaitingClient",
  "isSessionCompleted": false
}
```

### `error`

Recoverable or terminal error visible to `ChatWebApp`.

```json
{
  "type": "error",
  "aiRunId": "guid",
  "code": "ProviderUnavailable",
  "message": "The assistant is temporarily unavailable. Please try again."
}
```

### `interrupted`

Stream ended before final completion.

```json
{
  "type": "interrupted",
  "aiRunId": "guid",
  "message": "The response was interrupted. Please try again."
}
```

## Backend Behavior

- Persist client message before starting provider call.
- Create `ChatSessionAiRun` with `Requested`, then `Streaming` after provider stream starts.
- Relay tokens as they arrive from LiteLLM.
- Do not persist a finalized assistant message until final provider completion.
- On final completion, persist assistant message, parse/extract field candidates, validate server-side, update field state and completion state.
- On interrupted stream, record interrupted AI run and do not count partial response as finalized.

## Security

- Endpoint is public-session scoped, not Identity scoped.
- It must validate the browser session token and session ownership through DB state.
- It must not return owner id, password metadata, provider key, raw prompt, stack traces or internal exception details.
- State-changing handler must use antiforgery or equivalent approved public-session protection.
