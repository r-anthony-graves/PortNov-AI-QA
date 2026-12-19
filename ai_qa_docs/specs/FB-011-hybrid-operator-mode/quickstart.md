# Quickstart: Hybrid Operator Mode

## Build

```powershell
dotnet build Portal.sln
```

In environments without Visual Studio SSDT targets, `Database/Database.sqlproj` can fail under `dotnet build Portal.sln` with missing `Microsoft.Data.Tools.Schema.SqlTasks.targets`. In that case, verify the .NET projects directly and run Database schema validation through the normal SSDT/schema-compare workflow:

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet build ChatWebApp/ChatWebApp.csproj --no-restore
dotnet build Portal.Tests/Portal.Tests.csproj --no-restore -m:1
dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore
```

If the local sandbox user profile is not writable, set a workspace-local CLI home before running `dotnet`:

```powershell
$env:DOTNET_CLI_HOME="$PWD/.dotnet-cli-home"
```

## Backend Tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB011
```

Implemented FB-011 backend classes:
- `Portal.Tests/ChatSessions/ChatSessionOperatorTests.cs`
- `Portal.Tests/ChatAi/ChatOrchestrationOperatorPauseTests.cs`

Coverage:
- owner-only operator UI/actions;
- pause/resume state transitions;
- client messages while paused do not create new AI runs;
- AI eligibility after resume;
- operator message validation and direct POST rejection while bot active;
- operator sender role mapping;
- sequence allocation;
- Database SQL check constraints and EF model alignment.

Local run note: use `-m:1` if `dotnet test` exits during project-reference target discovery without emitted error lines in the Codex sandbox.

Verified command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FB011 -m:1
```

## UI Tests

Before Playwright tests, verify Portal is reachable:

```powershell
try { Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing -TimeoutSec 10 } catch { exit 1 }
```

If Portal is not running, start Portal and ChatWebApp through compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB011
```

If the compose stack was started only for these tests, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

All feature-specific Playwright tests must use `Portal.UiTests/UiBrowserLauncher.cs`; do not call `playwright.Chromium.LaunchAsync(...)` directly in `Portal.UiTests/FB-011-hybrid-operator-mode.cs`.

Implemented FB-011 UI test class:
- `Portal.UiTests/FB-011-hybrid-operator-mode.cs`

Verified UI coverage:
- new session appears in `Sessions` list without page reload;
- existing row updates last activity/status/message count without reload;
- session detail transcript receives new client/operator messages without reload;
- already-open ChatWebApp transcript receives operator messages without reload;
- pause/resume controls and confirmation/notification behavior;
- manual operator message only enabled after pause;
- operator form remains disabled while bot is active;
- direct foreign session detail URL does not reveal data.

Verified command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB011 --no-restore -m:1
```

## Database Checks

Expected Database project changes:
- `Database/dbo/Tables/ChatMessages.sql`: sender role check constraint includes `Operator`.
- `Database/dbo/Tables/ChatSessions.sql`: bot control state and pause/resume audit columns/default/check constraints.

Validation:
- no EF migrations;
- EF model and SQL project enum/check constraint values match;
- schema compare/sync plan against development/test MS SQL target shows additive changes only;
- existing sessions backfill/default to bot active state;
- post-sync smoke insert/select for client, assistant and operator messages;
- post-sync pause/resume state transition smoke check.

## `.env.example`

FB-011 adds internal server-to-server notification configuration between `ChatWebApp` and `Portal` in both directions.

Expected placeholders:
- `Portal/.env.example`: `PortalRealtime__SharedSecret=<portal-realtime-shared-secret>`, `ChatWebAppRealtime__BaseUrl=<chatwebapp-base-url>` and `ChatWebAppRealtime__SharedSecret=<chatwebapp-realtime-shared-secret>`
- `ChatWebApp/.env.example`: `PortalRealtime__BaseUrl=<portal-base-url>`, `PortalRealtime__SharedSecret=<portal-realtime-shared-secret>` and `ChatWebAppRealtime__SharedSecret=<chatwebapp-realtime-shared-secret>`
- `Util/.env.portal.example`: `PortalRealtime__SharedSecret=<portal-realtime-shared-secret>`, `ChatWebAppRealtime__BaseUrl=http://chatwebapp:8080` and `ChatWebAppRealtime__SharedSecret=<chatwebapp-realtime-shared-secret>`
- `Util/.env.chatwebapp.example`: `PortalRealtime__BaseUrl=http://portal:8080`, `PortalRealtime__SharedSecret=<portal-realtime-shared-secret>` and `ChatWebAppRealtime__SharedSecret=<chatwebapp-realtime-shared-secret>`

Validation:
- placeholders only, no real secret values;
- matching direction-specific local secret values must be supplied to Portal and ChatWebApp at runtime;
- logs must never print the shared secret or signature.
