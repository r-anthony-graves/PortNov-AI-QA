# Quickstart: FB-054 Month view for appointments in Calendars

## Verification results (2026-06-24)

- `dotnet build Portal/Portal.csproj --no-restore` passed; existing nullable warnings remain in Identity/HtmlHelpers.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB054|CalendarMonth"` passed: 5/5.
- Portal readiness passed on `http://localhost:64921/Chats`.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FB054` passed: 2/2.
- Direct browser launch scan found `Chromium.LaunchAsync` only in `Portal.UiTests/UiBrowserLauncher.cs` and README guidance.
- `Database/`, `Portal/Data/`, `.env.example` and `ChatWebApp/` had no unexpected changes.
- `dotnet build Portal.sln --no-restore` was attempted but is blocked in this environment by `Database/Database.sqlproj` requiring the missing SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets`.

Local verification notes:

- Docker compose was not available in this environment, so Portal was started with `dotnet run --project Portal/Portal.csproj --no-launch-profile --no-restore`.
- Portal startup used `DataProtection__KeysPath=.dotnet-cli-home/dataprotection-keys` to avoid the restricted Windows profile key-ring path.
- Playwright UI tests required unsandboxed runtime access because the bundled Node driver could not resolve `C:\Users\ArtemOganesyan` under the managed sandbox.

## 1. Build

```powershell
dotnet build Portal.sln --no-restore
```

## 2. Backend tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB054|CalendarMonth"
```

Expected coverage:

- selected calendar owner scope
- appointments grouped by calendar-local date
- cancelled appointments projected as muted/canceled
- empty selected month
- invalid `month`/`date` query fallback
- dense-day projection supports first 3 plus overflow behavior expected by UI

## 3. UI readiness

Check Portal availability:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running and Docker/compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds before running UI tests.

## 4. UI tests

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB054
```

Expected coverage in `Portal.UiTests/FB-054-calendar-month-view.cs`:

- `Month` tab appears in `Calendars -> Details` and restores via `?tab=month`
- month navigation shows appointments in correct day cells
- appointment click opens read-only details modal
- modal includes notes when present and does not include edit/cancel actions
- month/day cells do not display notes
- canceled appointment is muted/struck-through with `Canceled`
- day with more than 3 appointments shows `+N more`
- clicking `+N more` switches the same calendar control to `Day` view for that date
- desktop and mobile viewports have no incoherent overlap/horizontal page overflow
- existing `View`, `Settings` and `Add event` tabs still work

All feature-specific Playwright tests must use `Portal.UiTests/UiBrowserLauncher.cs`; do not call `playwright.Chromium.LaunchAsync(...)` directly.

If compose was started only for this verification:

```powershell
docker compose -f Util/docker-compose.yml down
```

## 5. Static asset and UI convention checks

- FullCalendar assets, if added to Portal, come from local `UILib/css/plugins/fullcalendar` and `UILib/js/plugins/fullcalendar` only.
- No npm/CDN/new frontend build pipeline.
- Tabs follow `docs/Portal-UI-Conventions.md`.
- Modal follows `UILib/modal_window.html`.
- Calendar reference remains `UILib/calendar.html`.

## 6. Database/config checks

- No EF migrations.
- No `Database` project changes.
- No schema sync required.
- No `.env.example` changes.
- No ChatWebApp appointment booking or prompt/runtime changes.

## 7. Backlog closeout

After successful implementation and verification, update exactly the `FB-054` row in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit.

If a blocker prevents completion, leave the item open and document the blocker in the final report.
