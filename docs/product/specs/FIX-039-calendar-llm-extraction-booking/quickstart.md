# Quickstart: FIX-039 Calendar LLM Extraction Booking

## Pre-fix UI trace

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_039_calendar_llm_extraction_booking
```

Expected before production fix: fail or diagnostic failure because ChatWebApp receives `What service are you interested in?` after prior `need to replace spark plugs` and current `tomorrow 1pm`.

Result 2026-06-17: failed as expected before production fix. The UI trace reached the owner-reported state and failed with `Assert.DoesNotContain() Failure` because the transcript contained `What service are you interested in?` after `need to replace spark plugs` and `tomorrow 1pm`.

## Backend checks

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX039|FIX038|FB047|StructuredDataCollection"
```

Expected: calendar fallback extraction runs for calendar templates without extraction markers; coordinator does not bypass provider for missing intake details; existing FB-047 deterministic booking behavior remains green.

Result 2026-06-17: passed. `Portal.Tests.dll`: failed 0, passed 49, skipped 0. Coverage includes calendar fallback extraction without prompt markers, missing-detail `NoAction`, deterministic booking from existing LLM-extracted state without another provider call, and existing FIX-038/FB-047 regressions.

## Post-fix UI trace

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_039_calendar_llm_extraction_booking
```

Expected after fix: pass; response does not repeat `What service are you interested in?` and the spark-plug appointment is handled through LLM extraction plus deterministic booking.

Result 2026-06-17: passed. The UI trace seeds the prior LLM-extracted appointment reason in `ChatSessionStructuredDataState`, sends `tomorrow 1pm`, verifies no `What service are you interested in?` response, verifies the booking confirmation, and confirms an AI calendar event was persisted.

## Build

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Result 2026-06-17: passed with 0 warnings and 0 errors.

## Schema/config/security

- Database schema changes: none expected.
- `.env.example` changes: none expected.
- Logs must not include raw transcript, event notes, service text or secrets.

Result 2026-06-17: no `Database/`, `.env.example` or `Util/` changes for FIX-039. Production code changes reuse existing ID-only calendar/orchestration logs and do not add raw transcript, notes, service text or secret logging.

## Commit

Expected final commit on `FIX-039-calendar-llm-extraction-booking`:

```text
fix(FIX-039): calendar-llm-extraction-booking
```
