# Quickstart: FB-052 Prompt-derived flow gate

## Actual verification - 2026-06-20

- `dotnet build Portal/Portal.csproj --no-restore /p:UseSharedCompilation=false` - passed.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore /p:UseSharedCompilation=false` - passed.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB052|StructuredData|CalendarAppointment|CompletionDetection|ChatOrchestration|PromptFlow" /p:UseSharedCompilation=false` - passed, 70 tests.
- `Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats` - HTTP 200; compose was not started.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB052 --no-restore /p:UseSharedCompilation=false` - passed, 1 UI/e2e test. In the managed sandbox, Playwright failed before browser launch at `Playwright.CreateAsync()` for both FB-052 and existing FB-051; rerun with sandbox escalation passed.
- `dotnet build Portal.sln --no-restore /p:UseSharedCompilation=false` - project build reached Portal, Portal.UiTests, ChatWebApp and Portal.Tests, but solution build failed on `Database/Database.sqlproj` because local dotnet CLI cannot import SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets`. This is a tooling blocker for solution-level build only; project-level fallback passed.
- `rg -n "Chromium\\.LaunchAsync" Portal.UiTests -g "!UiBrowserLauncher.cs" -g "!README.md"` - no direct browser launches found.
- Schema/config/UI scope check - no changes under `Database/`, `Portal/Data/ApplicationDbContext.cs`, migration folders, `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example`, `Util/.env.portal.example`, `Portal/Views/` or `Portal/wwwroot/`.
- `rg -n "\\b(age|weight|height)\\b" Portal/Services/ChatAi Portal/Services/Calendars Portal.Tests/ChatAi/FB052_PromptFlowGateTests.cs Portal.UiTests/FB-052-prompt-flow-gate.cs` - runtime has no matches; one intentional FB-052 test prompt mentions these words in `Dialog instructions` to prove they do not create blocking fields.

## 1. Build

```powershell
dotnet build Portal.sln --no-restore
```

If solution build is blocked by local tooling, run the smallest project-level fallback and record the blocker in the final report.

## 2. Backend tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB052|StructuredData|CalendarAppointment|CompletionDetection|ChatOrchestration|PromptFlow"
```

Expected coverage:
- arbitrary required fields such as `vehicle_make`, `policy_number`, `preferred_language`
- output-shape-only fields remain optional
- provider `missingFields=[]` or `isComplete=true` is overridden when required values are absent
- one missing structured field is requested per turn
- mixed flow blocks final confirmation/booking until structured fields are complete
- appointment-only completes after booking
- structured-only completes after required data
- mixed flow completes only after both structured data and appointment booking
- bot paused skips all runtime flow work
- completion side effects are idempotent

## 3. Prompt contract tests

Add or update prompt-focused tests to assert:
- structured extraction prompt names `Extraction rules` as required-field source
- prompts preserve generic field keys
- prompts instruct one missing required field per turn
- prompts keep calendar validation and final booking server-owned
- prompts do not rely on `age`, `weight` or `height`

## 4. UI/e2e readiness

Check whether Portal is available:

```powershell
Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats
```

If Portal is not running, start the compose stack:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` returns HTTP response before running UI tests.

## 5. UI/e2e tests

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB052
```

Expected e2e scenarios in `Portal.UiTests/FB-052-prompt-flow-gate.cs`:
- structured-only arbitrary required fields complete and show completed state only after all required fields are present
- appointment-only booking completes without required structured data
- mixed flow asks missing arbitrary structured fields one per turn, does not create event or show completed state early, then creates calendar event and completes after booking

All Playwright tests must launch browser through `Portal.UiTests/UiBrowserLauncher.cs`.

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

If implementation discovers that schema metadata is unavoidable, update `spec.md`, `plan.md` and Database sync plan before coding that change.

## 7. Feature Backlog closeout

After implementation and successful checks, update only `docs/Feature-Backlog.md` item `FB-052` from `[ ]` to `[x]` before final commit.

If any required check cannot run, keep the backlog item open or report the blocker clearly.
