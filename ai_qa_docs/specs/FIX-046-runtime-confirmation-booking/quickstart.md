# Quickstart: FIX-046 runtime confirmation booking

## Pre-Fix Evidence

- Date: 2026-06-24
- Branch: `FIX-046-runtime-confirmation-booking`
- Expected defect: after server validation returns `requires_confirmation`, semantic client approval does not deterministically book; model follow-up tries `book_appointment` and runtime fails with `UnexpectedFollowUpServerAction`.

### UI Diagnostic

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_046_runtime_confirmation_booking
```

Result: PASS after local Portal fallback. Docker compose was unavailable because Docker Desktop daemon was not running (`dockerDesktopLinuxEngine` pipe missing). Local fallback:

```powershell
$env:ASPNETCORE_URLS='http://localhost:64921'; $env:ASPNETCORE_ENVIRONMENT='Development'; dotnet run --project Portal/Portal.csproj --no-launch-profile
```

UI diagnostic result before production fix:

```text
Passed! - Failed: 0, Passed: 1, Skipped: 0, Total: 1
```

### Backend Reproduction

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FIX046
```

Result before production fix:

```text
Failed! - Failed: 8, Passed: 0, Skipped: 0, Total: 8
```

Expected failures showed runtime still called the model after `requires_confirmation`, `validate_appointment` left draft status as `ReadyForValidation`, and prompt declarations used an obsolete fallback version marker when the prompt contained multiple JSON blocks.

## Post-Fix Verification

### Backend Regression

Command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX046|FIX045|FB053|FIX043"
```

Result after fix:

```text
Passed! - Failed: 0, Passed: 48, Skipped: 0, Total: 48
```

### UI Diagnostic

Command:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_046_runtime_confirmation_booking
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

- Database changes: none (`git status --short -- Database .env.example` returned no changes).
- `.env.example` changes: none.
- `docs/sample_prompt.txt`: updated prompt guidance for server-authored confirmation and semantic approvals.
- Secret/PII logging: uses existing sanitized debug entries; no new secrets are logged.
