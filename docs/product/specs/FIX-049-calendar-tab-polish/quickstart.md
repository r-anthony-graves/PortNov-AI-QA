# Quickstart: FIX-049 Calendar tab polish

## Pre-fix UI trace

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_049_calendar_tab_polish
```

Expected pre-fix result: fail before production code changes because current FB-054 UI still has `Month` tab after `View`, `View` label, non-default Month tab, military/duplicate event time, fade/modal close/source/read-only copy.

Actual pre-fix result (2026-06-24): failed as expected.

Failure:

```text
Locator expected to have text 'Calendar'
But was: 'View'
Locator("#calendar-detail-tabs").First.Locator("li").First.Locator("a")
```

This captures the owner-reported defect before production code changes: calendar details still show `View` as the first tab and do not default to `Calendar`.

## Post-fix UI trace

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_049_calendar_tab_polish
```

Expected post-fix result: pass.

Actual post-fix result (2026-06-24): passed, 1/1.

## Regression checks

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB054
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FB054
rg -n "playwright\\.Chromium\\.LaunchAsync|Chromium\\.LaunchAsync" Portal.UiTests -g "!UiBrowserLauncher.cs" -g "!README.md"
git status --short Database Portal/Data .env.example ChatWebApp
```

Actual regression results (2026-06-24):

- `dotnet build Portal/Portal.csproj --no-restore`: passed with existing nullable warnings.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FB054`: passed 4/4.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FB054`: passed 2/2.
- Feature-specific Playwright launch scan excluding `UiBrowserLauncher.cs` and `README.md`: no matches.
- `git status --short Database Portal/Data .env.example ChatWebApp`: no unexpected changes.

## Environment notes

- Check readiness at `http://localhost:64921/Chats` before UI tests.
- If Docker compose is unavailable, use `dotnet run --project Portal/Portal.csproj --no-launch-profile --no-restore`.
- If the Windows DataProtection key-ring path is restricted, use `DataProtection__KeysPath=.dotnet-cli-home/dataprotection-keys`.
- If Playwright bundled Node is blocked by the sandbox, rerun UI tests with unsandboxed runtime access.
- Docker Desktop was unavailable locally (`dockerDesktopLinuxEngine` pipe missing), so Portal was started through the documented `dotnet run` fallback.

## Closeout

- Close `docs/Bug-Backlog.md` item `FIX-049` only after pre/post trace, build/regression checks and no schema/env changes.
- Final commit must be on branch `FIX-049-calendar-tab-polish` with only FIX-049 files.
