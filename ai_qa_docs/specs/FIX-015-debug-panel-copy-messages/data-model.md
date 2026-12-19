# Data Model: Debug Panel copy all messages

No EF Core, Database project, or persistence changes are required.

## Existing Runtime Model

- `ServiceDebugMessage`: existing runtime-only record with created timestamp, level, source, message text, details and optional request path.
- `ServiceDebugPanelViewModel`: existing Razor view model with login, messages and SignalR hub path.

## Client-Side Copy Shape

The copy action derives a plain-text snapshot from rendered `.portal-service-debug-message` elements:

- metadata line: level, timestamp, source and optional request path;
- message line: visible message text;
- details lines: `key: value`;
- blank line between messages.

The snapshot is not stored, sent to the server or written to the database.
