# Quickstart: FIX-093 Quick Setup calendar client timezone

## Pre-fix UI reproduction

1. Verify Portal is reachable at `http://localhost:64921/Chats`; if needed start the stack from `Util/docker-compose.yml`.
2. Run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_093_quick_setup_calendar_client_timezone
```

Expected pre-fix result: fail because the created Quick Setup calendar stores server-local `Etc/UTC` instead of browser timezone `America/Los_Angeles`.

## Post-fix verification

Run the same UI test and focused backend tests:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FullyQualifiedName~QuickSetup"
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_093_quick_setup_calendar_client_timezone
```

Expected post-fix result: the created Quick Setup calendar stores `America/Los_Angeles`, and setup still produces a Chat Template plus default public link.

## Results

- 2026-08-14 pre-fix UI:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_093_quick_setup_calendar_client_timezone`
  failed as expected. The Quick Setup UI completed artifact creation, but the
  persisted calendar timezone was `Etc/UTC` instead of expected
  `America/Los_Angeles`.
- 2026-08-14 focused backend Quick Setup:
  `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FullyQualifiedName~QuickSetup"`
  passed `30/30`.
- 2026-08-14 post-fix UI:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_093_quick_setup_calendar_client_timezone`
  passed `1/1` after compose rebuild. The created calendar stored
  `America/Los_Angeles`.
- 2026-08-14 builds:
  `dotnet build Portal/Portal.csproj --no-restore` passed `0 warnings/0 errors`;
  `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` passed
  `0 warnings/0 errors`;
  Visual Studio MSBuild
  `Database/Database.sqlproj /restore:false` passed `0 warnings/0 errors`.
- 2026-08-14 guard checks: no `.env.example` changes, no Database SQL security
  bindings, browser-launch guard clean except README policy text, and Util
  compose stack was stopped after UI tests.
