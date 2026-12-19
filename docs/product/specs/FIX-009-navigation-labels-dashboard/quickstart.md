# Quickstart: Navigation labels and Dashboard

## Pre-fix UI evidence

- Date: 2026-05-17
- Command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_009_navigation_labels_dashboard`
- Expected before fix: failing diagnostic because sidebar does not contain `Dashboard`, uses stale labels/icons for chat templates/sessions/templates, and `/Home/Main` still shows `INSPINIA .NET Core 3.0 Seed Project`.
- Result: failed as expected. The rendered sidebar showed
  `Labels=[Chat Templates, Templates, Sessions]` with nav items
  `Chat Templates|fa fa-comments|/Chats`,
  `Templates|fa fa-envelope|/Templates`,
  `Sessions|fa fa-list-alt|/ChatSessions`; the home screen heading was
  `INSPINIA .NET Core 3.0 Seed Project`, and `Dashboard` was missing.
- Artifacts:
  - `Portal.UiTests/TestResults/FIX-009-navigation-labels-dashboard/20260517-035525-SidebarNavigation_UsesRenamedLabelsIconsAndDashboardHome`

## Post-fix checks

- Date: 2026-05-17.
- `dotnet build Portal/Portal.csproj` - passed, 38 existing nullable warnings, 0 errors.
- `docker compose -f Util/docker-compose.yml up --build -d` - passed; refreshed the Portal/ChatWebApp compose runtime after Razor changes. Release compose build emitted existing Portal nullable warnings only.
- Readiness check `http://localhost:64921/Chats` - `HTTP 200`.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_009_navigation_labels_dashboard` - passed, 1/1.
- Adjacent sidebar label regression:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_008_navbar_minimalize_state|FullyQualifiedName~FB010_SessionDashboard"` - passed, 4/4.
- `Portal.Tests` backend regression - not applicable; no controller/service/data behavior changed.
- `docker compose -f Util/docker-compose.yml down` - passed; stopped the stack because this workflow started it only for UI verification.
- Final implementation commit - `9722a33` (`fix(FIX-009): navigation-labels-dashboard`).

## Environment

1. Check `http://localhost:64921/Chats`.
2. If Portal is not running, use `docker compose -f Util/docker-compose.yml up --build -d`.
3. Use `PORTAL_UI_BASE_URL` when Portal is not at `http://localhost:64921`.
4. Stop compose only if this workflow started it.

For FIX-009 the compose stack was started by this workflow and stopped after
post-fix verification.

## Database and config

- Database schema changes: not applicable.
- `.env.example` changes: not applicable.
