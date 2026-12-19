# Quickstart: FIX-047 runtime appointment action routing

## Pre-Fix Evidence

- Date: 2026-06-24
- Branch: `FIX-047-runtime-appointment-action-routing`
- Expected defect: exact date/time can be routed through `find_slots`; after server returns a matching slot, model attempts `validate_appointment` in a follow-up and runtime fails with `UnexpectedFollowUpServerAction`.

### UI Diagnostic

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_047_runtime_appointment_action_routing
```

Result before production fix: PENDING.

Result before production fix:

```text
Passed! - Failed: 0, Passed: 1, Skipped: 0, Total: 1
```

Readiness notes:

- `GET http://localhost:64921/Chats` initially refused connection.
- `docker compose -f Util/docker-compose.yml up --build -d` was unavailable because Docker Desktop daemon was not running (`dockerDesktopLinuxEngine` pipe missing).
- Local fallback used:

```powershell
$env:ASPNETCORE_URLS='http://localhost:64921'; $env:ASPNETCORE_ENVIRONMENT='Development'; dotnet run --project Portal/Portal.csproj --no-launch-profile
```

### Backend Reproduction

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FIX047
```

Result before production fix: PENDING.

Result before production fix:

```text
Failed! - Failed: 2, Passed: 1, Skipped: 0, Total: 3
```

Expected failures:

- `RuntimeExactDateTime_FindSlotsRequest_IsRoutedToValidation`: provider was called twice because exact date/time still executed `find_slots` and required a model follow-up instead of direct validation.
- `RuntimeSelectedOfferedSlot_FindSlotsRequest_IsRoutedToValidation`: selected offered slot still executed another `find_slots` lookup instead of validation.

Passing control:

- `RuntimeAvailabilityQuestion_FindSlotsStillShowsOptions` confirmed open availability lookup still uses `find_slots`.

## Post-Fix Verification

### Backend Regression

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX047|FIX046|FIX045|FB053"
```

Result after fix:

```text
Passed! - Failed: 0, Passed: 46, Skipped: 0, Total: 46
```

### UI Diagnostic

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_047_runtime_appointment_action_routing
```

Result after fix:

```text
Passed! - Failed: 0, Passed: 1, Skipped: 0, Total: 1
```

### Build

Command:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Result after fix:

```text
Build succeeded.
0 Warning(s)
0 Error(s)
```

## Scope Checks

- Database changes: none (`git status --short -- Database .env.example Portal/.env.example ChatWebApp/.env.example` returned no changes).
- `.env.example` changes: none.
- `docs/sample_prompt.txt`: update prompt guidance for deterministic appointment action policy.
- Secret/PII logging: use existing sanitized debug entries; do not add raw transcript snippets beyond existing debug behavior.
