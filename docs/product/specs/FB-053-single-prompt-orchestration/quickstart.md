# Quickstart: FB-053 Single prompt orchestration

## 1. Build

```powershell
dotnet build Portal.sln --no-restore
```

If solution build is blocked by local SSDT/Database tooling, run the smallest project-level fallback and record the blocker:

```powershell
dotnet build Portal/Portal.csproj --no-restore /p:UseSharedCompilation=false
dotnet build Portal.Tests/Portal.Tests.csproj --no-restore /p:UseSharedCompilation=false
dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore /p:UseSharedCompilation=false
```

## 2. Backend tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB053|SinglePrompt|ChatOrchestration|CalendarAppointment|Prompt|StructuredData"
```

Expected coverage:
- full Portal-authored prompt reaches the model that writes user-facing replies
- greeting `Hi` in dental appointment prompt gets a model-authored one-question response
- generic `NeedsMoreInformation` server-authored multi-field prompt is absent in normal model-enabled turns
- happy path does not require separate structured/calendar LLM extractors for user-facing behavior
- model envelope parse/validation/reject and exactly one repair retry
- state update alias mapping between owner fields and appointment draft fields
- internal action envelope applies only validated non-terminal state before action
- `find_slots` action produces bounded server-supplied slots only after explicit request
- selected slot ordinal/natural-language references resolve to server slot IDs
- invalid service, out-of-horizon date, unavailable/stale slot and confirmation-required results are model-authored after server result
- successful booking creates exactly one `CalendarEvent`
- duplicate/idempotent booking does not create a second event
- composite completion remains server-gated
- bot paused skips model/action loop

## 3. Prompt and docs contract checks

Implementation must create or update:

```text
docs/Chat-Runtime-Prompt-Contract.md
```

Check that the docs and tests name the server-parsed contract fields:

```powershell
rg -n "assistant_message|state_update|requested_server_action|find_slots|available_slots|server_validation_result" docs/Chat-Runtime-Prompt-Contract.md specs/FB-053-single-prompt-orchestration/contracts Portal.Tests
```

Expected docs coverage:
- owner-authored `Dialog instructions` vs `Extraction rules`
- machine-readable service whitelist and required booking fields
- model envelope
- structured business JSON shape
- appointment draft/action fields
- calendar context
- `available_slots` with slot IDs
- server validation result
- completion/readiness hints and retry/error fields
- safe examples for greeting, missing field collection, slot suggestion, selected slot validation, confirmation-required booking and unavailable-slot recovery

## 4. UI/e2e readiness

Check whether Portal is available:

```powershell
Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats
```

If Portal is not running, start Portal and ChatWebApp through compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` returns an HTTP response before running UI tests.

## 5. UI/e2e tests

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB053
```

Expected e2e scenarios in `Portal.UiTests/FB-053-single-prompt-orchestration.cs`:
- dental prompt first `Hi` produces a natural model-authored dental-agent question
- generic multi-field server missing prompt is absent
- `find_slots` path offers only server-supplied slots
- selecting a slot leads to server-validated confirmation/booking flow
- completed state appears only after deterministic server success

All Playwright tests must launch browser through `Portal.UiTests/UiBrowserLauncher.cs`.

Guard against direct browser launches:

```powershell
rg -n "Chromium\\.LaunchAsync" Portal.UiTests -g "!UiBrowserLauncher.cs" -g "!README.md"
```

If compose was started only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

## 6. Database and config checks

Baseline expectation:
- no EF migrations
- no `Database` project schema diff
- no `.env.example` changes
- no new external connection or secret

Suggested checks:

```powershell
git diff --name-only -- Database Portal/Data .env.example Portal/.env.example ChatWebApp/.env.example Util/.env.portal.example
```

If implementation discovers durable action/slot correlation is unavoidable, update `spec.md`, `plan.md`, `data-model.md` and Database sync plan before coding schema changes.

## 7. Feature Backlog closeout

After implementation and successful checks, update only `docs/Feature-Backlog.md` item `FB-053` from `[ ]` to `[x]` before final commit.

Before final commit/report, verify there is no open FB-053 line:

```powershell
rg -n "FB-053" docs/Feature-Backlog.md
```

If any required check cannot run or the feature is blocked, keep the backlog item open and record the blocker/residual risk.

## Implementation Run Notes - 2026-06-23

- `dotnet build Portal/Portal.csproj --no-restore /p:UseSharedCompilation=false`: passed with existing nullable warnings.
- `dotnet build Portal.Tests/Portal.Tests.csproj --no-restore /p:UseSharedCompilation=false`: passed with existing warnings.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter FB053`: passed, 23 tests.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter "FB053|SinglePrompt|ChatOrchestration|CalendarAppointment|Prompt|StructuredData"`: passed, 112 tests.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore /p:UseSharedCompilation=false`: passed.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-build --filter FB053`: passed with 1 skipped FB-053 skeleton test.
- `dotnet build Portal.sln --no-restore /p:UseSharedCompilation=false`: blocked by local SSDT target missing for `Database/Database.sqlproj`; Portal, ChatWebApp, Portal.Tests and Portal.UiTests built before the solution failure.
- `Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats`: failed because no local Portal process was listening.
- `rg -n "Chromium\.LaunchAsync" Portal.UiTests -g "!UiBrowserLauncher.cs" -g "!README.md"`: no direct feature-specific browser launches found.
- `rg -n "assistant_message|state_update|requested_server_action|find_slots|available_slots|server_validation_result" docs/Chat-Runtime-Prompt-Contract.md specs/FB-053-single-prompt-orchestration/contracts Portal.Tests`: passed; docs, contracts and tests reference the server-parsed runtime fields.
- `git diff --name-only -- Database Portal/Data .env.example Portal/.env.example ChatWebApp/.env.example Util/.env.portal.example`: no baseline Database, EF model or env/config changes from this implementation.

## Completion Run Notes - 2026-06-23

- `dotnet build Portal/Portal.csproj --no-restore /p:UseSharedCompilation=false`: passed with existing nullable warnings.
- `dotnet build Portal.Tests/Portal.Tests.csproj --no-restore /p:UseSharedCompilation=false`: passed with existing warnings.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter FB053`: passed, 30 tests.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter "FB053|SinglePrompt|ChatOrchestration|CalendarAppointment|Prompt|StructuredData"`: passed, 119 tests.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore /p:UseSharedCompilation=false`: passed with 0 warnings.
- `Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats`: initially connection refused; `docker compose -f Util/docker-compose.yml up --build -d` was attempted but Docker Desktop daemon was unavailable (`dockerDesktopLinuxEngine` pipe missing). Fallback local `dotnet run --no-build --no-launch-profile` was used for Portal on `http://localhost:64921` and ChatWebApp on `http://localhost:2515` with `CHAT_ATTACHMENTS_STORAGE_ROOT` set to a workspace temp directory. Portal readiness returned HTTP 302 to login, ChatWebApp readiness returned HTTP 200.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-build --settings Portal.UiTests/portal-ui.local.runsettings --filter FB053`: passed, 1 test, 0 skipped. Playwright and local servers required escalation for user-profile DataProtection/browser-driver access in this sandboxed run.
- `dotnet build Portal.sln --no-restore /p:UseSharedCompilation=false`: Portal, ChatWebApp, Portal.Tests and Portal.UiTests built, then solution build was blocked by local SSDT target missing for `Database/Database.sqlproj`.
- `rg -n "Chromium\.LaunchAsync" Portal.UiTests -g "!UiBrowserLauncher.cs" -g "!README.md"`: no direct feature-specific browser launches found.
- `rg -n "assistant_message|state_update|requested_server_action|find_slots|available_slots|server_validation_result" docs/Chat-Runtime-Prompt-Contract.md specs/FB-053-single-prompt-orchestration/contracts Portal.Tests`: passed; docs, contracts and tests reference the server-parsed runtime fields.
- `git diff --name-only -- Database Portal/Data .env.example Portal/.env.example ChatWebApp/.env.example Util/.env.portal.example`: no baseline Database, EF model or env/config changes from this implementation.
- `git diff --name-only -- Portal/Views Portal/wwwroot docs/Portal-UI-Conventions.md UILib`: no Portal UI/navigation or UILib implementation changes from this feature.

Current blocker/residual risk: no FB-053 blocker remains. Full ChatWebApp FB-053 e2e is no longer skipped and `docs/Feature-Backlog.md` can be closed for `FB-053`.
