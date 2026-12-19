# Quickstart: Permission checkbox for Send Link

## Implementation Verification Results

- App build: `dotnet build Portal/Portal.csproj --no-restore` passed with existing nullable warnings only.
- Test build: `dotnet build Portal.Tests/Portal.Tests.csproj --no-restore` passed with existing warnings only.
- UI test build: `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` passed.
- Backend tests: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FullyQualifiedName~FB069|FullyQualifiedName~FB014_LinkMessageSchemaTests|FullyQualifiedName~FB014_LinkMessageDeliveryServiceTests"` passed, 20/20 tests.
- Full solution / Database project: Visual Studio MSBuild with SSDT at `C:\Program Files\Microsoft Visual Studio\18\Enterprise\MSBuild\Current\Bin\MSBuild.exe` passed for `Portal.sln /restore:false`; `Database.dacpac` was produced successfully.
- UI readiness: initial `http://localhost:64921/Chats` check was unavailable, so the local compose stack was started; after `.dockerignore` context hygiene, compose build/start completed and `/Chats` returned 200.
- UI tests: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FB069` passed, 2/2 tests, in the local browser-capable environment.
- Cleanup: compose stack started for UI verification was stopped with `docker compose -f Util/docker-compose.yml down`.
- Playwright launch contract: direct `playwright.Chromium.LaunchAsync(...)` remains isolated to `Portal.UiTests/UiBrowserLauncher.cs`; feature tests use the shared launcher.
- Schema sync smoke: local `portal` database exposes all six new nullable `ContactPermission...` columns on `dbo.LinkSendAttempts`; legacy rows remain compatible because all new audit fields are nullable.
- Git review: changed files are limited to FB-069 send-link permission implementation, focused tests, Database schema, feature artifacts/backlog closeout, and `.dockerignore` context hygiene.

## Local Build

App-only build:

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet build Portal.Tests/Portal.Tests.csproj --no-restore
```

Because this feature changes `Database`, validate the DB project/full solution with Visual Studio MSBuild + SSDT:

```powershell
MSBuild.exe Portal.sln /restore:false
```

`dotnet build Portal.sln` is not a valid full-solution check for `.sqlproj`.

## Backend Tests

Run focused tests:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~LinkMessages|Feature=FB069"
```

Expected coverage:

- missing `ContactPermissionAcknowledged` returns validation failure without provider call, quota check/consume, attempt persistence or recipient PII persistence;
- valid acknowledgement persists audit fields;
- server stamps text/version and server-derived email/IP/User-Agent;
- legacy `LinkSendAttempt` rows with `NULL` audit fields remain query-compatible;
- `Database/dbo/Tables/LinkSendAttempts.sql` and EF mapping stay aligned.

## UI Tests

Readiness:

```powershell
Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running, start the stack:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Run feature UI tests:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB069
```

If compose was started only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

Expected UI coverage:

- `Send Link` modal opens with checkbox unchecked and `Send` disabled;
- checking the checkbox enables `Send` when existing fields are otherwise valid;
- closing/reopening modal shows unchecked state again;
- failed submit leaves modal open and resets checkbox to unchecked;
- long preview is max 250px high, scrolls internally, and keeps checkbox/buttons visible;
- desktop and mobile viewports have no horizontal overflow or overlapping controls;
- Playwright browser launch uses `Portal.UiTests/UiBrowserLauncher.cs`.

## Manual Smoke

1. Open `Chat Templates -> Edit -> Links`.
2. Open `Actions -> Send` for an active link.
3. Confirm checkbox is unchecked and `Send` is disabled.
4. Enter a recipient and select template/transport.
5. Check `I have permission to contact this recipient`; confirm `Send` becomes available.
6. Use a long template preview and confirm only the preview area scrolls.
7. Send in local/test delivery mode and verify success notification/last-send status.
8. Inspect `LinkSendAttempts` row: audit fields are populated and legacy rows with `NULL` audit fields still load.

## Database / Schema Sync

Expected schema diff:

- Add nullable columns to `dbo.LinkSendAttempts`:
  - `ContactPermissionConfirmedUtc`
  - `ContactPermissionText`
  - `ContactPermissionVersion`
  - `ContactPermissionUserEmail`
  - `ContactPermissionIpAddress`
  - `ContactPermissionUserAgent`

Pre-sync checks:

- verify no SQL Server users/logins/server principals/role memberships are included;
- verify change is additive and does not drop/alter existing send history;
- confirm remote target is the current development/test MS SQL environment.

Post-sync smoke:

```sql
SELECT TOP (5)
    [Id],
    [ContactPermissionConfirmedUtc],
    [ContactPermissionVersion],
    [ContactPermissionUserEmail],
    [ContactPermissionIpAddress],
    [ContactPermissionUserAgent]
FROM [dbo].[LinkSendAttempts]
ORDER BY [CreatedUtc] DESC;
```

## Backlog Closeout

After implementation and checks pass, update exactly `FB-069` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before the final commit. If any blocker remains, leave it open and record the blocker in the final report.
