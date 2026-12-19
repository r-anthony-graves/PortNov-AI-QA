# Quickstart: FIX-057 User Templates table

## Pre-fix Trace

2026-07-06:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_057_user_template_table"
```

Result: failed as expected before production fix.

Observed failure:

```text
Locator expected to have count '0'
But was: '1'
waiting for Locator("select[data-user-prompt-template-list]")
```

Earlier Debug test run was blocked by a local `Portal.dll` file lock from a
stopped IIS Express/Visual Studio process. Portal was then started through:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Readiness check: `http://localhost:64921/Chats` returned HTTP 200.

## Post-fix Verification

2026-07-06:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Result: passed, 37 existing nullable warnings, 0 errors.

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB060"
```

Result: passed, 10/10, with existing test-project nullable warnings.

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Result: Portal and ChatWebApp images rebuilt and containers restarted. Portal
release build inside compose passed with existing nullable warnings. Readiness
check: `http://localhost:64921/Chats` returned HTTP 200.

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_057_user_template_table"
```

Result: passed, 1/1.

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_060_system_user_templates"
```

Result: passed, 2/2 after updating the adjacent regression to use table row
selection/delete and the modal footer Cancel button.

Follow-up adjustment on 2026-07-06: removed visible `Save` and `Load` text from
the transfer icon buttons, removed the FB-060 assertions that expected those
button labels, and increased the `User Templates` table scroll region to 350px.
Re-ran:

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB060"
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_057_user_template_table"
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_060_system_user_templates"
```

Result: build passed with existing nullable warnings; backend `FB060` passed
10/10; UI `FIX_057_user_template_table` passed 1/1; UI
`FB_060_system_user_templates` passed 2/2.

Direct Playwright launch scan:

```powershell
rg -n "Chromium\.LaunchAsync|Firefox\.LaunchAsync|Webkit\.LaunchAsync" Portal.UiTests -g "*.cs"
```

Result: only `Portal.UiTests/UiBrowserLauncher.cs` contains direct browser
launch calls.

## Notes

- No Database schema changes were made.
- No `.env.example` or configuration changes were made.
- Compose stack was started only for UI tests and stopped after final verification.
