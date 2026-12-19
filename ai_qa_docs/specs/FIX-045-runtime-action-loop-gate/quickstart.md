# Quickstart: FIX-045 runtime action loop gate

## Pre-Fix Evidence

- Date: 2026-06-24
- Branch: `FIX-045-runtime-action-loop-gate`
- Expected defect: follow-up envelopes can request another server action and still persist their internal `assistant_message`; `preferred_date_time` can fail to populate draft/action date and time.

### UI Diagnostic

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_045_runtime_action_loop_gate
```

Setup: `http://localhost:64921/Chats` was not running. `docker compose -f Util/docker-compose.yml up --build -d` was attempted and failed because Docker Desktop daemon was unavailable (`dockerDesktopLinuxEngine` pipe missing). Portal was started locally with:

```powershell
ASPNETCORE_URLS=http://localhost:64921 ASPNETCORE_ENVIRONMENT=Development dotnet run --project Portal/Portal.csproj --no-launch-profile --no-build
```

Result: PASSED as diagnostic trace, 1/1. The test captured the existing Session Debug Panel path showing a runtime `requested_server_action` response and the visible internal text `Requesting available slots for 2026-06-29 at 13:00.`.

### Backend Reproduction

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FIX045
```

Result: EXPECTED FAIL before production fix, 3/3 failed.

- `RuntimeActionFollowUp_WithRequestedServerAction_IsRepairedBeforeVisibleReply`: expected a repair call count of 3, observed 2, proving the follow-up action envelope was accepted as visible output.
- `RuntimeEnvelopeParser_MapsPreferredDateTimeUsingUsFormat`: `preferred_date_time: "06/29/2026 1:00 PM"` did not populate `LocalDate`.
- `CalendarActionExecutor_ValidateAppointment_UsesPreferredDateTimeUsFormatArguments`: `preferred_date_time` action argument returned `invalid/MissingRequiredAppointmentFields`.

## Post-Fix Verification

### Backend Regression

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX045|FB053"
```

Result: PASSED, 34/34.

### UI Diagnostic

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_045_runtime_action_loop_gate
```

Setup: `http://localhost:64921/Chats` was not running. Compose was attempted and failed because Docker Desktop daemon was unavailable, then Portal was started locally with `dotnet run --project Portal/Portal.csproj --no-launch-profile --no-build`.

Result: PASSED, 1/1. Local Portal process was stopped after the test.

### Build

Command:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Result: PASSED.

```text
Build succeeded.
    0 Warning(s)
    0 Error(s)
```

## Scope Checks

- Database changes: none (`Database/` unchanged).
- `.env.example` changes: none.
- Secret/PII logging: use existing sanitized debug entries; no new user PII or secrets are logged.
