# Quickstart: FIX-041 Calendar natural date server validation

## Purpose of verification

ChatWebApp appointment flow with a selected calendar handles month-name dates server-side: ZZXPH0Zcreates a `CalendarEvent` when allowed, and provider prompt no longer encourages invented availability verdicts.

## Pre-fix UI evidence

- **Team.**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-build --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_041_calendar_natural_date_server_validation --logger "trx;LogFileName=FIX-041-prefix-escalated.trx"` with local Portal/ChatWebApp harness and writable DataProtection key directories under `TestResults/FIX-041-local-run`.
- **Date.**: 2026-06-18.
- **Expected output**: fail before production fix because no AI `CalendarEvent` is created for month-name date/time and server-authored booking confirmation is absent.
- **Actual outcome**: expected fail. The latest assistant reply came from provider-style availability simulation: `For the consultation on June 22 at 1pm, do any of these time slots work for you...`, listing unrelated `06/18` and `06/19` slots instead of booking the requested month-name slot.
- **Diagnostic artifacts**: `Portal.UiTests/TestResults/FIX-041-prefix-escalated.trx`; app logs under `TestResults/FIX-041-local-run/portal-prefix.out.log` and `TestResults/FIX-041-local-run/chatwebapp-prefix.out.log`.
- **Environment note**: first sandboxed Playwright run failed at driver startup with `EPERM` on the user profile path, so the pre-fix UI trace was rerun with approved escalated permissions.

## Backend verification

- **Pre-fix regression command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FIX041 -p:UseSharedCompilation=false`.
- **Pre-fix regression result**: expected fail, 8 failed / 0 passed before production fix. Failures covered null `LocalDate` for `July 3`/`Jul 3rd`/`September 1st`/`Sept 2`, incorrect service inference from `July 3 at 1pm`, provider calls during orchestration, and missing prompt guardrail.
- **Post-fix regression command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FIX041|FIX040|FIX039|FIX038|FB047" -p:UseSharedCompilation=false`.
- **Post-fix regression result**: passed, 45/45. `FIX041` subset passed 8/8.

## Build / schema / env checks

- **Solution/project build**: `dotnet build Portal.sln --no-restore -p:UseSharedCompilation=false` failed only on the known local SSDT blocker: `Database.sqlproj` missing `Microsoft.Data.Tools.Schema.SqlTasks.targets`. Fallback builds passed for `Portal/Portal.csproj`, `ChatWebApp/ChatWebApp.csproj`, `Portal.Tests/Portal.Tests.csproj`, and `Portal.UiTests/Portal.UiTests.csproj`.
- **Database schema diff**: pass; `git diff --name-only -- Database ...` returned no changed schema files.
- **`.env.example` diff**: pass; no `.env.example` or appsettings changes.
- **Observability/security**: pass; no new raw transcript logging, secrets or excessive PII. Existing appointment booking/rejection logs remain unchanged.

## Post-fix UI evidence

- **Team.**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-build --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_041_calendar_natural_date_server_validation --logger "trx;LogFileName=FIX-041-postfix-escalated.trx"` with local Portal/ChatWebApp harness and writable DataProtection key directories under `TestResults/FIX-041-local-run`.
- **Date.**: 2026-06-18.
- **The result**: passed, 1/1. The same UI flow creates exactly one AI `CalendarEvent` at the selected month-name date/time and shows server-authored booking confirmation.
- **Diagnostic artifacts**: `Portal.UiTests/TestResults/FIX-041-postfix-escalated.trx`; app logs under `TestResults/FIX-041-local-run/portal-postfix.out.log` and `TestResults/FIX-041-local-run/chatwebapp-postfix.out.log`.

## Commit trace

- **Branch**: `FIX-041-calendar-natural-date-server-validation`
- **Expected commit**: `fix(FIX-041): calendar-natural-date-server-validation`
- **Final commit hash**: final hash is reported in the final response; embedding a commit's own hash in-tree would change the hash during amend.
