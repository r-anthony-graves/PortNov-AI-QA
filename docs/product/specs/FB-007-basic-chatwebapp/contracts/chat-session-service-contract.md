# Service Contract: Chat Session

## Scope

Runtime behavior for starting anonymous client sessions and appending transcript messages from `ChatWebApp`.

## Operations

### ResolveEntryAsync

Input:

| Field | Type | Required | Rules |
|-------|------|----------|-------|
| `ServerBaseUrl` | string | Yes | Normalized as FB-006 |
| `Identifier` | string | Yes | Normalized as FB-006 |
| `SessionToken` | string | Yes | Raw browser token, hash before storage |

Output:

| Field | Type | Meaning |
|-------|------|---------|
| `State` | string | `notFound`, `inactive`, `limitReached`, `error`, `passwordGate`, `chat`, `blocked` |
| `SessionId` | Guid? | Present for existing/active/blocked session |
| `TemplateTitle` | string? | Safe display title |
| `Messages` | list | Ordered transcript for current session only |
| `ErrorMessage` | string? | Safe public message |

Rules:

- Does not create session for unavailable states.
- Creates or returns existing active session for unprotected ready link.
- For protected link, returns `passwordGate` unless current browser session already passed gate.
- Does not increment `OpenCount` when returning an existing session.

### StartSessionAsync

Input:

| Field | Type | Required |
|-------|------|----------|
| `ChatLinkId` | Guid | Yes |
| `SessionToken` | string | Yes |
| `PasswordGatePassed` | bool | Yes |

Rules:

- Idempotent for `(ChatLinkId, SessionTokenHash)`.
- Creates `ChatSession` only when link is active and limit is not reached.
- Increments `ChatLinks.OpenCount` once for a newly created session.
- Single-use is treated as effective open limit 1.

### AppendClientMessageAsync

Input:

| Field | Type | Required | Rules |
|-------|------|----------|-------|
| `SessionId` | Guid | Yes | Must belong to current browser session token |
| `MessageBody` | string | Yes | Trimmed non-empty, max length from DB |
| `SessionToken` | string | Yes | Must match stored hash |

Output:

| Field | Type | Meaning |
|-------|------|---------|
| `Accepted` | bool | True when persisted |
| `Messages` | list | Updated ordered transcript |
| `ErrorMessage` | string? | Safe validation/block message |

Rules:

- Reject if session missing, token mismatch, password gate not passed, link inactive, link limit reached or max messages reached.
- On accepted client message, append one `Client` message and one static `System` acknowledgement.
- Assign sequence numbers monotonically and prevent duplicates under repeated submit.
- Update `ChatSession.LastActivityUtc`.
- Do not log message body.

## Static acknowledgement

MVP text should be stable and product-safe, for example:

```text
Thanks, your message was received.
```

Exact copy may be refined during implementation, but it must not imply AI processing is complete.

## Logging

Log event types and safe ids:

- `ChatSessionStarted`
- `ChatMessageAccepted`
- `ChatMessageRejected`
- `ChatSessionBlocked`
- `PasswordGatePassed`
- `PasswordGateFailed`

Do not log plaintext password, raw session token or transcript body.
