# Quickstart: Exporting dialogues

## Preconditions

- Work on branch `FB-036-dialog-export`.
- Active feature directory is `specs/FB-036-dialog-export`.
- Portal uses the shared MS SQL database; schema changes must go through `Database`, not EF migrations.
- UI tests require Portal at `http://localhost:64921/Chats`.

## Implementation Checklist

1. Add backend package references for export writers:
   - `ClosedXML` `0.105.0` for XLSX generation.
   - `PDFsharp-MigraDoc` `6.2.4` for PDF generation.
2. Add `DialogExport` services/models/controller/view under `Portal`.
3. Add sidebar item `Dialog Export` next to `Conversations`/`Sessions` in `Portal/Views/Shared/_Navigation.cshtml`.
4. Add `DialogExport` capability and `DialogExport.MaxSessions` seed to `Database/dbo/PostDeployment/SeedSettings.sql`.
5. Register services in `Portal/Program.cs`.
6. Add backend tests under `Portal.Tests/DialogExport`.
7. Add Playwright tests in `Portal.UiTests/FB-036-dialog-export.cs`.
8. Verify no EF migrations are introduced.

## Local Build

```powershell
dotnet build Portal.sln
```

Current CLI caveat: `dotnet build Portal.sln --no-restore` builds `Portal`, `Portal.Tests`,
`Portal.UiTests` and `ChatWebApp`, but fails on `Database/Database.sqlproj` when the local
SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets` is not installed for dotnet CLI.
Use Visual Studio/MSBuild with SSDT for full Database project validation, or run the targeted
project builds below for application/test confidence:

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet build Portal.Tests/Portal.Tests.csproj --no-restore
dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore
```

## Backend Tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FB036
```

Backend coverage should include:

- owner-scoped query isolation;
- template/status/UTC period/search filters;
- search matches session label/id and transcript text, not collected JSON;
- `DialogExport` capability: Free disabled, Basic/Gold enabled;
- `DialogExport.MaxSessions = 100` limit;
- JSON contract and format version;
- CSV ZIP file names and normalized headers;
- XLSX sheet names and normalized headers;
- PDF smoke generation and readable session grouping;
- CSV/XLSX formula escaping;
- safe filename generation;
- no EF migrations.

## UI Tests

Check Portal readiness first:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running, start the compose stack:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FB036
```

If compose was started only for this run, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

UI coverage should include:

- sidebar navigation to `Dialog Export`;
- Free plan disabled/upgrade state;
- Basic/Gold enabled state;
- filter persistence in query string;
- empty result and clear filters behavior;
- invalid UTC date range validation;
- more-than-100 result blocked state;
- successful export action for at least one downloadable format or safe test seam;
- desktop/mobile layout without overlap;
- browser launch through `Portal.UiTests/UiBrowserLauncher.cs` only.

## Database Checks

Schema/seed checks:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FB036_DialogExportSchema
```

Manual Database project review:

- `SeedSettings.sql` contains `DialogExport` for Free/Basic/Gold.
- `SeedSettings.sql` contains `DialogExport.MaxSessions = 100`.
- No new export tables are present unless spec/plan is updated.
- No EF migrations directories/files are added.

Post-sync smoke against development/test MS SQL:

1. Confirm active `DialogExport` capability rows:
   - Free = 0
   - Basic = 1
   - Gold = 1
2. Confirm active system limit:
   - `DialogExport.MaxSessions = 100`, unit `sessions`
3. Run a controlled export query for an owned session set.
4. Confirm direct export rejects a result set over 100 sessions.

## Configuration Check

No `.env.example` update is expected because FB-036 does not add an external service, secret, connection or bootstrap setting.

If implementation introduces external export storage, external PDF service, proxy or other runtime integration, stop and update:

- `specs/FB-036-dialog-export/spec.md`
- `specs/FB-036-dialog-export/plan.md`
- relevant `.env.example` files with safe placeholders

## Completion Notes

Final implementation report should include:

- build result;
- backend test command/result;
- UI readiness and UI test command/result;
- Database seed/schema check result;
- package restore result after adding export writer dependencies;
- any blocked checks and residual risk.

## Last Verified Commands

2026-05-18:

- `dotnet build Portal/Portal.csproj --no-restore` passed.
- `dotnet build Portal.Tests/Portal.Tests.csproj --no-restore` passed.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` passed.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FB036` passed: 26 tests.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FB036_DialogExportSchema` passed: 2 tests.
- `docker compose -f Util/docker-compose.yml up --build -d` passed and `/Chats` responded 200.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FB036` passed: 4 tests.
- `docker compose -f Util/docker-compose.yml down` passed.
- `dotnet build Portal.sln --no-restore` blocked by `Database/Database.sqlproj` SSDT target missing from dotnet CLI environment.
