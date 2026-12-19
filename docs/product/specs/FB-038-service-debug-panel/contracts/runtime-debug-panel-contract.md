# Runtime Debug Panel Contract

## Configuration

- Setting: `ServiceDebugPanel__LoginPattern`
- Type: optional non-secret string
- Empty/missing: panel disabled for everyone
- Pattern syntax: `*` wildcard, case-insensitive exact matching around wildcards
- Example: `artem.oganesyan*@gmail.com`

## Server-side sink

Feature code can add sanitized debug messages through a shared service:

```csharp
await serviceDebugMessages.AddAsync("Source.Name", "Sanitized message", ServiceDebugMessageLevel.Info);
```

Rules:

- Use short source names.
- Never include secrets, passwords, tokens, raw provider payloads or unnecessary PII.
- Messages are for runtime inspection only and must not be required for business correctness.
- `AddAsync` stores the message in the bounded in-memory buffer and publishes a live update to open debug panels for the same login.

## SignalR live updates

- Hub path: `/hubs/service-debug`
- Client event: `debugMessageAdded`
- Access: authenticated user must match `ServiceDebugPanel__LoginPattern`
- Grouping: server-side group per normalized login hash
- Persistence: none; reconnecting clients see the current in-memory snapshot rendered by the footer component

## Footer component

- Rendered from `Portal/Views/Shared/_Footer.cshtml`.
- Hidden completely when the current authenticated user does not match the login pattern.
- Shows a `Service debug` link and Bootstrap collapse panel when enabled.
- Displays newest messages first with timestamp, level, source and message.
- Shows an empty state when no messages exist.
- Subscribes to the SignalR debug hub and prepends new messages without page reload.
