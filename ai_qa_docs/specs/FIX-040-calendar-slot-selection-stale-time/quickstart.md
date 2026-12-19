# Quickstart: FIX-040 Calendar slot selection stale time

## Scope

Work on branch `FIX-040-calendar-slot-selection-stale-time`.

Expected final commit:

```text
fix(FIX-040): calendar-slot-selection-stale-time
```

## Pre-fix UI trace

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_040_calendar_slot_selection_stale_time
```

Expected before production fix: fail/diagnostic. Seeded ChatWebApp transcript contains old unavailable `06/19 17:00`; after client sends `06/19 09:00`, no AI `CalendarEvent` should be created by current code and the assistant repeats the old unavailable slot.

Result 2026-06-17: failed as expected. Portal was started locally on
`http://localhost:64921`; Docker compose was unavailable because Docker daemon
was not running. ChatWebApp was started locally on `http://localhost:2515` with
temporary `CHAT_ATTACHMENTS_STORAGE_ROOT=TestResults/FIX-040-local-run/attachments`.
The first local attempt exposed the missing attachment storage env and was
rerun after setting it. Valid pre-fix result: failed 1/1 at
`Assert.DoesNotContain`, because the final assistant reply repeated
`06/20 17:00 is not available` after the client selected `06/20 09:00`.
Diagnostic logs: `TestResults/FIX-040-local-run/portal.out.log` and
`TestResults/FIX-040-local-run/chatwebapp.out.log`.

## Backend checks

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX040|FIX039|FIX038|FB047"
```

Expected: FIX-040 stale-slot regressions pass, and existing FIX-038/FIX-039/FB-047 calendar coverage remains green.

Result 2026-06-17: passed. Selected backend regression set passed 37/37:
`FIX040|FIX039|FIX038|FB047`. Targeted pre-check before the fix failed 3/3
for the intended stale slot/parser behaviors; after the fix, FIX-040 targeted
tests passed 3/3 and the full selected regression set passed.

## Build

Command:

```powershell
dotnet build Portal.sln --no-restore
```

Expected: pass; if `Database.sqlproj` tooling blocks solution build, record blocker and run relevant project build fallback.

Result 2026-06-17: solution build was blocked only by the known local
`Database.sqlproj` SSDT target missing from dotnet CLI:
`Microsoft.Data.Tools.Schema.SqlTasks.targets` was not available. Fallback
project builds passed with 0 errors:

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet build ChatWebApp/ChatWebApp.csproj --no-restore
dotnet build Portal.Tests/Portal.Tests.csproj --no-restore
dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore
```

## Post-fix UI trace

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_040_calendar_slot_selection_stale_time
```

Expected after fix: pass. ChatWebApp confirms booking and persisted `CalendarEvent` has `LocalDate=2026-06-19`, `LocalStartTime=09:00`.

Actual command after project builds, to avoid Windows file lock from the
running local Portal process:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --no-build --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_040_calendar_slot_selection_stale_time
```

Result 2026-06-17: passed 1/1. ChatWebApp confirmed the booking and persisted
the AI `CalendarEvent` for the selected offered slot at 09:00 instead of
repeating the stale 17:00 unavailable reply.

## Schema, env and observability

Expected: no `Database/`, `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example` or `Util/` changes. No raw transcript/service notes are added to new logs.

Result 2026-06-17: no `Database/`, `.env.example`, `Portal/.env.example`,
`ChatWebApp/.env.example` or `Util/` changes. No new logging was added, so no
raw transcript/service notes/PII/secrets are introduced by FIX-040.

## Branch/commit trace

Branch: `FIX-040-calendar-slot-selection-stale-time`

Commit result 2026-06-17: created on dedicated branch with message
`fix(FIX-040): calendar-slot-selection-stale-time`. Final commit hash is
reported by git/final trace.
