# Quickstart: FB-056 Dashboard Abandoned sessions KPI

## Preconditions

- Current branch: `FB-056-dashboard-abandoned-sessions`.
- Active feature context: `.specify/feature.json` points to `specs/FB-056-dashboard-abandoned-sessions`.
- FB-055 abandoned lifecycle behavior remains unchanged and is not part of this implementation.

## Build

```powershell
dotnet build Portal.sln --no-restore
```

## Backend Tests

Run the focused Dashboard tests for FB-056 and related Dashboard analytics coverage:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB056|DashboardAnalytics"
```

Expected coverage:

- `Abandoned sessions` percent/count uses the same started-session denominator as `Completion rate`.
- Zero abandoned sessions shows `0%`.
- No started sessions uses no-data/unknown state.
- Owner scope excludes foreign sessions.
- `Median time` is no longer part of the top KPI row model/render contract.

## UI Readiness

Check the standard Portal UI readiness URL:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running, start the compose stack:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds before running UI tests.

## UI Tests

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB056
```

Expected UI assertions:

- Top KPI order: `Completion rate`, `Abandoned sessions`, `Active chats`, `Average time`.
- `Abandoned sessions` shows percent as the primary value.
- `Abandoned sessions` shows count/total as secondary text.
- `Median time` is absent from the top KPI row.
- Desktop and mobile viewports have no incoherent overlap or horizontal overflow.
- Feature-specific tests use `Portal.UiTests/UiBrowserLauncher.cs` and do not call `playwright.Chromium.LaunchAsync(...)` directly.

If the compose stack was started only for this test run, stop it after tests:

```powershell
docker compose -f Util/docker-compose.yml down
```

## UI/Reference Check

- Verify Dashboard still uses existing `wrapper wrapper-content`, Bootstrap grid, `ibox` metric cards and Font Awesome icon conventions.
- Verify `UILib/metrics.html` remains the relevant reference for compact KPI cards.
- Verify no new tabs, modal dialogs, confirmation dialogs or notification behavior were introduced.

## Database and Configuration Checks

FB-056 should not change Database project, EF schema, runtime settings or environment files.

Check before finalizing:

```powershell
git diff -- Database .env.example
```

Expected: no FB-056 changes in `Database/` or `.env.example`.

## Backlog Closeout

After successful implementation and verification:

1. Update only `docs/Feature-Backlog.md` item `FB-056` from `[ ]` to `[x]`.
2. Re-run relevant checks if the closeout edit is part of the final working tree.
3. Include the closeout edit in the final commit.

If implementation is blocked, keep `FB-056` open and document blocker/residual risk in the final report.

## Actual Verification Results - 2026-06-25

- Backend tests: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB056|DashboardAnalytics"` passed, 11/11 tests.
- Build: `dotnet build Portal.sln --no-restore` was executed and failed in the dotnet CLI on `Database/Database.sqlproj` because the SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets` is not available to dotnet CLI in this environment. Visual Studio MSBuild fallback succeeded for the full solution: `MSBuild.exe Portal.sln /t:Build /p:Restore=false /m`, 0 warnings, 0 errors.
- UI readiness: `http://localhost:64921/Chats` was initially unavailable. `docker compose -f Util/docker-compose.yml up --build -d` was attempted but Docker Desktop daemon was not running. Portal was started through the documented local fallback on `http://localhost:64921` against the local SQL Server, then stopped after the UI test run.
- UI tests: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB056` passed, 2/2 tests.
- Database/config/runtime scope: no FB-056 diffs in `Database/`, `.env.example`, `ChatWebApp/` or `Portal/Services/EventNotifications/AbandonedSessionEventScanner.cs`.
- Playwright launch contract: `Portal.UiTests/FB-056-dashboard-abandoned-sessions.cs` uses `UiBrowserLauncher.LaunchAsync(...)` and has no direct `playwright.Chromium.LaunchAsync(...)` call.
