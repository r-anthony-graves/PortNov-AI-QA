# Quickstart: FB-024 Simplified setup of AI chat and advanced mode

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Preconditions

- Current branch: `FB-024-simple-ai-advanced`.
- Active feature directory: `specs/FB-024-simple-ai-advanced`.
- FB-005..FB-008 baseline is present: chat templates, links, sessions/transcript, AI orchestration, required fields and branch rules.
- New secrets or external connections are not expected. `.env.example` changes are not required unless implementation introduces new bootstrap variables.

## Build

```powershell
dotnet build Portal.sln
```

Implementation note: in the current Codex/dotnet CLI environment, `Portal.sln` restore/build reaches the app projects but fails on `Database.sqlproj` because SSDT targets are not installed for dotnet CLI (`Microsoft.Data.Tools.Schema.SqlTasks.targets`). Use Visual Studio/MSBuild with SSDT for the database project, or run the applicable app/test project builds:

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet build ChatWebApp/ChatWebApp.csproj --no-restore
dotnet build Portal.Tests/Portal.Tests.csproj --no-restore
dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore
```

Verified during implementation:

- `dotnet build Portal/Portal.csproj`: passed.
- `dotnet build Portal.Tests/Portal.Tests.csproj`: passed.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj`: passed.
- `dotnet build Portal.sln`: app projects passed, `Database.sqlproj` blocked by missing SSDT targets in dotnet CLI.

## Backend Tests

Recommended focused filters:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatTemplate"
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatAi"
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatSession"
```

Expected coverage:

- prompt section parsing and fallback;
- default prompt template;
- simple vs advanced runtime mode selection;
- no strict `ChatSessionFieldValues` in simple mode;
- branch rules ignored when advanced off;
- strict collection priority when advanced on;
- `ChatSessionSummary` persistence and failed state;
- missing old runtime/intake data handling;
- logging redaction checks where feasible;
- Database schema text tests for `AdvancedFeaturesEnabled` and `ChatSessionSummaries`.

Verified during implementation:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatTemplate|FullyQualifiedName~ChatAi|FullyQualifiedName~ChatSession"
```

Result: passed, 95/95 focused backend tests.

## Database Checks

Verify Database project changes:

- `Database/dbo/Tables/ChatTemplates.sql` includes `[AdvancedFeaturesEnabled] BIT NOT NULL DEFAULT (0)` or equivalent default constraint.
- `Database/dbo/Tables/ChatSessionSummaries.sql` exists and is included in `Database.sqlproj`.
- `ChatSessionSummaries` has FK to `ChatSessions`, one-summary-per-session uniqueness and status constraints.
- EF Core models and `ApplicationDbContext` match SQL schema.
- No EF migrations are introduced.

Schema compare/sync:

1. Review schema diff against the agreed remote target database.
2. Confirm schema changes are additive.
3. Confirm optional cleanup is not hidden inside schema diff.
4. Apply sync only after owner/database target confirmation.
5. Run post-sync SELECT checks for new columns/tables and default/off behavior.

## Optional Local Cleanup Smoke

If owner confirms cleanup during implementation, run cleanup only against local/test DB, not as automatic app startup behavior.

Cleanup script:

```powershell
specs/FB-024-simple-ai-advanced/cleanup-local-runtime-data.sql
```

Verify after cleanup:

- `/Chats` opens for authenticated owner.
- Existing templates/links that remain do not crash editor.
- Advanced tab shows empty/read-only states where related records are missing.
- New simple chat session starts without old field/session records.
- Logs contain cleanup/missing-data diagnostics without PII.

## UI Tests

Readiness:

```powershell
Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running, start the stack:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait for `/Chats`, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_024"
```

If compose was started only for tests:

```powershell
docker compose -f Util/docker-compose.yml down
```

Expected Playwright coverage in `Portal.UiTests/FB-024-simple-ai-advanced.cs`:

- Create template default English prompt sections.
- Advanced tab label and stable tab behavior.
- `Enable advanced features` default off.
- Required fields and branch rules visible but disabled/read-only when off.
- Controls become editable when on.
- Save notifications use Portal notification stack.
- Confirmation dialog remains used for destructive advanced actions.
- Desktop/mobile layout has no text/control overlap.
- Missing old data/empty states do not crash the editor.

Verified during implementation:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_024"
```

Result: passed, 3/3 UI tests after applying the additive FB-024 schema update to the local dev database and running Portal on `http://localhost:64921`.

## Manual Runtime Smoke

1. Create a new simple template with default prompt sections.
2. Create an active link.
3. Open link in `ChatWebApp`.
4. Complete a short intake conversation.
5. Confirm transcript is saved.
6. Confirm no strict field values were created for simple mode.
7. Confirm summary reaches completed or failed state.
8. Enable advanced mode on the template.
9. Add required fields/branch rule.
10. Open a new session and confirm strict collection/branching applies.
