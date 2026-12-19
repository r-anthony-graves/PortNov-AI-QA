# Research: Debug Panel copy all messages

## Decisions

- **Use native browser clipboard API with fallback**: `navigator.clipboard.writeText` is the modern path on localhost/secure contexts; hidden textarea fallback covers restricted contexts without adding the `clipboard.js` dependency from UILib.
- **Use existing Portal notifications for result feedback**: `window.Portal.notify` is already the project convention for operation results. Copy success/failure is a lightweight client-side operation, so no modal/confirmation is needed.
- **Copy rendered DOM, not server data**: all content is already sanitized and access-gated by `ServiceDebugPanel__LoginPattern`; reading DOM avoids new endpoints and keeps debug data runtime-only.
- **Use `UILib/clipboard.html` and `UILib/buttons.html` as UI references**: they match existing INSPINIA button language (`btn btn-white`, Font Awesome copy icon) without introducing new dependencies.

## Rejected Alternatives

- **Server-side export endpoint**: rejected because it would add auth/API surface and persistence-like semantics for a client-only convenience.
- **JSON export**: rejected for this bugfix because owner requested clipboard copy; human-readable plain text is enough and safer for quick diagnostics.
- **Adding clipboard.js**: rejected because Portal already has enough browser support and project rules avoid new frontend dependencies for small interactions.
