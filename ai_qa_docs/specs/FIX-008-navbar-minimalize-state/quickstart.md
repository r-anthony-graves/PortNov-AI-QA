# Quickstart: Navbar-minimalize state

## Pre-fix UI evidence

- Date: 2026-05-17
- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_008_navbar_minimalize_state`
- Expected before fix: failing diagnostic after sidebar navigation because `body.mini-navbar` is not restored on the destination page and `collapse_menu` is not saved as `on`.
- Result: failed as expected. After clicking `navbar-minimalize` and navigating
  from `/Chats` to `/ChatSessions`, the destination page rendered
  `BodyClasses=skin-2 pace-done`, `CollapseMenu=off`, and
  `IconClasses=fa fa-bars`; `body.mini-navbar` was not restored.
- Artifacts:
  - `Portal.UiTests/TestResults/FIX-008-navbar-minimalize-state/20260517-031306-NavbarMinimalize_PersistsCollapsedStateAcrossSidebarNavigationAndUpdatesIcon`

## Post-fix checks

- Date: 2026-05-17.
- `dotnet build Portal/Portal.csproj` - passed, latest run 0 warnings/0 errors.
- Initial post-fix UI attempt before refreshing the running compose app still hit
  the stale pre-fix runtime and failed with the same `fa-bars`/`CollapseMenu=off`
  diagnostic.
- `docker compose -f Util/docker-compose.yml ps` - existing `portal` and
  `chatwebapp` services were already running.
- `docker compose -f Util/docker-compose.yml up --build -d` - passed; refreshed
  the existing compose runtime so `/Chats` served the updated Razor/JS assets.
  Release compose build emitted existing Portal nullable warnings only.
- Readiness check `http://localhost:64921/Chats` - `HTTP 200`.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_008_navbar_minimalize_state` - passed, 1/1.
- `Portal.Tests` backend regression - not applicable; no controller/service/data
  behavior changed.

## Environment

1. Check `http://localhost:64921/Chats`.
2. If Portal is not running, use `docker compose -f Util/docker-compose.yml up --build -d`.
3. Use `PORTAL_UI_BASE_URL` when Portal is not at `http://localhost:64921`.
4. Stop compose only if this workflow started it.

For FIX-008 the compose stack was already running before verification, so it was
refreshed in place and left running.

## Database and config

- Database schema changes: not applicable.
- `.env.example` changes: not applicable.
