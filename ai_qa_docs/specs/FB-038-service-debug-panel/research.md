# Research: Runtime debug panel of service messages

## Solution 1: Access to wildcard pattern

**Decision**: `ServiceDebugPanel__LoginPattern` supports `*` as a wildcard and compares case-insensitive to authenticated login/email..

**Reason.**: The owner requested a `artem.oganesyan*@gmail.com` template; the regex in `.env` would be less safe and less friendly.

**Overruled.**: DB-backed permissions and roles because the request explicitly requires a `.env` and runtime-only mechanism.

## Decision 2: bounded in-memory storage

**Decision**: Messages are stored in process memory, separately by normalized login/email, with the maximum number of messages per login.

**Reason.**: The mechanism is needed for local/operational runtime debug, not for audit or analytics.

**Overruled.**: SQL tables, file logs, browser localStorage because they violate runtime-only boundaries.

## Solution 3: footer ViewComponent

**Decision**: Shared ViewComponent renders from `_Footer.cshtml`; if access is turned off, it returns an empty markup.

**Reason.**: The component remains reusable, does not require controller action, and is available on all pages with the current layout.

**Overruled.**: A separate page, sidebar item, modal/drawer, because owner prompt has already chosen footer link + inline expansion.

## Decision 4: separate SignalR debug ZZXPH0Z

**Decision**: use the existing SignalR stack Portal, but highlight a separate hub `/hubs/service-debug` and a group based on normalized login hash.

**Reason.**: live debug updates should not be mixed with chat session realtime events and should not require DB-backed subscriptions.

**Overruled.**: polling footer endpoint because it reflects server-side events and creates unnecessary queries; reuse of `ChatSessionHub` because its groups and authorization are tied to chat/session owner scenarios.
