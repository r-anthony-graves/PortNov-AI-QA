# Contract: Debug Panel copy all messages

## DOM Contract

- Footer root remains `[data-testid='fb038-service-debug']`.
- Toggle remains `[data-testid='fb038-service-debug-toggle']` and visible text changes to `Debug Panel`.
- Expanded panel remains `[data-testid='fb038-service-debug-panel']`.
- Copy button is `[data-testid='fix015-debug-copy-all']`.
- Message list remains `[data-testid='fb038-service-debug-list']`.
- Individual messages remain `.portal-service-debug-message`.

## Button Contract

- Button text: `Copy all messages to clipboard`.
- Icon: `fa fa-copy`.
- Disabled state: disabled when there are no rendered messages; enabled when at least one message exists, including after live message append.
- Success result: calls `window.Portal.notify({ type: 'info', ... })` when available.
- Failure result: calls `window.Portal.notify({ type: 'error', ... })` when available.

## Clipboard Text Contract

For each rendered message, copied text includes:

```text
[Level] yyyy-MM-dd HH:mm:ss UTC | Source | /optional/path
Message text
detailKey: detailValue
```

Messages are separated by a blank line. The format is intentionally plain text and not a stable external API.
