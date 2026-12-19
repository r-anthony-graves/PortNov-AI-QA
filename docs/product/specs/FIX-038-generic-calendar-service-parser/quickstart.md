# Quickstart: FIX-038 Generic calendar service parser

## Pre-fix UI trace

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_038_generic_calendar_service_parser
```

Expected before production fix: fail because ChatWebApp receives repeated `What service are you interested in?` after prior `Tire replacement` and current `Next Friday 1pm`.

Result 2026-06-17: failed as expected before production fix. The UI trace reached the owner-reported state and failed with `Assert.DoesNotContain() Failure` because the transcript contained `What service are you interested in?` after `Tire replacement` and `Next Friday 1pm`.

## Backend checks

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX038|FB047"
```

Expected: generic service inference and existing FB-047 booking regressions pass.

Result 2026-06-17: passed. `Portal.Tests` reported 30/30 passing for `FIX038|FB047`.

## Post-fix UI trace

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_038_generic_calendar_service_parser
```

Expected after fix: pass; response does not repeat the service question and appointment event is created for `Tire replacement`.

Result 2026-06-17: passed. `Portal.UiTests` reported 1/1 passing for `FIX_038_generic_calendar_service_parser`; the transcript no longer repeats the service question and an AI calendar event is created.

## Build

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Result 2026-06-17: passed. `dotnet build Portal/Portal.csproj --no-restore` completed with 0 warnings and 0 errors.

## Schema/config/security

- Database schema changes: none.
- `.env.example` changes: none.
- Logs must not include raw transcript, event notes, service text or secrets.
- Verified 2026-06-17: changed files do not include `Database/` or `.env.example`; no new logging statements were added for transcript, service text, event notes or secrets.

## Commit

Expected final commit on `FIX-038-generic-calendar-service-parser`:

```text
fix(FIX-038): generic-calendar-service-parser
```
