# Quickstart: FB-064 Local Timezone Timestamps

## Pre-implementation checks

1. Confirm branch:

   ```powershell
   git branch --show-current
   ```

   Expected: `FB-064-client-timezone-timestamps`.

2. Confirm no planned Database schema change:

   ```powershell
   git diff -- Database Database.sqlproj
   ```

   Expected: no FB-064 changes.

## Backend implementation checkpoints

1. Add small time helper types/services for:
   - UTC `DateTimeKind` normalization.
   - request-scoped browser timezone validation.
   - browser-local date range to UTC range conversion.
   - server-side export local timestamp formatting.

2. Update date filter services:
   - Dashboard custom period.
   - Sessions list filters.
   - Dialog Export preview/download.

3. Update Dialog Export:
   - Preserve UTC columns/properties.
   - Add local columns/properties using request browser timezone.
   - Keep webhook payloads unchanged.

4. Update appointment flow:
   - Pass visitor browser timezone from ChatWebApp request.
   - Interpret ambiguous visitor phrases in visitor timezone.
   - Keep business calendar timezone primary.
   - Show visitor time only when it differs.
   - Revalidate slot identity before booking.

## UI implementation checkpoints

1. Add Portal local time renderer and wire it into layout or affected views.
2. Add ChatWebApp local time renderer.
3. Replace user-facing UTC text in affected views with UTC machine values plus local renderer contract.
4. Replace realtime `toISOString().slice(...)` and time-only formatting where full timestamp is required.
5. Add hidden browser timezone fields to filter/export/chat forms that need server conversion.
6. Use `window.Portal.notify` for recoverable Portal timezone fallback messages if visible to the user.

## Backend tests

Run targeted tests after implementation:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB064|TimeZone|DialogExport|Calendar|Dashboard"
```

Test coverage to add/update:

- UTC `DateTimeKind.Unspecified` normalization keeps instant unchanged.
- Local date filter conversion for `America/Los_Angeles` and `America/New_York`, including UTC-midnight boundary.
- DST day conversion does not assume 24 hours.
- Dialog Export package contains UTC + local values.
- Invalid browser timezone falls back safely and logs.
- Webhook payload tests confirm no local/browser timestamp fields.
- Appointment conversion from visitor timezone to business timezone.
- Appointment conflict check blocks the same business slot across visitor timezones.
- Visitor time display is omitted when same as business timezone.

Actual result:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB064" /p:UseSharedCompilation=false
```

Passed on implementation run: 13 passed, 0 failed.
Final closeout result after appointment/runtime coverage expansion:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB064" /p:UseSharedCompilation=false
```

Passed: 21 passed, 0 failed.

Wide closeout filter result:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB064|TimeZone|DialogExport|Calendar|Dashboard" /p:UseSharedCompilation=false
```

Passed on final closeout run: 186 passed, 0 failed.

## App builds

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet build ChatWebApp/ChatWebApp.csproj --no-restore
```

Actual result:

```powershell
dotnet build Portal/Portal.csproj --no-restore /p:UseSharedCompilation=false
dotnet build ChatWebApp/ChatWebApp.csproj --no-restore /p:UseSharedCompilation=false
```

Both app-only builds passed with 0 warnings and 0 errors.

If implementation unexpectedly touches `Database.sqlproj` or requires full-solution DB validation, use Visual Studio MSBuild with SSDT, for example:

```powershell
MSBuild.exe Portal.sln /restore:false
```

Do not use `dotnet build Portal.sln` as full-solution DB validation.

Database result: `git diff -- Database Database.sqlproj` returned no changes, so SSDT/full-solution DB validation was not required for FB-064.

## UI tests

1. Check readiness:

   ```powershell
   Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats
   ```

2. If Portal is not running, start Portal and ChatWebApp:

   ```powershell
   docker compose -f Util/docker-compose.yml up --build -d
   ```

3. Run feature UI tests:

   ```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FB064"
```

Actual result:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FB064" /p:UseSharedCompilation=false
```

Passed on implementation run: 2 passed, 0 failed. The FB-064 UI tests use synthetic pages with real Portal/ChatWebApp local-time scripts and `UiBrowserLauncher`; they do not require a running Portal instance.

Final closeout result:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FB064" /p:UseSharedCompilation=false -v:minimal
```

Passed: 5 passed, 0 failed. The FB-064 UI tests use synthetic desktop/mobile pages with real Portal/ChatWebApp local-time and realtime scripts through `UiBrowserLauncher`, and cover sessions list/detail/debug timestamps, realtime message/attachment timestamps, ChatWebApp transcript/realtime timestamps, filter/export hidden timezone fields, and appointment confirmation same/different timezone text.

Readiness result:

- Initial `GET http://localhost:64921/Chats` returned connection refused.
- `docker compose -f Util/docker-compose.yml up --build -d` could not start because Docker Desktop daemon was unavailable.
- Fallback local run was started with `dotnet run --project Portal/Portal.csproj --no-launch-profile --no-build --urls http://localhost:64921 --environment Development`.
- After startup, `GET http://localhost:64921/Chats` returned HTTP 200 through the login redirect flow.
- The temporary local Portal process was stopped after UI tests.

4. If compose was started only for this test run, stop it:

   ```powershell
   docker compose -f Util/docker-compose.yml down
   ```

UI scenarios to cover:

- Portal Sessions list/detail renders the same UTC instant differently under LA and NY browser timezone.
- Dashboard/Sessions/Dialog Export filters use browser-local dates.
- Dialog Export preview/download form submits browser timezone context.
- ChatWebApp initial transcript and realtime appended message use same local format.
- Appointment confirmation with business `America/Los_Angeles` and visitor `America/New_York` shows business time plus visitor time.
- Appointment confirmation with identical business/visitor timezone shows only business time.

## Closeout

After implementation and passing checks:

1. Confirm `Database/` remains unchanged unless plan/spec were updated for schema work.
2. Update exactly `FB-064` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`.
3. Commit only FB-064 related changes in branch `FB-064-client-timezone-timestamps`.
