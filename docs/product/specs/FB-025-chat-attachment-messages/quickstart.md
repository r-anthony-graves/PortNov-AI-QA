# Quickstart: FB-025 ChatWebApp attachment message UI

## Prerequisites

- FB-009 attachment schema and services are present.
- Local test database has `Attachments` capability and `MaxAttachmentSizeMb` settings seeded as in existing FB-009 tests.
- Portal test URL: `http://localhost:64921`.
- ChatWebApp test URL defaults to `http://localhost:2515` unless overridden by `CHATWEBAPP_UI_BASE_URL`.
- Local UI-test SQL connection must be host-reachable from the `dotnet test` process. In `Portal.UiTests/portal-ui.local.runsettings`, set `DB_CONNECTION_STRING` to the local host SQL endpoint (for this workstation: `Server=localhost;Database=portal;...`). Do not reuse Docker-only addressing for host-run tests unless that address is actually reachable from the host.

## Build

```powershell
dotnet build Portal.sln
```

If `Database.sqlproj` cannot build in the current environment because SSDT is unavailable, record that explicitly and build the relevant .NET projects:

```powershell
dotnet build Portal/Portal.csproj
dotnet build ChatWebApp/ChatWebApp.csproj
dotnet build Portal.Tests/Portal.Tests.csproj
dotnet build Portal.UiTests/Portal.UiTests.csproj
```

In the current local SDK, `Portal.Tests` can terminate with exit code 1 without MSBuild messages in parallel build project.references. To check in this environment, use single-threaded launch without a shared compiler:

```powershell
dotnet build Portal.Tests/Portal.Tests.csproj --no-restore -p:UseSharedCompilation=false -p:BuildInParallel=false -maxcpucount:1
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "Attachments|ChatSessionServiceTests" -p:UseSharedCompilation=false -p:BuildInParallel=false -maxcpucount:1
```

## Backend Tests

Run attachment-related tests after implementation:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter Attachments
```

If implementation changes session transcript mapping in `ChatSessionService`, add or update tests that prove `Available` attachments are included for reload and failed local attempts are not required to persist.

## UI Test Readiness

Check Portal availability:

```powershell
Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing
```

Check that the UI-test process can reach the target database before Playwright starts:

```powershell
Test-NetConnection localhost -Port 1433 -InformationLevel Quiet
```

If Portal is not running, start the compose stack:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB_025_chat_attachment_messages
```

FB-025 Playwright tests use the shared `Portal.UiTests/UiBrowserLauncher.cs`.
Do not add direct `playwright.Chromium.LaunchAsync(...)` calls in feature tests;
the shared launcher is responsible for honoring `PORTAL_UI_HEADLESS`,
`PORTAL_UI_BROWSER_CHANNEL`, browser fallback behavior and diagnostics.

If the compose stack was started only for this test run, stop it afterwards:

```powershell
docker compose -f Util/docker-compose.yml down
```

If Docker/compose is unavailable but local run is acceptable:

```powershell
$env:ASPNETCORE_URLS='http://localhost:64921'
$env:ASPNETCORE_ENVIRONMENT='Development'
dotnet run --project Portal/Portal.csproj --no-launch-profile
```

Stop the temporary process after UI tests.

FB-025 UI tests require an available MS SQL base with FB-009 attachment schema because seed scripts are public chat.links and attachment capability before starting the browser. If `Portal` responds to `/Chats`, but SQL Server is not availableUI tests will drop at the seed stage before the page opens.

It is important to distinguish between the network context of the application and the test process:

- `Portal` and `ChatWebApp` inside the Docker compose connect to the SQL Server host via `host.docker.internal` because the `localhost` inside the container points to the container itself.
- `Portal.UiTests` runs through `dotnet test` on the host and seed data before opening the browser. For it, the connection bar should indicate the SQL endpoint available from the host, such as `Server=localhost;Database=portal;...`.
- `portal-ui.local.runsettings` is a local ignored file and must contain both UI URLs: `PORTAL_UI_BASE_URL` for Portal and `CHATWEBAPP_UI_BASE_URL` for ChatWebApp, and `DB_CONNECTION_STRING` for seed.
- `/Chats` readiness only proves the availability of a web application; it does not replace DB connectivity preflight for UI tests.

## Manual UI Checks

- Successful file upload appears as an inline attachment item in the message list.
- Reload keeps the successful attachment visible.
- Failed upload shows red error status and safe message inside the attachment item.
- Pending upload does not disable normal text entry or Send.
- Composer does not show legacy `Uploaded [filename]`.
- Mobile 390px and desktop viewports have no horizontal overflow or overlapping filename/status/input controls.

## Database Check

No Database project diff is expected for FB-025. Verify implementation did not add EF migrations or Database schema changes. If a schema change appears necessary, stop and return to specification/planning before implementation continues.
