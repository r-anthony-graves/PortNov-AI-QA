# Quickstart: FB-050 Parallel StructuredData collection

## Preconditions

- Branch: `FB-050-parallel-structureddata-calendar`.
- Spec/plan: `specs/FB-050-parallel-structureddata-calendar/spec.md`, `specs/FB-050-parallel-structureddata-calendar/plan.md`.
- There are no new `.env.example` variables.
- There is no new Database schema diff.

## Implementation

1. Refactor `Portal/Services/ChatAi/ChatOrchestrationService.cs`:
   - after client message persistence, if bot is paused, exit paused flow before `StructuredData`, `AppointmentDraft` or coordinator calls;
   - for active bot, run appointment draft update first when active calendar assignment exists;
   - run structured data collection before the first calendar coordinator attempt;
   - remove the pre-structured coordinator attempt;
   - preserve `acceptedFieldStates` and `collectedFieldsChanged` for server-authored and normal provider paths.
2. Keep `AppointmentDraftService`, `SimplePromptStructuredDataCollector` and `CalendarAppointmentCoordinator` as domain owners for extraction/merge/validation behavior unless tests reveal a small contract adjustment is required.
3. Add/update backend tests:
   - order `draft -> structured -> coordinator`;
   - no-calendar skips draft;
   - paused bot skips both extraction flows and coordinator;
   - structured failure does not block draft-based server-authored booking;
   - divergent structured/draft data and `StructuredDataState.IsComplete` do not influence booking;
   - server-authored bypass triggers collected-fields notification when structured data changed.
4. Add/update UI test `Portal.UiTests/FB-050-parallel-structureddata-calendar.cs` for existing collected-fields realtime update after server-authored calendar response.
5. Do not modify `Database`, EF migrations, `.env.example`, Portal layout/navigation or new UI components.

## Backend checks

```powershell
dotnet build Portal.sln --no-restore
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB050|FB048|StructuredData|AppointmentDraft|CalendarAppointment"
```

Expected:

- active calendar turns call draft, structured collection and coordinator in that order;
- paused turns persist only client message and do not perform extraction/coordinator work;
- no-calendar turns preserve existing structured collection path;
- booking decisions remain draft/calendar-rule based;
- structured extraction failure is non-blocking for usable draft booking.

## UI checks

Readiness:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running and Docker/compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB050
```

If compose was started only for this test:

```powershell
docker compose -f Util/docker-compose.yml down
```

Expected:

- feature-specific UI test uses `UiBrowserLauncher`;
- existing `Collected fields` block updates after `collectedFieldsChanged`;
- server-authored calendar reply remains visible;
- no appointment draft/internal fields appear in collected fields unless explicitly requested by extraction rules.

## Database/schema checks

- Verify no EF migrations are added.
- Verify no `Database/Database.sqlproj` or `Database/dbo/Tables/*` changes are required.
- Schema compare/sync for FB-050 should have no expected diff.

## Security/config checks

- Verify `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example` and `Util/.env.portal.example` are unchanged unless another feature changed them.
- Verify logs/debug traces do not add raw phone/email/name/transcript payloads beyond existing owner-scoped FB-049 debug behavior.

## Backlog closeout

After implementation and successful checks, update only `docs/Feature-Backlog.md` item `FB-050`:

```text
- [x] **FB-050: Change request - parallel StructuredData collection in calendar chats**
```

If implementation is blocked, leave `[ ]` and document blocker in final report.

## Verification results

Run date: 2026-06-20.

- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB050|FB048|ChatOrchestrationOperatorPauseTests"`: Passed, 38/38.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB050|FB048|StructuredData|AppointmentDraft|CalendarAppointment"`: Passed, 56/56.
- `Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing`: HTTP 200.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB050`: Passed, 1/1.
- `git diff -- Database Portal/Data`: no diff.
- `git diff -- .env.example Portal/.env.example ChatWebApp/.env.example Util/.env.portal.example`: no diff.
- `rg -n "Chromium\\.LaunchAsync" Portal.UiTests -g "!UiBrowserLauncher.cs" -g "!README.md"`: no matches.
- `dotnet build Portal.sln --no-restore`: attempted, blocked by missing local SSDT targets for `Database/Database.sqlproj` (`Microsoft.Data.Tools.Schema.SqlTasks.targets`). `MSBuild.exe` was not available in `PATH` or common Visual Studio 2022 install paths. C# projects built successfully as part of the backend and UI test runs.
- Compose stack was already running for verification and was not stopped by FB-050 closeout.
