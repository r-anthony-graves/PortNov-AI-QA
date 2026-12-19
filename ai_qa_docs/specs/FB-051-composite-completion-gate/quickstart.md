# Quickstart: FB-051 Composite completion gate

## Preconditions

- Branch: `FB-051-composite-completion-gate`.
- Spec/plan: `specs/FB-051-composite-completion-gate/spec.md`, `specs/FB-051-composite-completion-gate/plan.md`.
- There are no new `.env.example` variables.
- There is no new Database schema diff.

## Implementation Outline

1. Refactor `Portal/Services/ChatAi/CompletionDetectionService.cs` into a composite gate:
   - detect explicit non-empty `### Extraction rules ###`;
   - detect active owner/template calendar assignment;
   - evaluate structured and appointment success independently;
   - return a rich decision with completion reason and flags.
2. Keep backward compatibility for structured-only completion reason if existing analytics/tests depend on `SimpleStructuredDataComplete`.
3. Refactor `Portal/Services/ChatAi/ChatOrchestrationService.cs` completion side effects:
   - normal provider branch uses composite gate after assistant persistence;
   - server-authored calendar branch uses the same gate after server-authored reply persistence;
   - completion message, summary generation and `ChatCompleted` dispatch are shared/idempotent.
4. Ensure calendar server-authored branch no longer returns hardcoded `IsSessionCompleted = false` after `Booked`/valid duplicate booking.
5. Ensure paused bot turns keep existing early exit and do not evaluate the composite gate.
6. Ensure server-authored non-success coordinator replies (`NeedsMoreInformation`, `NeedsConfirmation`, `Unavailable`, `OutsideBookingHorizon`, `InvalidCalendar`, `NoAction`) keep the session open.
7. Do not change `CalendarAppointmentCoordinator` booking validation except for small test-required refresh/consistency fixes.
8. Do not modify `Database`, EF migrations, `.env.example`, Portal layout/navigation or new UI components.

## Backend Checks

```powershell
dotnet build Portal.sln --no-restore
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB051|CompletionDetection|CalendarAppointment|ChatOrchestration"
```

Expected:

- structured-only completion remains compatible;
- appointment-only booked sessions complete;
- no-flow sessions do not auto-complete;
- mixed sessions complete only after both flow success signals;
- `NeedsConfirmation`, `AwaitingConfirmation`, unavailable/horizon/invalid calendar and blocked/failed draft states do not complete;
- paused bot turns do not run extraction/coordinator/completion gate and do not complete;
- server-authored non-success coordinator replies keep `IsSessionCompleted = false`;
- server-authored booking branch triggers completion message, summary and `ChatCompleted` when composite success is true;
- completion side effects are idempotent.

## UI Checks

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
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB051
```

If compose was started only for this test:

```powershell
docker compose -f Util/docker-compose.yml down
```

Expected:

- feature-specific UI test uses `UiBrowserLauncher`;
- ChatWebApp does not show `This chat is complete` while only one mixed flow is complete;
- ChatWebApp does not show `This chat is complete` after `NeedsConfirmation`, unavailable or blocked calendar responses;
- ChatWebApp shows completed state only after composite success;
- no new visual layout, navigation or Portal UI component is introduced.

## Database/schema Checks

- Verify no EF migrations are added.
- Verify no `Database/Database.sqlproj` or `Database/dbo/Tables/*` changes are required.
- Schema compare/sync for FB-051 should have no expected diff.

## Security/config Checks

- Verify `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example` and `Util/.env.portal.example` are unchanged unless another feature changed them.
- Verify logs/debug traces do not add raw phone/email/name/transcript/business JSON payloads beyond existing owner-scoped debug behavior.

## Backlog Closeout

After implementation and successful checks, update only `docs/Feature-Backlog.md` item `FB-051`:

```text
- [x] **FB-051: Change request - composite completion gate for structured data and appointments**
```

If implementation is blocked, leave `[ ]` and document blocker in final report.

## Verification Results

- 2026-06-20: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB051|CompletionDetection|CalendarAppointment|ChatOrchestration"` - PASS, 50 tests.
- 2026-06-20: `Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing` - PASS, HTTP 200; Portal was already running, compose was not started.
- 2026-06-20: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FB051` - PASS, 1 Playwright test. The same command without `--no-restore` was blocked by sandbox access to the user-level NuGet.Config; the no-restore run was used after the project had already compiled.
- 2026-06-20: `dotnet build Portal.sln --no-restore` - BLOCKED by `Database/Database.sqlproj` requiring the Visual Studio SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets` in the dotnet CLI environment. Fallback builds passed for `Portal/Portal.csproj`, `ChatWebApp/ChatWebApp.csproj`, `Portal.Tests/Portal.Tests.csproj`, and `Portal.UiTests/Portal.UiTests.csproj`.
- 2026-06-20: `rg -n "Chromium\\.LaunchAsync" Portal.UiTests -g "!UiBrowserLauncher.cs" -g "!README.md"` - PASS, no direct Playwright browser launch outside the shared helper.
- 2026-06-20: `git diff -- Database Portal/Data` - PASS, no Database or EF data-model diff.
- 2026-06-20: `git diff -- .env.example Portal/.env.example ChatWebApp/.env.example Util/.env.portal.example` - PASS, no env/example config diff.
