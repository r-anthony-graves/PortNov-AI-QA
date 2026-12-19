# Research: Sessions pagination Next

## Decision: reproduce via real Portal Sessions UI

- **Rationale**: The reported symptom is a user-visible 404 after clicking the rendered `Next` link, so the safest pre-fix trace is a browser test that captures the actual href, response status and destination URL.
- **Rejected alternatives**: Unit-only route generation checks would not prove the rendered Razor href or authenticated navigation behavior.

## Finding: `Url.Action` emits the conventional `/ChatSessions/Index` path

- **Evidence**: Pre-fix UI test rendered `NextHref=/ChatSessions/Index?ChatTemplateId=...&Page=2&PageSize=25`; clicking it produced browser error/404 because `ChatSessionsController` is attribute-routed as `[Route("ChatSessions")]` + `[HttpGet("")]`.
- **Implication**: Pagination URL generation must target the canonical attribute route path `/ChatSessions` directly or use a route-compatible helper that does not append `Index`.

## Decision: keep canonical list route `/ChatSessions`

- **Rationale**: `ChatSessionsController` already exposes `[HttpGet("")]` under `[Route("ChatSessions")]`; detail routes use `/ChatSessions/{sessionId:guid}`. Pagination should stay on the list route with query parameters.
- **Rejected alternatives**: Moving Sessions to a new action path would break existing navigation and user bookmarks.

## Decision: no data/schema change

- **Rationale**: The bug is URL/navigation behavior. Existing query service already supports `Page` and `PageSize`; no EF model or Database object change is required.
- **Rejected alternatives**: Changing pagination data retrieval would add risk without addressing the 404 route.
