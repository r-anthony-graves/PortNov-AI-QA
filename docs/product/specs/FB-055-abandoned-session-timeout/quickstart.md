# Quickstart: FB-055 Automatic Abandoned Status for inactive chat sessions

## 1. Build

```powershell
dotnet build Portal.sln --no-restore
```

## 2. Backend Tests

Run feature-focused backend coverage:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB055|AbandonedSession"
```

Expected coverage:

- `ChatEvents/AbandonedTimeout` setting parsing/default in minutes
- old `AbandonedTimeoutHours` not read by runtime code
- eligible `Active -> AbandonedPlaceholder` transition
- scanner cadence/SLA check for transition within 1 minute after timeout
- final statuses skipped
- `AiState = FailedRecoverable` skipped
- no `AbandonedUtc` or transcript/attachment cleanup
- idempotent `ChatAbandoned` dispatch by `session:{sessionId}:abandoned`
- dispatch/email/webhook delivery failure after status transition leaves status abandoned and can retry safely
- ChatWebApp abandoned entry/message/attachment/stream rejection
- Dashboard/export/status mapping for persisted abandoned sessions

## 3. UI Test Readiness

Check Portal availability:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running, start Portal and ChatWebApp through compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` returns HTTP response.

## 4. UI Tests

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB055
```

Expected UI coverage:

- Portal Sessions list/detail shows `Abandoned`
- ChatWebApp old link for abandoned session shows Unable to log in
- no transcript, composer or upload controls are rendered in abandoned state
- direct message/attachment/stream paths are rejected safely
- desktop/mobile layouts have no incoherent overlap
- feature tests use `Portal.UiTests/UiBrowserLauncher.cs`

If compose was started only for these tests, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

## 5. Database Checks

Verify Database seed contains canonical minute setting:

```powershell
rg -n "AbandonedTimeout" Database/dbo/PostDeployment/SeedSettings.sql
```

Expected:

```text
ChatEvents / AbandonedTimeout / Number / 5
```

Verify no runtime code reads old hour setting:

```powershell
rg -n "AbandonedTimeoutHours" Portal ChatWebApp Portal.Tests Portal.UiTests
```

Expected:

- no production runtime reads;
- test/spec references only if explicitly checking legacy removal.

Verify no EF migrations were introduced:

```powershell
rg -n "MigrationBuilder|DbMigration" Portal Database
```

Expected:

- no new EF migration artifacts for FB-055.

## 6. Config Checks

No new external connection, secret, bootstrap setting or `.env.example` variable is expected.

Check:

```powershell
git diff -- .env.example
```

Expected:

- no FB-055 change unless implementation unexpectedly adds an external connection, which would require spec/plan update first.

## 7. Backlog Closeout

After successful implementation and verification:

1. Update exactly `docs/Feature-Backlog.md` item `FB-055` from `[ ]` to `[x]`.
2. Confirm no open FB-055 row remains:

```powershell
rg -n "\[ \].*FB-055|\[x\].*FB-055" docs/Feature-Backlog.md
```

3. Include the verification results in the final implementation report.

If implementation is blocked, leave `FB-055` open and document the blocker/residual risk in the final report.

## 8. Actual Verification

Date of inspection: 2026-06-25.

- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB055|AbandonedSession"`: Passed, 20 tests.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB055`: Passed, 2 tests.
- `dotnet build Portal.sln --no-restore`: dotnet CLI cannot build `Database.sqlproj` without SSDT targets.
- `C:\Program Files\Microsoft Visual Studio\18\Enterprise\MSBuild\Current\Bin\MSBuild.exe Portal.sln /t:Build /p:Restore=false /m`: Build succeeded, 0 warnings, 0 errors.
- `rg -n "AbandonedTimeoutHours" Portal ChatWebApp Portal.Tests Portal.UiTests Database docs specs/FB-055-abandoned-session-timeout`: no runtime reads; only spec/task/quickstart references and a negative schema assertion remain.
- `rg -n "Chromium\.LaunchAsync" Portal.UiTests/FB-055-abandoned-session-timeout.cs`: no direct Playwright browser launch calls.
- `git diff -- .env.example Portal/.env.example ChatWebApp/.env.example Util/.env*.example`: no FB-055 changes.

UI readiness note: Docker compose could not be used because the local Docker daemon was unavailable. Portal and ChatWebApp were started locally for the UI run, verified on `http://localhost:64921/Chats` and `http://localhost:2515`, then stopped after the tests.
