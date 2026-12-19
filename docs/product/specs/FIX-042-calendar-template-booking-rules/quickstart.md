# Quickstart: FIX-042 Calendar template booking rules

## Purpose of verification

ChatWebApp appointment flow with a selected calendar honors chat-template prompt requirements beforecreating calendar events: unsupported service is blocked, required phone is requested and allowed service with phonestill books through deterministic calendar services.

## Pre-fix UI evidence

- **Team.**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_042_calendar_template_booking_rules --logger "trx;LogFileName=FIX-042-prefix-escalated-3.trx"` with local Portal/ChatWebApp harness, `CHAT_ATTACHMENTS_STORAGE_ROOT` under `TestResults/FIX-042-local-run/attachments`, and approved escalated permissions for DataProtection/browser access.
- **Date.**: 2026-06-18.
- **Expected output**: fail before production fix because server-authored booking is created after unsupported `tire change` + valid date/time instead of blocking the appointment.
- **Actual outcome**: expected fail. The latest assistant reply was server-authored booking confirmation: `Thank you, you are booked for 06/22/2026 at 13:00.`
- **Diagnostic artifacts**: `Portal.UiTests/TestResults/FIX-042-prefix-escalated-3.trx`; app logs under `TestResults/FIX-042-local-run/portal-prefix-escalated-3.job.log` and `TestResults/FIX-042-local-run/chatwebapp-prefix-escalated-3.job.log`.
- **Environment notes**: compose was unavailable because Docker daemon was not running. First sandboxed local harness hit DataProtection key-ring access denial; an intermediate escalated run exposed missing `CHAT_ATTACHMENTS_STORAGE_ROOT`; final pre-fix trace used a workspace attachment root.

## Backend verification

- **Pre-fix regression command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FIX042 -p:UseSharedCompilation=false`.
- **Pre-fix regression result**: expected fail, 3 failed / 0 passed. Failures showed unsupported service and missing phone returned `Booked` instead of `NeedsMoreInformation`, and latest `consultation + phone` still booked with stale `Service: Tire change` notes.
- **Post-fix regression command**: planned `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FIX042|FIX041|FIX040|FIX039|FIX038|FB047" -p:UseSharedCompilation=false`.
- **Post-fix regression result**: passed, 48/48 for `FIX042|FIX041|FIX040|FIX039|FIX038|FB047`. `FIX042` subset passed 3/3.

## Build / schema / env checks

- **Solution/project build**: `dotnet build Portal.sln --no-restore -p:UseSharedCompilation=false` failed only on the known local SSDT blocker: `Database.sqlproj` missing `Microsoft.Data.Tools.Schema.SqlTasks.targets`. Fallback builds passed for `Portal/Portal.csproj`, `ChatWebApp/ChatWebApp.csproj`, `Portal.Tests/Portal.Tests.csproj`, and `Portal.UiTests/Portal.UiTests.csproj`.
- **Database schema diff**: pass; `git diff --name-only -- Database ...` returned no changed schema files.
- **`.env.example` diff**: pass; no `.env.example` or appsettings changes.
- **Observability/security**: pass; no raw transcript, service text or phone values are logged. New coordinator rejection logs use sanitized reason codes (`UnsupportedService`, `MissingRequiredPhone`) only.

## Post-fix UI evidence

- **Team.**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_042_calendar_template_booking_rules --logger "trx;LogFileName=FIX-042-postfix-escalated.trx"` with the same local Portal/ChatWebApp harness and workspace attachment root.
- **Date.**: 2026-06-18.
- **The result**: passed, 1/1. The same unsupported-service flow returns call-office guidance and creates no AI calendar event.
- **Diagnostic artifacts**: `Portal.UiTests/TestResults/FIX-042-postfix-escalated.trx`; app logs under `TestResults/FIX-042-local-run/portal-postfix-escalated.job.log` and `TestResults/FIX-042-local-run/chatwebapp-postfix-escalated.job.log`.

## Commit trace

- **Branch**: `FIX-042-calendar-template-booking-rules`
- **Expected commit**: `fix(FIX-042): calendar-template-booking-rules`
- **Final commit hash**: final hash is reported in the final response; embedding a commit's own hash in-tree would change the hash during amend.
