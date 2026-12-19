# Contract: Sessions pagination

## Route contract

- List route: `GET /ChatSessions`.
- Query parameters:
  - `Status`
  - `ChatTemplateId`
  - `DateFrom`
  - `DateTo`
  - `Page`
  - `PageSize`
- Detail route remains `GET /ChatSessions/{sessionId:guid}`.

## UI behavior

- `Next` is enabled when `Model.HasNextPage` is true.
- `Previous` is enabled when `Model.HasPreviousPage` is true.
- Enabled pagination buttons must navigate to the list route with query parameters and must not return 404.
- Current filters and `PageSize` must be preserved.
- Disabled pagination buttons must remain visually disabled and must not introduce a route that can be mistaken for an active page transition.

## Diagnostics

The FIX-006 UI test records the rendered `Next` href and the final URL/status if navigation fails, plus screenshots/html in the test result directory.
