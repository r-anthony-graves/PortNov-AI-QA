# Quickstart: AI dialog engine

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Preconditions

- Current branch: `FB-008-ai-dialog-engine`.
- Active feature directory: `specs/FB-008-ai-dialog-engine`.
- FB-005, FB-006 and FB-007 artifacts are available: chat templates, required fields, links, password gate, sessions and transcript.
- Database schema changes are made only through `Database` project.
- EF migrations remain absent.
- LiteLLM integration key is provided locally via secret/environment and is not written to tracked files.

## Local Secret Setup

Use a local secret/environment mechanism for the LiteLLM key. The exact configuration key may be chosen during implementation, but the raw value must not be committed.

Example shape:

```powershell
$env:LiteLlm__ApiKey="<local test key>"
$env:LITELLM_API_KEY="<local test key>" # used by Util/docker-compose.yml
```

Provider base URL and model are runtime settings loaded from the local environment/env file used by Portal:

- `LiteLlm__BaseUrl`
- `LiteLlm__Model` (`llama3` in the local test env)
- streaming required: `true`

## Build Checks

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet build ChatWebApp/ChatWebApp.csproj --no-restore
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter ChatAi
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter ConditionalBranch
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter ChatSessions
```

Full solution build may require SSDT tooling:

```powershell
dotnet build Portal.sln --no-restore
```

If `Database.sqlproj` fails due to missing SSDT targets in local CLI, record the blocker and verify SQL files/schema diff through Visual Studio/SSDT.

## Verification Results 2026-05-01

- `dotnet build Portal/Portal.csproj --no-restore`: passed.
- `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`: passed.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "ChatAi|ConditionalBranch"`: passed, 45 tests.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter ConditionalBranch`: passed, 6 tests.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore`: passed after moving FB-008 UI tests into `Portal.UiTests/FB-008-ai-dialog-engine.cs`.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-build --list-tests --filter FullyQualifiedName~FB_008_ai_dialog_engine`: discovered 4 feature-specific FB-008 UI tests. Full browser run requires Portal/ChatWebApp and local `LITELLM_API_KEY`.
- `dotnet build Portal.sln --no-restore`: blocked by missing SSDT CLI target for `Database.sqlproj` (`Microsoft.Data.Tools.Schema.SqlTasks.targets`), while `Portal`, `ChatWebApp`, `Portal.Tests` and `Portal.UiTests` projects built.
- Raw LiteLLM key scan across `Portal`, `ChatWebApp`, `Database`, `specs/FB-008-ai-dialog-engine`, `Util/docker-compose.yml` and appsettings files: passed after compose was changed to read `LITELLM_API_KEY` from the local environment.
- EF migrations directory check: passed, no migrations directories found.

## Verification Results 2026-05-02

- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FullyQualifiedName~LiteLlmIntegration`: passed using `LiteLlm__BaseUrl` and `LiteLlm__Model` from the local env file.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter ChatAi`: passed, 42 tests.
- `Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats -TimeoutSec 10`: passed after starting compose.
- `docker compose -f Util/docker-compose.yml up --build -d`: passed; Portal and ChatWebApp ran through compose.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_008_ai_dialog_engine`: passed, 4 tests, including Portal branch rules, ChatWebApp streaming, validation guidance, conditional branch flow, and 390x844 mobile no-overflow assertions.
- `docker compose -f Util/docker-compose.yml down`: passed after UI tests.
- FB-008 schema files are included in `Database/Database.sqlproj` and local static SQL review found additive tables/indexes/constraints for FB-008 objects; remote DB schema compare/sync remains pending because `sqlpackage`/SSDT target tooling was not available in this shell.

## Portal / ChatWebApp Local Run

Run `Portal` in development mode:

```powershell
$env:ASPNETCORE_URLS="http://localhost:64921"
$env:ASPNETCORE_ENVIRONMENT="Development"
$env:LiteLlm__ApiKey="<local test key>"
dotnet run --project Portal/Portal.csproj --no-launch-profile
```

Run `ChatWebApp` against local Portal API:

```powershell
$env:PortalApi__BaseUrl="http://localhost:64921"
$env:PublicLinks__ServerBaseUrlOverride="https://chatby.link"
dotnet run --project ChatWebApp/ChatWebApp.csproj --no-launch-profile
```

## Manual Portal Checks

- Open `/Chats`.
- Create or edit a chat template with required fields.
- Open branch rules tab/section.
- Add a rule: source field, operator, compare value, dependent field, active state.
- Save and confirm notification appears through shared Portal notification stack.
- Reload editor and confirm rule persists.
- Try invalid rule with missing dependent field or obvious cycle and confirm inline validation.
- Delete/disable rule and confirm shared confirmation dialog is used.

## Manual ChatWebApp Streaming Checks

- Create/reuse an active public link for the template.
- Open the public `ChatWebApp` URL.
- Send a client message.
- Confirm AI response starts rendering before full response is complete.
- Confirm stream finalizes and the assistant message remains after refresh.
- Trigger invalid email/US phone flow and confirm validation guidance.
- Trigger branch condition true path and confirm dependent question appears.
- Trigger branch condition false path and confirm dependent field does not block completion.
- Simulate provider/stream interruption where practical and confirm recoverable interrupted state.
- Check mobile viewport around 390x844: streamed text, composer and latest message do not overlap.

## Integration Smoke Against LiteLLM

Run only when local API key is available:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FullyQualifiedName~LiteLlmIntegration
```

Expected:

- Uses `LiteLlm__BaseUrl` from the local Portal env file.
- Uses `LiteLlm__Model` from the local Portal env file.
- Receives streamed tokens/chunks.
- Emits final completion event.
- Does not log or persist API key.

If network/provider is unavailable, record the integration result and continue to run fake-provider backend tests.

## Playwright UI Tests

Before running `Portal.UiTests`, verify Portal is reachable:

```powershell
Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats -TimeoutSec 10
```

If Portal is not running and local startup is possible, use compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait for `/Chats`, then run relevant diagnostics:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_008_ai_dialog_engine
```

If compose was started only for tests:

```powershell
docker compose -f Util/docker-compose.yml down
```

Planned UI coverage:

- Portal branch-rule empty state.
- Add/save/reload valid branch rule.
- Validation error for invalid branch rule.
- Confirmation dialog for delete/disable.
- ChatWebApp pending state.
- Streaming AI reply appears before full completion.
- Finalized AI reply remains after refresh.
- Provider/stream recoverable error.
- Completion message and disabled composer.
- Mobile no-overlap/scroll behavior.

## Backend Tests

Planned `Portal.Tests` coverage:

- Portal-hosted orchestration endpoint refuses invalid session token.
- `ChatWebApp` client boundary cannot specify provider/model/key.
- Fake LiteLLM streaming client produces token events before final completion.
- Stream interruption does not finalize assistant message.
- Provider failure returns recoverable state and logs safe event.
- Field extraction and validators for email, US phone, date, number, integer, boolean, custom regex.
- `retry_on_invalid` and criticality attempts for Mandatory/High/Medium/Low.
- Branch rule CRUD and ownership validation.
- Branch activation true/false paths.
- Completion detection idempotency.
- Prompt guardrails exclude secrets/password metadata/provider key.

## Database Checks

Before schema sync:

- Verify SQL files for session field values, AI runs, conditional branch rules and dependent fields.
- Verify foreign keys to `ChatSessions`, `ChatMessages`, `ChatTemplates` and `ChatTemplateRequiredFields`.
- Verify unique `(ChatSessionId, RequiredFieldId)`.
- Verify branch rule constraints for same-template references through service/schema where enforceable.
- Verify indexes for session field lookup and AI run diagnostics.
- Verify provider/runtime settings rows for LiteLLM base URL/model/streaming flag if stored as seed/default settings.
- Verify no API key is present in SQL files or seed data.

If schema compare/sync is run against the agreed remote target DB:

- Confirm sync does not drop or unexpectedly alter FB-001..FB-007 objects.
- Insert/update/select smoke check for `ChatSessionFieldValues`.
- Insert/update/select smoke check for `ChatSessionAiRuns`.
- Insert/update/select smoke check for branch rules and dependent fields.
- Smoke transition: session active -> streaming AI run -> completed AI run -> field state update -> session completed.

## No EF Migrations Check

```powershell
Get-ChildItem -Recurse -Directory -Filter Migrations
```

Expected: no EF migrations directories introduced by FB-008.
