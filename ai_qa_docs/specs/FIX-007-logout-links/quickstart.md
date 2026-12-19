# Quickstart: Logout links

## Pre-fix UI evidence

- Date: 2026-05-17
- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_007_logout_links`
- Expected before fix: failing diagnostic because topbar logout action resolves to current `Chats/Edit` route with `page=/` or sidebar dropdown logout is still `href="#"` instead of a POST logout form.
- Result: failed as expected. Rendered topbar action:
  `/Identity/Account/Logout?returnUrl=%2FChats%2FEdit%3Fpage%3D%252F`, which would sign out and then redirect back to the broken `/Chats/Edit?page=%2F` route. First diagnostic run also confirmed `User settings -> Logout` was `href="#"` and not a POST logout form.
- Artifacts:
  - `Portal.UiTests/TestResults/FIX-007-logout-links/20260517-025154-LogoutEntryPoints_UsePostRouteAndSignOutWithout404`
  - Earlier dropdown-focused diagnostic: `Portal.UiTests/TestResults/FIX-007-logout-links/20260517-025052-LogoutEntryPoints_UsePostRouteAndSignOutWithout404`

## Post-fix checks

- Date: 2026-05-17.
- `dotnet build Portal/Portal.csproj` - passed; existing Portal nullable warnings only.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Logout"` - passed, 1/1; existing unrelated test-project nullable warnings only.
- `docker compose -f Util/docker-compose.yml up --build -d` - passed for refreshed Portal/ChatWebApp images; existing Portal nullable warnings only.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_007_logout_links` - passed, 1/1.
- `docker compose -f Util/docker-compose.yml down` - completed after UI verification.

## Environment

1. Check `http://localhost:64921/Chats`.
2. If Portal is not running, use `docker compose -f Util/docker-compose.yml up --build -d`.
3. Use `PORTAL_UI_BASE_URL` when Portal is not at `http://localhost:64921`.
4. Stop compose only if this workflow started it.

## Database and config

- Database schema changes: not applicable.
- `.env.example` changes: not applicable.
