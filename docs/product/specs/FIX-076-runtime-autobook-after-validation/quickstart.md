# Quickstart: FIX-076 runtime autobook after validation

## Pre-Fix Evidence

- Date: 2026-07-23
- Branch: `FIX-076-runtime-autobook-after-validation`
- Expected defect: `validate_appointment` can return `status=succeeded` for an exact no-confirmation appointment, but no `book_appointment` server action runs, `bookedEventId` remains null and the visible reply is model-authored.

### UI Diagnostic

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_076_runtime_autobook_after_validation
```

Result before production fix:

```text
Passed! - Failed: 0, Passed: 1, Skipped: 0, Total: 1
```

Readiness notes:

- Initial `GET http://localhost:64921/Chats` refused connection.
- Started compose stack for UI verification:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

- Readiness after compose: `HTTP 200`.

### Backend Reproduction

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FIX076
```

Result before production fix:

```text
Failed! - Failed: 1, Passed: 1, Skipped: 0, Total: 2
```

Expected failure:

- Runtime no-confirmation `validate_appointment` path persisted a model-authored follow-up instead of booking. The failing assertion showed two provider requests: initial `validate_appointment`, then `RuntimeActionFollowUp` with `server_validation_result.status=succeeded` and `bookedEventId=null`.
- Confirmation-required validation remained server-authored and passed.

## Post-Fix Verification

### Backend Regression

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX076|FIX046|FIX047|FIX045|FB053"
```

Result after fix:

```text
Passed! - Failed: 0, Passed: 48, Skipped: 0, Total: 48
```

Focused `FIX076` regression was also run first and passed:

```text
Passed! - Failed: 0, Passed: 2, Skipped: 0, Total: 2
```

### UI Diagnostic

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_076_runtime_autobook_after_validation
```

Result after fix:

```text
Passed! - Failed: 0, Passed: 1, Skipped: 0, Total: 1
```

Post-fix UI readiness:

- Rebuilt and restarted the compose stack from current source with `docker compose -f Util/docker-compose.yml up --build -d`.
- Readiness after rebuild: `HTTP 200`.
- Stopped the compose stack after the UI run with `docker compose -f Util/docker-compose.yml down`.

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

- Database changes: none (`git status --short -- Database .env.example Portal/.env.example ChatWebApp/.env.example` returned no files).
- `.env.example` changes: none.
- Browser launch: `Portal.UiTests/FIX-076-runtime-autobook-after-validation.cs` uses `UiBrowserLauncher`; scan for direct `Chromium.LaunchAsync` and manual `PORTAL_UI_*` handling returned no matches.
- Secret/PII logging: no new secrets or extra PII in user-facing text; added sanitized deterministic runtime debug decision for validation-to-booking.
