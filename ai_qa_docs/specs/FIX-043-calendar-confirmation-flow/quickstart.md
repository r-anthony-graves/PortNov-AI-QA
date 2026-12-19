# Quickstart: FIX-043 Calendar confirmation flow

## Purpose of verification

Calendar appointment confirmation behaves according to `RequireConfirmationBeforeAdd`: natural confirmations after aserver-authored prompt book once, soft phrases do not bypass the first confirmation prompt, disabled confirmationcalendars still book directly, and ordinary provider prompt no longer owns final appointment confirmation wording.

## Pre-fix UI evidence

- **Team.**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_043_calendar_confirmation_flow --logger "trx;LogFileName=FIX-043-prefix-escalated.trx"` with approved escalated permissions for Playwright browser startup.
- **Date.**: 2026-06-20.
- **Expected output**: fail before production fix because `all good` after server-authored confirmation repeats `Please confirm this appointment` and creates no event.
- **Actual outcome**: expected fail. The final assistant reply repeated `Please confirm this appointment: Service: Dental Cleaning Time: 06/23/2026 09:00 (UTC) Name: Tim Phone: 6692048541` instead of booking.
- **Diagnostic artifacts**: `Portal.UiTests/TestResults/FIX-043-prefix-escalated.trx`.
- **Environment notes**: `/Chats` readiness returned HTTP 200. First sandboxed UI run failed before scenario at Playwright startup (`TargetClosedException`); escalated rerun reached the user-visible expected fail trace.

## Backend verification

- **Pre-fix regression command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FIX043 -p:UseSharedCompilation=false`.
- **Pre-fix regression result**: expected fail, 3 failed / 2 passed. Failures: `all good` and `I confirm` after awaiting confirmation returned `NeedsConfirmation`, and prompt guardrail text was missing.
- **Post-fix FIX-043 command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FIX043 -p:UseSharedCompilation=false`.
- **Post-fix FIX-043 result**: passed, 5/5.
- **Post-fix regression command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FIX043|FIX042|FIX041|FIX040|FIX039|FB047|FB048" -p:UseSharedCompilation=false`.
- **Post-fix regression result**: passed, 77/77.
- **Known adjacent regression note**: the originally planned broader filter including `FIX038` produced 78/80 pass with 2 `FIX038_GenericCalendarServiceParserTests` failures returning `Unavailable` because those tests use fixed `now = 2026-06-17` while `CalendarAvailabilityService` compares requested dates to real `DateTime.UtcNow`; on 2026-06-20 the seeded 2026-06-19 slot is in the past. This is an existing date-sensitive test issue, not caused by FIX-043 confirmation changes.

## Build / schema / env checks

- **Solution/project build**: `dotnet build Portal.sln --no-restore -p:UseSharedCompilation=false` failed only on the known local SSDT blocker: `Database.sqlproj` missing `Microsoft.Data.Tools.Schema.SqlTasks.targets`. Fallback builds passed for `Portal/Portal.csproj`, `ChatWebApp/ChatWebApp.csproj`, `Portal.Tests/Portal.Tests.csproj`, and `Portal.UiTests/Portal.UiTests.csproj`.
- **Database schema diff**: pass; `git diff --name-only -- Database ...` returned no changed schema files.
- **`.env.example` diff**: pass; no `.env.example` or appsettings changes.
- **Observability/security**: pass; no new logging was added, so no raw confirmation text/PII/secrets are introduced into logs.

## Post-fix UI evidence

- **Team.**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_043_calendar_confirmation_flow --logger "trx;LogFileName=FIX-043-postfix-escalated.trx"` after rebuilding/recreating compose runtime with `docker compose -f Util/docker-compose.yml up --build -d`.
- **Date.**: 2026-06-20.
- **The result**: passed, 1/1. After `all good`, ChatWebApp receives booked confirmation and exactly one AI calendar event is created.
- **Diagnostic artifacts**: `Portal.UiTests/TestResults/FIX-043-postfix-escalated.trx`.

## Commit trace

- **Branch**: `FIX-043-calendar-confirmation-flow`
- **Expected commit**: `fix(FIX-043): calendar-confirmation-flow`
- **Final commit hash**: final hash is reported in the final response; embedding a commit's own hash in-tree would change the hash during amend.
