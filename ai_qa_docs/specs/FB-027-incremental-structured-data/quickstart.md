# Quickstart: FB-027 Incremental Structured Data Collection

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Preconditions

- Work on branch `FB-027-incremental-structured-data`.
- Use `specs/FB-027-incremental-structured-data/spec.md` and this plan as source of truth.
- Do not use EF migrations. Database schema changes go through `Database`.
- Do not add new env variables unless implementation unexpectedly introduces new bootstrap configuration.

## Build

Preferred:

```powershell
dotnet build Portal.sln
```

Known local caveat: full solution build may fail when SSDT targets for `Database.sqlproj` are unavailable. If that happens, record the blocker and run relevant .NET project builds:

```powershell
dotnet build Portal/Portal.csproj
dotnet build ChatWebApp/ChatWebApp.csproj
dotnet build Portal.Tests/Portal.Tests.csproj
dotnet build Portal.UiTests/Portal.UiTests.csproj
```

## Backend Tests

Suggested focused filters after implementation:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~StructuredDataCollection|FullyQualifiedName~ChatOrchestration|FullyQualifiedName~ChatPromptBuilder"
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatSessionDashboard"
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatAiSchema|FullyQualifiedName~ChatSessionSchema"
```

Required coverage:

- Simple mode updates current JSON after each client message.
- Partial simple data keeps unknown scalar fields `null`.
- Invalid provider JSON/envelope preserves previous state.
- `nextQuestion` is not persisted.
- Advanced mode still updates `ChatSessionFieldValues`.
- Current state is included in assistant prompt.
- `GenerateSummaryAsync` is not required for per-step collection.
- Dashboard maps advanced fields and simple current business JSON correctly.

## UI Tests

FB-027 changes existing Portal Sessions collected-fields behavior, so add/update feature-specific UI tests:

```text
Portal.UiTests/FB-027-incremental-structured-data.cs
```

Readiness check:

```powershell
try { Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing -TimeoutSec 10 } catch { $_.Exception.Message }
```

If Portal is not running and Docker/compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_027"
```

If compose was started only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

All Playwright tests must launch the browser via `Portal.UiTests/UiBrowserLauncher.cs`.

## Database Checks

Expected additive Database changes:

- `Database/dbo/Tables/ChatSessionStructuredDataStates.sql`
- `Database/Database.sqlproj` includes that table

Verify:

- FK to `dbo.ChatSessions`.
- Unique index/constraint for one row per session.
- Status check constraint.
- No `nextQuestion` column.
- No destructive changes to `ChatSessions`, `ChatSessionFieldValues` or `ChatSessionSummaries`.
- No EF migrations.

If remote sync is performed, use schema compare/sync against the development/test target and confirm the generated diff is additive.

## `.env.example`

No update expected. If implementation adds a new config key or provider endpoint, update `.env.example` with safe placeholders and no real secrets.

## Final Verification Notes

Record in implementation results:

- Build command result or SSDT blocker plus fallback builds.
- Backend test filters and results.
- UI readiness and Playwright result, or reason UI tests could not run.
- Database schema diff/sync validation.
- Confirmation that logs do not include raw transcript, full business JSON, contact details or provider secrets.

### 2026-05-11 Implementation Run

- `dotnet build Portal.Tests/Portal.Tests.csproj`: PASS; existing nullable warnings only.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj`: PASS.
- `dotnet build Portal.sln`: BLOCKED by missing local SSDT target for `Database/Database.sqlproj`; .NET projects compiled before the Database project blocker.
- Backend focused tests: PASS, `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~StructuredDataCollection|FullyQualifiedName~ChatOrchestration|FullyQualifiedName~ChatPromptBuilder|FullyQualifiedName~ChatSessionDashboard|FullyQualifiedName~ChatAiSchema|FullyQualifiedName~ChatTemplateDefaults"`.
- UI readiness: `GET http://localhost:64921/Chats` initially unavailable; compose stack was started with `docker compose -f Util/docker-compose.yml up --build -d`, readiness returned HTTP 200, then stack was stopped with `docker compose -f Util/docker-compose.yml down`.
- UI focused tests: PASS, `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB027"`.
- Database checks: `ChatSessionStructuredDataStates.sql` is additive, included in `Database.sqlproj`, has FK to `ChatSessions`, unique session index, status check and no `NextQuestion` column. Remote schema compare/sync was confirmed by the owner after the local implementation run.
- Env/config: no new environment variables were introduced; `.env.example` remains unchanged.
- Logging check: structured collection logs use IDs, counts and error categories; no raw transcript/full business JSON logging was added.
