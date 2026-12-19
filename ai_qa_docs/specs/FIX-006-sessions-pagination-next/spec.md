# Feature specification: Sessions pagination Next

**Feature Branch**: `FIX-006-sessions-pagination-next`
**Created.**: 2026-05-15
**Status**: Closed
**Input description**: "Sessions does not use the Next button in pagination. Returns 404"

## Purpose and boundaries

- **Purpose of the user script**: The authorized chat owner must proceed to the next Portal Sessions page without 404 and without losing selected filters.
- **Outside the region**: Change the design of the Sessions table, realtime SignalR, session details, database scheme, export and business logic statuses.
- **User roles affected**: Authorized user Portal, owner of chat templates/sessions.
- **BRD compliance**: `docs/Product.Name-BRD.md`, dashboard/session management for the chat owner.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-010: Dashboard sessions'.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-006`, closed status 2026-05-15, report source - user defect of the `Next` button in Sessions pagination.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP because the Sessions list is the main operational dashboard for viewing customer conversations.

## Current defect

- **Observable behavior**: In Portal Sessions, the `Next` button in pagination opens page 404.
- **Expected behaviour**: `Next` opens the next page of the Sessions list, saves the current filters and `PageSize`, remains in the authorized dashboard flow.
- **Reproducibility**: It is expected that there are more sessions than the current `PageSize` when the `Next` button is active.
- **Influence on the user/business**: The user cannot view sessions outside the first page through the UI, and the dashboard becomes incomplete.
- **Probable area of failure**: Pagination URL in `Portal/Views/ChatSessions/Index.cshtml` and route contract `Portal/Controllers/ChatSessionsController.cs`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-006-sessions-pagination-next.cs`, filter `FullyQualifiedName~FIX_006_sessions_pagination_next`; before fixing test failed as expected: rendered `NextHref=/ChatSessions/Index?...`, click left to browser error/404.

## UI, navigation and coordination

- **Pages affected**: `Portal/Views/ChatSessions/Index.cshtml`.
- **Shapes affected**: GET filter form remains unchanged.
- **Affected tables/lists**: Sessions table pagination.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the existing `Next` button is fixed.
- **Selected and agreed decision**: Save the current UI and generate a canonical URL for pagination compatible with attribute route `/ChatSessions`.
- **Component style**: Existing INSPINIA/Bootstrap `ibox`, table, `btn btn-white`, Font Awesome icons are preserved.
- **Portal UI Conventions**: Tabs/confirmation dialog/notifications is not applicable; general layout and Bootstrap table/pagination style are retained.

## User scenarios and verification

### User Story 1 - Go to the next page of Sessions (Priority: P1)

The user opens Portal Sessions with more page size and clicks `Next` to see the next page.

**Why is this a priority?**: Currently, the user path breaks down 404 and blocks access to part of the sessions.

**Independent verification**: Playwright seed creates more than 25 owned sessions, opens `/ChatSessions`, presses `Next` and checks URL/status and session visibility from the second page.

**Acceptance scenarios**:

1. **Dano.** The owner has 26 sessions, ** when** he opens `/ChatSessions` and presses `Next`, **then** opens `/ChatSessions?Page=2&PageSize=25` or the equivalent canonical query URL without 404.
2. **Dano.** Sessions filters are applied and there is a second page ** when** the user clicks `Next`, **then** the filters are saved to query string.

### Border cases

- If there is no next page, the button remains visually disabled and should not lead to a 404.
- `Previous` must remain compatible with the same route contract.
- Disabled or missing query parameters continue to normalize in `ChatSessionDashboardFilterViewModel`.

## Requirements

### Functional requirements

- **FR-001**: The active `Next` button in the Sessions list MUST lead to the existing route of the Sessions list.
- **FR-002**: Pagination URL MUST save `Status`, `ChatTemplateId`, `DateFrom`, `DateTo`, `Page` and `PageSize` when specified.
- **FR-003**: The system MUST use the canonical `/ChatSessions` route for the list rather than generate the URL that falls into the 404.
- **FR-004**: `Previous` MUST use the same corrected URL contract.

### Authorization and security

- **AUTH-001**: Access to Sessions remains `[Authorize]` and owner-scoped.
- **AUTH-002**: State-changing POST/CSRF is not affected.
- **AUTH-003: Identity APIs don't change.

### Data and models

- **Substances**: Existing `ChatSession`, `ChatTemplate`, `ChatLink` are used.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via EF Core.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: The existing `Session dashboard list opened` continues to log Page/PageSize without PII; no new events are required.
- **User errors**: 404 must disappear for the valid `Next` button; individual notification flows do not change.
- **Developer/operational errors**: UI regression saves screenshot/html diagnostics when failed.

## Criteria for success

- **SC-001**: Playwright test `FIX_006_sessions_pagination_next` passes and confirms that `Next` does not return 404.
- **SC-002**: After `Next`, the second page session and summary `Showing 26-26 of 26 sessions` for seed 26/page size 25 are visible.
- **SC-003**: Existing FB-010 dashboard tests and relevant `Portal.Tests` remain green.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatSessionDashboard"`.
- **UI checks**: `Portal.UiTests/FIX-006-sessions-pagination-next.cs`, desktop viewport, active `Next`, canonical route, second-page row visible.
- **Pre-fix UI Verification for Bugfix**: Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_006_sessions_pagination_next` before production fix and record fail/diagnostic trace in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: Repeat the same filter after correction; wait for pass.
- **Launching UI tests**: According to the project standard: check `GET http://localhost:64921/Chats`; if the Portal is not running, pick up `docker compose -f Util/docker-compose.yml up --build -d`, wait for `/Chats`, run the UI test, then stop the compose if it was raised only for the test.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Not applicable.

## Assumptions

- `PORTAL_UI_BASE_URL` indicates Portal, fallback `http://localhost:64921`.
- The UI test can see owned sessions through existing `ApplicationDbContext` and `PORTAL_UI_DATABASE_CONNECTION_STRING`.
- The patch does not change the owner scope query and does not disclose other users' sessions.
