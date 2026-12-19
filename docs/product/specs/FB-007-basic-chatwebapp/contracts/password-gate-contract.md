# Contract: Password Gate

## Scope

Protected public chat links require password verification before `ChatWebApp` shows chat UI or starts an active transcript session.

## Operation

### VerifyPasswordAsync

Input:

| Field | Type | Required | Rules |
|-------|------|----------|-------|
| `ServerBaseUrl` | string | Yes | Normalized as FB-006 |
| `Identifier` | string | Yes | Normalized as FB-006 |
| `Password` | string | Yes | Plaintext only in request memory; never stored/logged |
| `SessionToken` | string | Yes | Browser session token, hash before storage |

Output:

| Field | Type | Meaning |
|-------|------|---------|
| `Result` | string | `success`, `invalidPassword`, `inactive`, `limitReached`, `notFound`, `error` |
| `SessionId` | Guid? | Present on success |
| `TemplateTitle` | string? | Safe display title |
| `ErrorMessage` | string? | Safe public message |

## Rules

- `notFound`, `inactive`, `limitReached`, `error` do not create an active session.
- `invalidPassword` does not create session and does not increment `OpenCount`.
- `success` creates or returns session through the session service and marks `PasswordGatePassed=true`.
- Password verification uses existing protected representation from `ChatLinks.PasswordHash`.
- Plaintext password must not be logged, persisted or included in diagnostics.
- Repeated failed attempts may be logged as counts/statuses, but no rate limiting is required in FB-007 unless existing infrastructure already provides it.

## UI behavior

- Invalid password keeps user on password gate.
- Error copy does not distinguish between internal details beyond safe states.
- Refresh after successful gate in the same browser session returns to chat UI.
