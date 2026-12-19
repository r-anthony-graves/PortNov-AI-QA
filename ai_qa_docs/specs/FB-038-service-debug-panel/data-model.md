# Data Model: Runtime debug panel of service messages

## Runtime entities

### ServiceDebugMessage

- `Id`: runtime GUID/string for stable render key.
- `CreatedAtUtc`: UTC timestamp messages.
- `Level`: `Info`, `Warning`, `Error`.
- `Source`: A short technical source such as `Billing.Checkout` or `ChatAi.StructuredData`.
- `Message`: Sanitized text without secrets and redundant PII.
- `Details`: optional sanitized key/value details.
- `RequestPath`: The optional path of the current HTTP request.

## Storage rules

- Storage only in-memory in the Portal process.
- Keyed by normalized login/email of the current user.
- Bounded max messages per login.
- The Restart process clears all messages.
- There is no EF entity, DbSet, Database table, migration or schema sync.

## Live update payload

- `Id`: runtime id messages.
- `CreatedAtUtc`: ISO UTC timestamp.
- `Level`: string severity.
- `Source`: sanitized source.
- `Message`: sanitized text.
- `Details`: sanitized key/value object.
- `RequestPath`: optional sanitized current request path.
