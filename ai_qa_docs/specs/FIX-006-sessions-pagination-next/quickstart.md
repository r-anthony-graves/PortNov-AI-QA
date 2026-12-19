# Quickstart: Sessions pagination Next

## Pre-fix UI evidence

- Date: 2026-05-15
- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_006_sessions_pagination_next`
- Expected before fix: failing diagnostic because clicking `Next` from `/ChatSessions` reaches a 404 or a non-canonical URL instead of page 2.
- Result: failed as expected. Rendered `NextHref=/ChatSessions/Index?ChatTemplateId=47d57f86-d15d-4602-88d4-13490f890430&Page=2&PageSize=25`; after click browser ended at `chrome-error://chromewebdata/` because `/ChatSessions/Index` is not a valid `ChatSessionsController` route.
- Artifacts:
  - `Portal.UiTests/TestResults/FIX-006-sessions-pagination-next/20260515-215023-NextButton_OpensSecondSessionsPageWithout404`
  - Non-defect test-wait calibration artifact: `Portal.UiTests/TestResults/FIX-006-sessions-pagination-next/20260515-214902-NextButton_OpensSecondSessionsPageWithout404`

## Post-fix checks

- Date: 2026-05-15
- `dotnet build Portal/Portal.csproj` - passed; existing nullable warnings only.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatSessionDashboard"` - passed, 15/15; existing test-project nullable warnings only.
- `docker compose -f Util/docker-compose.yml up --build -d` - passed for refreshed Portal/ChatWebApp images; existing Portal nullable warnings only.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_006_sessions_pagination_next` - passed, 1/1.
- Existing adjacent UI regression:
  - Initial `FullyQualifiedName~FB010_SessionDashboard` run surfaced stale `networkidle` waits on the realtime Sessions page, not a product regression.
  - Updated `Portal.UiTests/FB-010-session-dashboard.cs` to wait for `DOMContentLoaded` on Sessions navigations and concrete UI assertions.
  - `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB010_SessionDashboard` - passed, 3/3.
- `docker compose -f Util/docker-compose.yml down` - completed after UI verification.

## Environment

1. Check `http://localhost:64921/Chats`.
2. If Portal is not running, use `docker compose -f Util/docker-compose.yml up --build -d`.
3. Use `PORTAL_UI_BASE_URL` when Portal is not at `http://localhost:64921`.
4. Stop compose only if this workflow started it.

## Database and config

- Database schema changes: not applicable.
- `.env.example` changes: not applicable.
