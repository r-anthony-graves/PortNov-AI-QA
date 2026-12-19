# Quickstart: FB-028 Delete advanced scripts

## Context

- Branch: `FB-028-remove-advanced-scenarios`
- Spec: `specs/FB-028-remove-advanced-scenarios/spec.md`
- Plan: `specs/FB-028-remove-advanced-scenarios/plan.md`
- Pre-change baseline: `Portal.UiTests/FB-028-remove-advanced-scenarios.cs`, filter `FullyQualifiedName~FB028_RemoveAdvancedScenarios`, result before production changes: 7/7 passed.

## Implementation Checks

### Actual FB-028 Verification

Completed 2026-05-13 after deleting advanced code/schema objects:

- `dotnet build Portal/Portal.csproj --no-restore` -> Passed, 0 warnings.
- `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore` -> Passed, 0 warnings.
- `dotnet build Portal.Tests/Portal.Tests.csproj --no-restore` -> Passed, 2 pre-existing nullable warnings.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` -> Passed, 0 warnings.
- `dotnet build Portal.sln --no-restore` -> blocked by local dotnet CLI SSDT target resolution for `Database/Database.sqlproj`: missing `Microsoft.Data.Tools.Schema.SqlTasks.targets`; .NET projects in the solution still built successfully.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter "FullyQualifiedName~ChatAi|FullyQualifiedName~Chats|FullyQualifiedName~ChatSessions|FullyQualifiedName~ChatLinks"` -> Passed: 158, Failed: 0, Skipped: 0.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter "FullyQualifiedName~Schema|FullyQualifiedName~NoEfMigrations"` -> Passed: 31, Failed: 0, Skipped: 0.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB028_RemoveAdvancedScenarios"` -> Passed: 8, Failed: 0, Skipped: 0, duration 1 m 23 s.

Post-change UI run required docker compose because `/Chats` was initially unavailable. Compose stack was started with `docker compose -f Util/docker-compose.yml up --build -d`, `/Chats` returned HTTP 200, and the stack was stopped with `docker compose -f Util/docker-compose.yml down`.

### Build

```powershell
dotnet build Portal.sln
```

If SSDT/Database tooling blocks full solution build, record the blocker and run relevant project builds:

```powershell
dotnet build Portal/Portal.csproj
dotnet build ChatWebApp/ChatWebApp.csproj
dotnet build Portal.Tests/Portal.Tests.csproj
dotnet build Portal.UiTests/Portal.UiTests.csproj
```

### Backend Tests

After implementation, run focused backend checks for simple-only behavior and schema consistency. Expected filters will be finalized in tasks, but likely groups are:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatAi|FullyQualifiedName~ChatSessions|FullyQualifiedName~Chats"
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Schema|FullyQualifiedName~NoEfMigrations"
```

Tests to remove or rewrite:

- advanced required-field validation/retry tests
- conditional branch runtime/service tests
- advanced-mode orchestration tests
- schema tests expecting advanced tables/column

Tests to preserve/update:

- simple prompt parser
- simple structured collection
- simple completion readiness
- session dashboard simple business JSON
- `Unknown` display when structured state unavailable
- link/password/opening/reload/attachments flows

## UI Tests

Standard readiness:

```powershell
try {
  Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing -TimeoutSec 5
} catch {
  docker compose -f Util/docker-compose.yml up --build -d
}
```

Wait until `/Chats` responds, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB028_RemoveAdvancedScenarios"
```

If compose was started only for tests:

```powershell
docker compose -f Util/docker-compose.yml down
```

Post-change FB-028 UI test expectations:

- Advanced tab/controls absent.
- Simple create/edit still saves.
- Client-initiated simple chat works and reloads.
- Bot opening message appears once.
- Simple LLM extraction renders business JSON in Portal.
- Pre-change legacy advanced seed remains covered by baseline; post-change checks verify advanced schema/model/runtime references are absent and no branch/strict-field path can execute.
- Password gate still opens simple chat, and open-count/one-time behavior remains stable where covered by existing link behavior.
- Attachments-safe transcript rendering remains stable where the existing attachment feature is enabled.
- Desktop/mobile no horizontal overflow.
- Simple sessions without current business JSON display `Unknown`.

## Database Checks

Review `Database` project diff before sync. Expected removals:

- `Database/dbo/Tables/ChatSessionFieldValues.sql`
- `Database/dbo/Tables/ChatTemplateConditionalBranchRuleFields.sql`
- `Database/dbo/Tables/ChatTemplateConditionalBranchRules.sql`
- `Database/dbo/Tables/ChatTemplateRequiredFields.sql`
- `AdvancedFeaturesEnabled` column in `Database/dbo/Tables/ChatTemplates.sql`
- matching `<Build Include=...>` entries in `Database/Database.sqlproj`

Must remain:

- `ChatSessionStructuredDataStates`
- `ChatSessionSummaries`
- `ChatTemplates` core fields
- `ChatSessions`, `ChatMessages`, `ChatLinks`, `ChatSessionAttachments`

Schema compare/sync checklist:

- Confirm destructive diff contains only approved advanced objects. Verified in source diff: deleted advanced table files/project includes and `ChatTemplates.AdvancedFeaturesEnabled` only.
- Confirm no EF migrations were added. Verified by schema/no-migrations tests.
- Confirm local/dev DB after sync can create templates, links and sessions. Verified by FB-028 UI create/edit/link/session scenarios against compose.
- Confirm sessions without structured state render `Unknown`. Verified by backend dashboard tests and FB-028 UI post-change suite.
- Confirm post-sync validation runs against the cleaned simple-only schema rather than seeding removed advanced EF entities/tables. Verified by updated UI/backend test fixtures and compile.

## Configuration

No new env variables or external integrations are planned. `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example` and `Util` env examples should remain unchanged unless implementation unexpectedly adds a bootstrap configuration key.

## Logging / Security

Verify logs do not include:

- raw transcript body
- full business JSON
- contact details
- provider secrets/API keys
- password values/hashes
- PII-heavy extracted data

Expected safe log categories:

- simple collection selected/completed/failed
- removed/stale advanced route blocked if any stale route handling remains
- schema cleanup documented in Database review notes
