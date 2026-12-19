# Quickstart: Basic ChatWebApp client

## Preconditions

- Current branch: `FB-007-basic-chatwebapp`.
- Active feature directory: `specs/FB-007-basic-chatwebapp`.
- FB-006 schema and link resolver are available.
- Database schema changes are made only through `Database` project.
- EF migrations remain absent.

## Build Checks

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet build ChatWebApp/ChatWebApp.csproj --no-restore
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore
```

Actual verification on 2026-05-01:

- `dotnet build Portal/Portal.csproj --no-restore`: passed.
- `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`: passed.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore`: passed, 145 tests.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter ChatSessions`: passed, 22 tests.

Full solution build may require SSDT tooling:

```powershell
dotnet build Portal.sln --no-restore
```

If `Database.sqlproj` fails due to missing SSDT targets in local CLI, record the blocker and verify SQL files/schema diff through Visual Studio/SSDT.

Actual solution build on 2026-05-01:

- `dotnet build Portal.sln --no-restore`: `Portal`, `ChatWebApp`, `Portal.Tests` and `Portal.UiTests` built, but `Database/Database.sqlproj` failed in dotnet CLI because SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets` is not installed for this CLI environment.

## Portal / ChatWebApp Local Run

Run `Portal` in development mode for link resolver/API and test data:

```powershell
$env:ASPNETCORE_URLS="http://localhost:64921"
$env:ASPNETCORE_ENVIRONMENT="Development"
dotnet run --project Portal/Portal.csproj --no-launch-profile
```

Run `ChatWebApp` against local Portal API:

```powershell
$env:PortalApi__BaseUrl="http://localhost:64921"
$env:PublicLinks__ServerBaseUrlOverride="https://chatby.link"
dotnet run --project ChatWebApp/ChatWebApp.csproj --no-launch-profile
```

## Manual ChatWebApp Checks

- Create or reuse active unprotected link from FB-006.
- Open `ChatWebApp` public URL `/{identifier}`.
- Confirm active link creates/continues session and shows chat UI.
- Send 5 text messages through single-line composer; confirm each message appears in order and each receives static acknowledgement.
- Refresh the page; confirm transcript remains ordered and open count does not increment again for the same browser session.
- Open protected link; confirm password gate appears.
- Submit wrong password; confirm inline error and no chat UI.
- Submit correct password; confirm chat UI opens and refresh keeps the session.
- Deactivate link after session starts; confirm transcript remains readable but further messages are blocked.
- Open inactive, limit-reached and unknown identifiers; confirm safe unavailable states with no private data.
- Check mobile viewport around 390x844: composer visible, no overlap, latest message visible.

## Playwright UI Tests

Before running `Portal.UiTests`, verify Portal is reachable at `http://localhost:64921/Chats`.

If Portal is not running and local startup is possible, start it for the UI-test run:

```powershell
$env:ASPNETCORE_URLS="http://localhost:64921"
$env:ASPNETCORE_ENVIRONMENT="Development"
dotnet run --project Portal/Portal.csproj --no-launch-profile
```

Then run the relevant diagnostics:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~ChatWebApp
```

If Portal was started only for the UI tests, stop that process after the run.

Actual verification on 2026-05-01:

- `Portal` was started at `http://localhost:64921` and `ChatWebApp` was started at `http://localhost:2515`.
- `Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats -TimeoutSec 10`: passed with HTTP 200.
- `Invoke-WebRequest -UseBasicParsing http://localhost:2515/not-found-fb007 -TimeoutSec 10`: passed with HTTP 200 safe unavailable page.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~ChatWebApp`: passed, 4 tests.
- The local `portal` database was missing FB-007 `ChatSessions`/`ChatMessages` objects during the first live run; `Portal.UiTests/ChatWebAppDiagnosticsTests.cs` now performs idempotent local diagnostics schema setup from the FB-007 database objects before seeding live UI data.

Planned UI coverage:

- unprotected active link opens chat UI;
- protected link wrong/correct password;
- composer empty/valid message behavior;
- refresh preserves transcript;
- deactivated-after-start session blocks further messages;
- mobile viewport no-overlap screenshot/diagnostics.

## Backend Tests

Planned `Portal.Tests` coverage:

- session start idempotency and open count increments once;
- failed password does not create session or increment count;
- correct password creates/continues session;
- message validation for empty/too-long input;
- transcript sequence order and static acknowledgement;
- link deactivation blocks further messages but preserves transcript;
- safe public states do not expose owner/prompt/password details;
- schema checks for `ChatSessions` and `ChatMessages`.

## Database Checks

Before schema sync:

- Verify `Database/dbo/Tables/ChatSessions.sql` and `ChatMessages.sql` exist.
- Verify foreign keys to `ChatLinks`, `ChatTemplates` and `AspNetUsers`.
- Verify unique `(ChatLinkId, SessionTokenHash)` or equivalent idempotency constraint.
- Verify unique `(ChatSessionId, SequenceNumber)`.
- Verify indexes for owner/template/session lookup.
- Verify settings rows/keys for `ChatMessage.MaxLength` and `ChatSession.MaxMessages`.

Actual schema artifact verification on 2026-05-01:

- Added `Database/dbo/Tables/ChatSessions.sql`.
- Added `Database/dbo/Tables/ChatMessages.sql`.
- Added `ChatMessage.MaxLength` and `ChatSession.MaxMessages` seed/settings entries to `Database/dbo/Tables/SystemLimits.sql`.
- Added schema tests covering session/message objects, constraints/indexes and settings keys.
- Remote schema compare/sync plan was reviewed in this context; SSDT/schema compare execution still uses the agreed Visual Studio/SSDT workflow for the target DB.

Actual local target smoke verification on 2026-05-01:

- Target DB connection used the current `ConnectionStrings__DefaultConnection` fallback target: database `portal` on local SQL Server.
- Confirmed `dbo.ChatSessions` and `dbo.ChatMessages` exist in the target DB.
- Ran a transactional insert/select smoke check for an isolated `fb007-smoke-*` owner, template, link, session and three transcript messages.
- Verified session references: `SessionCount=1`.
- Verified ordered transcript: `MessageCount=3`, `Ordered=1,2,3`.
- Verified blocked-session update fields: `BlockedRows=1` for `Status=Blocked`, `BlockedUtc IS NOT NULL`, `BlockReason=LinkInactive`.
- Rolled back the transaction after verification, leaving no smoke data in the target DB.

If schema compare/sync is later run against the agreed remote target DB:

- Confirm sync does not drop or unexpectedly alter FB-001..FB-006 objects.
- Insert/select smoke check for session start.
- Insert/select smoke check for ordered transcript messages.
- Confirm deactivated link/session block fields can be updated safely.

## No EF Migrations Check

```powershell
Get-ChildItem -Recurse -Directory -Filter Migrations
```

Expected: no EF migrations directories introduced by FB-007.
