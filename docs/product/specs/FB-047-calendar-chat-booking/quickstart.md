# Quickstart: FB-047 Calendars and recording for reception via AI chat

## 1. Build

```powershell
dotnet build Portal.sln
```

Known local CLI note: `Database/Database.sqlproj` requires Visual Studio SSDT targets and may fail under `dotnet build Portal.sln` on machines without those targets. In that case, still build the C# projects used by this feature:

```powershell
dotnet build Portal.Tests/Portal.Tests.csproj
dotnet build Portal.UiTests/Portal.UiTests.csproj
```

## 2. Unit and integration tests

Focused tests:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB047
```

Expected coverage:

- SQL schema presence and EF mappings for calendar tables
- calendar settings validation
- availability rules for weekdays, excluded dates, time interval, duration, minimum interval and capacity
- manual event add/edit/cancel
- archive behavior
- owner scoping
- chat template calendar assignment
- calendar context builder excludes archived/canceled/foreign/out-of-horizon data
- AI booking success, unavailable alternatives, outside horizon, confirmation-required flow and duplicate booking prevention

Latest local verification:

- `dotnet build Portal.Tests/Portal.Tests.csproj` passed.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB047` passed: 27/27.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj` passed.
- `dotnet build Portal.sln` reached C# compilation but failed on `Database/Database.sqlproj` because SSDT targets were unavailable to dotnet CLI.
- Full solution restore/build with Visual Studio MSBuild passed: `MSBuild.exe Portal.sln /restore /m`.
- Local dev/test database was synchronized with the four new Database project table scripts for UI verification.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB047` passed: 3/3.

## 3. UI tests

Check Portal availability:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running, start Portal and ChatWebApp through compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB047
```

If compose was started only for these tests, stop it after the run:

```powershell
docker compose -f Util/docker-compose.yml down
```

UI tests must use `Portal.UiTests/UiBrowserLauncher.cs` and must not call `playwright.Chromium.LaunchAsync(...)` directly.

Manual UI checklist:

- Desktop calendar list: sidebar `Calendars`, empty list state, striped table state and create navigation.
- Desktop calendar detail: breadcrumbs `Home / Calendars / <name>`, tabs `View`, `Settings`, `Add event`, notifications and confirmation dialogs.
- Manual event states: add, validation error, edit, cancel, canceled row and archive flow.
- Chat template editor: `?tab=calendars`, no-calendar state, active calendar select, event title validation, save, reload and remove assignment.
- ChatWebApp transcript: successful booking, confirmation-required summary, conflict alternatives with at least two suggestions and booking horizon message.
- Mobile viewport: calendar list/detail and ChatWebApp transcript have no horizontal overflow or overlapping controls.
- Sanitization: UI/runtime diagnostics and transcript must not expose calendar/event ids, event notes or business JSON.

## 4. Database checks

- Confirm new SQL files exist under `Database/dbo/Tables`.
- Confirm `Database/Database.sqlproj` includes the new table files.
- Confirm EF models and `ApplicationDbContext` mappings match SQL column names, lengths, defaults, indexes and constraints.
- Run the existing schema tests in `Portal.Tests` for `FB047`.
- Perform schema compare/sync validation against the configured remote target DB according to the project Database workflow before closeout.
- Latest local sync check applied only additive FB-047 tables and indexes; no `DROP`, `TRUNCATE` or `ALTER` operations were present in the new DDL scripts.

## 5. Configuration checks

- No new external integration is added.
- No new environment variable is required.
- `.env.example` does not need changes for this feature.
- Runtime service debug panel is not required for this feature; any diagnostics must be sanitized if added later.

## 6. Manual smoke path

1. Open Portal and log in as a normal owner.
2. Open `Calendars` from the left menu.
3. Create a calendar with weekdays Monday-Friday, a booking horizon, appointment duration, min interval, capacity and one excluded date.
4. Open the calendar detail page and verify tabs `View`, `Settings`, `Add Event`.
5. Add a manual event and confirm it appears in the striped calendar view.
6. Try adding a conflicting event and verify validation/alternatives.
7. Edit the event to a valid slot.
8. Cancel the event and verify it remains visible as canceled and no longer blocks availability.
9. Open `Chat Templates -> Edit Chat -> Calendars`.
10. Select the active calendar and set event title.
11. Start a chat session and request an appointment inside the allowed horizon.
12. Verify the assistant either asks for missing details, requests confirmation when configured, books the slot, or suggests alternatives for an unavailable time.
13. Verify the created event appears in the calendar with title from the template setting and notes containing the summarized user request.
14. Ask for a date beyond the booking horizon and verify the assistant says the current calendar does not allow booking more than the configured number of days ahead.
15. Archive the calendar and verify it is not selectable for new template assignments and does not accept new events.
