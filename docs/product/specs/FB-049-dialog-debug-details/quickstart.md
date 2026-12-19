# Quickstart: FB-049 Detailed dialog

## Preconditions

- Branch: `FB-049-dialog-debug-details`.
- Spec/plan: `specs/FB-049-dialog-debug-details/spec.md`, `specs/FB-049-dialog-debug-details/plan.md`.
- There are no new `.env.example` variables. The existing `ServiceDebugPanel__LoginPattern` is used for local verification.

## Implementation

1. Add SQL table `ChatSessionDebugLogEntries` to `Database/dbo/Tables` and include in `Database.sqlproj`.
2. Add EF model, `DbSet` and mapping to `ApplicationDbContext`.
3. Implement `IChatSessionDebugLogService` with owner/pattern capture gate, sequence allocation, redaction and best-effort append.
4. Integrate the debug entries record into:
   - `ChatOrchestrationService`;
   - `ChatPromptBuilder` or the place where the generated request is available before the LLM call;
   - `SimplePromptStructuredDataCollector`;
   - `AppointmentDraftService`;
   - `CalendarAppointmentCoordinator`.
5. Expand `ChatSessionDashboardQueryService` and view models for the read-only Debug Panel.
6. Update `Views/ChatSessions/Details.cshtml` and minimal styles in the existing visual style.
7. Add tests to `Portal.Tests` and `Portal.UiTests/FB-049-dialog-debug-details.cs`.

## Backend verification

```powershell
dotnet build Portal.sln --no-restore
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB049|StructuredData|AppointmentDraft|CalendarAppointment"
```

Expected inspections:

- debug entries are not written for owner login/email, not matching `ServiceDebugPanel__LoginPattern`;
- debug entries are written for matching owner.
- The raw provider output is retained completely after redaction.
- deterministic components write parse/merge/validation details.
- Dashboard query does not return debug payload non-owner or user without matching pattern.
- Debug logging failure does not break the main chat flow.

## Verification of UI

Check the availability of Portal first:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running and Docker/compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait for an HTTP response from `/Chats`, then:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB049
```

If the compose stack was raised for tests only:

```powershell
docker compose -f Util/docker-compose.yml down
```

UI test expectations:

- feature-specific tests use `Portal.UiTests/UiBrowserLauncher.cs`
- Owner + pattern sees Debug Panel and entries
- non-matching user does not see the payload;
- Long prompt/raw output blocks do not break layout.
- No browser console/network errors associated with the panel.

## Testing Database/schema

- Run schema compare/sync review for target DB.
- Make sure that diff adds only:
  - `dbo.ChatSessionDebugLogEntries`;
  - FK constraints;
  - indexes;
  - optional check constraints.
- Verify that existing `ChatSessions`, `ChatMessages`, `ChatSessionAiRuns` are not recreated and data is not deleted.
- After sync, check insert/read/delete cascade in the test session.

## Security checks

- Verify that provider auth headers/API keys/tokens does not fall into `RawProviderOutput`, `ContentText`, `DetailsJson`.
- Check that `.env.example` does not require an update because there are no new environment variables.
- Check that view eligibility requires owner + `ServiceDebugPanel__LoginPattern`.

## Actual verification of implementation (2026-06-19)

- `dotnet build Portal/Portal.csproj --no-restore` - PASS.
- `dotnet build Portal.sln --no-restore -p:Platform=x64` - PASS. Default `Any CPU` solution build in current Codex environment requires missing Visual Studio SSDTtargets for `Database.sqlproj`; schema shape tested by SQL/schema tests and local UI test DB sync.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FB049` - PASS, 22 tests.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB049|StructuredData|AppointmentDraft|CalendarAppointment"` - PASS, 69 tests.
- `docker compose -f Util/docker-compose.yml up --build -d` - PASS for UI verification; `GET http://localhost:64921/Chats` returned 200.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FB049` - PASS, 3 tests.
- `docker compose -f Util/docker-compose.yml down` - PASS.
- No EF migrations; `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example`, `Util/.env.portal.example` were unchanged.
- The secret scan of new debug-log files gave only sanitizer patterns and intentional fake secrets in redaction tests.
- `Portal.UiTests/FB-049-dialog-debug-details.cs` uses `UiBrowserLauncher`; there are no direct `playwright.Chromium.LaunchAsync(...)`s in the feature-specific test.

## Backlog closeout

After successful implementation, schema validation and tests update `docs/Feature-Backlog.md` only for FB-049:

```text
- [x] **FB-049: Detailed log of the dialogue in the Chat Session Debug Panel**
```

If the implementation is blocked, leave `[ ]` and specify the blocker in the final report.
