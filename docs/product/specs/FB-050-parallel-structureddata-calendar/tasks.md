# Tasks: FB-050 Parallel StructuredData collection in calendar chats

**Input data**: Design documents from `specs/FB-050-parallel-structureddata-calendar/`
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/orchestration-sequence.md`, `quickstart.md`
**Tests**: Backend orchestration tests are mandatory; the UI test is only required for existing realtime `Collected fields` behavior. There are no new Portal UI/layout/navigation changes.

## Phase 1: Setup (General Training)

**Appointment**: Capture the context of the feature and existing points of change without changing runtime behavior.

- [X] T001 Check that the active branch `FB-050-parallel-structureddata-calendar`, `.specify/feature.json` indicates `specs/FB-050-parallel-structureddata-calendar`, and `docs/Feature-Backlog.md` contains open item `FB-050` without changing files
- [X] T002 Verify that `specs/FB-050-parallel-structureddata-calendar/spec.md` and `specs/FB-050-parallel-structureddata-calendar/plan.md` clearly record the absence of new UI/navigation/UILib solutions without changing files
- [X] T003 [P] View the current order of `TryUpdateAppointmentDraftAsync`, `_structuredDataCollectionService.UpdateAsync`, paused branch and `TryCreateCalendarServerAuthoredEventsAsync` in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T004 [P] View the existing orchestration test helpers `CreateService`, `CreateStructuredDataCollectionService`, `CollectAsync` in `Portal.Tests/ChatAi/ChatOrchestrationStreamingTests.cs`
- [X] T005 [P] View calendar-oriented UI test patterns and seeding cleanup in `Portal.UiTests/FB-047-calendar-chat-booking.cs`, `Portal.UiTests/FIX-039-calendar-llm-extraction-booking.cs` and `Portal.UiTests/FIX-042-calendar-template-booking-rules.cs`

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: Prepare the test surface and shared helpers that all user stories need.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T006 Create feature test file `Portal.Tests/ChatAi/FB050_ParallelStructuredDataCalendarTests.cs` with namespace `Portal.Tests.ChatAi`, `[Trait("Feature", "FB050")]` on tests and reusable local fakes for draft/structured/coordinator/realtime
- [X] T007 Expand `Portal.Tests/ChatAi/ChatOrchestrationStreamingTests.cs` so that `CreateService` can take optional `IStructuredDataCollectionService structuredDataCollectionService` and use it instead of `CreateStructuredDataCollectionService(...)`
- [X] T008 In `Portal.Tests/ChatAi/FB050_ParallelStructuredDataCalendarTests.cs` add reusable `RecordingStructuredDataCollectionService`, `RecordingDraftService`, `RecordingCoordinator` and `RecordingRealtimeNotifier`, which write a call order and do not require a real LLM provider.
- [X] T009 In `Portal.Tests/ChatAi/FB050_ParallelStructuredDataCalendarTests.cs` add helper for active-calendar assignment seed or reuse `FB047_CalendarTestData` so that tests clearly distinguish between active-calendar and no-calendar sessions.
- [X] T010 Verify that `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs` and `Portal/Services/Calendars/AppointmentDraftService.cs` do not require contractual changes for FB-050, without changing files
- [X] T011 Verify that FB-050 does not require `Database/`, `Portal/Data/ApplicationDbContext.cs`, EF migrations or `.env.example` changes, without changing files

**Checkpoint: Helpers are ready, user stories can be implemented and verified independently.

---

## Phase 3: User History 1 - Update both projections to booking validation (Priority: P1)

**Purpose**: For active calendar chat turn after accepted client message perform `AppointmentDraft` update, then `StructuredData`update, and only after that calendar coordinator validation; paused bot saves only client message.

**Independent verification**: Backend tests prove order `draft -> structured -> coordinator`, no-calendar skip draft, and paused skip both extraction flows plus coordinator.

### Tests / Verification for User History 1

- [X] T012 [US1] Add failing backend test `StreamReplyAsync_ActiveCalendarRunsDraftStructuredThenCoordinator` to `Portal.Tests/ChatAi/FB050_ParallelStructuredDataCalendarTests.cs`
- [X] T013 [US1] Add failing backend test `StreamReplyAsync_NoCalendarSkipsDraftAndKeepsStructuredCollection` to `Portal.Tests/ChatAi/FB050_ParallelStructuredDataCalendarTests.cs`
- [X] T014 [US1] Add failing backend test `StreamReplyAsync_WhenBotPausedSkipsDraftStructuredAndCoordinator` in `Portal.Tests/ChatAi/FB050_ParallelStructuredDataCalendarTests.cs`, including assertions that existing best-effort message appended and operator attention notifications still run
- [X] T015 [ZUS1] Update or keep the `StreamReplyAsync_RunsDraftExtractionBeforeCoordinator` test compatible in `Portal.Tests/ChatAi/FB048_AppointmentDraftExtractionTests.cs` so that it does not conflict with the new expected order `draft -> structured -> coordinator`

### Implementation of user history 1

- [X] T016 [US1] In `Portal/Services/ChatAi/ChatOrchestrationService.cs` move paused-bot exit immediately after persisted client message/debug append to `TryUpdateAppointmentDraftAsync`, `_structuredDataCollectionService.UpdateAsync` and `TryCreateCalendarServerAuthoredEventsAsync`
- [X] T017 [US1] In `Portal/Services/ChatAi/ChatOrchestrationService.cs` delete pre-structured call to `TryCreateCalendarServerAuthoredEventsAsync` and leave single coordinator attempt after structured collection
- [X] T018 [ZUS1] In `Portal/Services/ChatAi/ChatOrchestrationService.cs`, select small helper/result for structured collection, returning `FieldStates` and `collectedFieldsChanged`, with safe warning log on non-cancellation exception
- [X] T019 [ZUS1] In `Portal/Services/ChatAi/ChatOrchestrationService.cs`, maintain no-calendar behavior: do not cause `TryUpdateAppointmentDraftAsync`, but continue with the usual `_structuredDataCollectionService.UpdateAsync`.
- [X] T020 [US1] Run 'dotnet test Portal.Tests/Portal.Tests.csproj --filter' FB050|FB048|ChatOrchestrationOperatorPauseTests" and record the result in "Zspecs/ZZXPH0ZZ/quickstart.md" at completion of the implementation

**Checkpoint: US1 is functional and independently verifiable by backend tests.

---

## Phase 4: User History 2 - Keep Booking and Business Data Independent (Priority: P1)

**Purpose**: deterministic booking continues to use only `AppointmentDraft` and calendar rules; `StructuredDataState.BusinessDataJson` and `IsComplete` remain owner-visible business projection.

**Independent verification**: Backend tests prove that the structured failure/divergence/ZZXPH0ZZ does not change the coordinator outcome or block usable draft booking.

### Tests / Verification for User History 2

- [X] T021 [US2] Add backend test `StreamReplyAsync_StructuredFailureDoesNotBlockDraftBasedCoordinatorBypass` to `Portal.Tests/ChatAi/FB050_ParallelStructuredDataCalendarTests.cs`
- [X] T022 [ZUS2] Add backend test `CalendarCoordinator_IgnoresStructuredDataStateForBookingDecision` to `Portal.Tests/ChatAi/FB050_ParallelStructuredDataCalendarTests.cs` or, if you need a real coordinator path, to `Portal.Tests/ChatAi/FB048_AppointmentDraftCoordinatorTests.cs`
- [X] T023 [ZUS2] Add backend test `CalendarCoordinator_IgnoresStructuredDataIsCompleteForBookingDecision` to `Portal.Tests/ChatAi/FB050_ParallelStructuredDataCalendarTests.cs` or `Portal.Tests/ChatAi/FB048_AppointmentDraftCoordinatorTests.cs`
- [X] T024 [ZUS2] Check existing clean business JSON coverage `StructuredCollector_WithOwnerRulesKeepsBusinessJsonClean` in `Portal.Tests/ChatAi/FB048_AppointmentDraftExtractionTests.cs` and add `[Trait("Feature", "FB050")]` or separate assertion if needed

### Implementation of user history 2

- [X] T025 [US2] `Portal/Services/ChatAi/ChatOrchestrationService.cs` does not transmit `ChatSessionStructuredDataState`, `BusinessDataJson` or `IsComplete` to `ICalendarAppointmentCoordinator.TryHandleAsync`
- [X] T026 [US2] `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs` confirm that booking readiness, availability, confirmation, duplicate handling and eventcreation read ZZXPH1ZZ/calendar rules only, without changing files if the code already complies with the contract
- [X] T027 [US2] Run 'dotnet test Portal.Tests/Portal.Tests.csproj --filter' FB050|FB048|AppointmentDraft|CalendarAppointment" and record the result in "specs/ZZXPH0ZZ/quickstart.md" at completion of the implementation

**Checkpoint: US2 is functional and does not return booking dependency to structured business JSON.

---

## Phase 5: User History 3 - Update Portal Collected fields with server-authored responses (Priority: P2)

**Purpose**: The owner sees the updated existing `Collected fields` block through `collectedFieldsChanged` even when the coordinator returns the server-authored reply and the normal provider response bypassed.

**Independent verification**: backend notification test and feature-specific Playwright test cover existing realtime update path without adding new UI controls/layout.

### Tests / Verification for User History 3

- [X] T028 [US3] Add backend test `StreamReplyAsync_ServerAuthoredBypassPublishesCollectedFieldsChangedWhenStructuredDataChanged` to `Portal.Tests/ChatAi/FB050_ParallelStructuredDataCalendarTests.cs`
- [X] T029 [ZUS3] Create Playwright test file `Portal.UiTests/FB-050-parallel-structureddata-calendar.cs` with `[Trait("Feature", "FB050")]` and browser launch via `Portal.UiTests/UiBrowserLauncher.cs`
- [X] T030 [ZUS3] `Portal.UiTests/FB-050-parallel-structureddata-calendar.cs` add seed/cleanup for owner, template with `### Extraction rules ###`, active calendar session, initial `ChatSessionStructuredDataState`and a full server-authored calendar coordinator bypass trigger that updates structured data before assistant reply, nota direct/manual SignalR publisher
- [X] T031 [US3] `Portal.UiTests/FB-050-parallel-structureddata-calendar.cs` asserts that server-authored calendar reply is visible and existing Portal session details viewupdates business JSON after `collectedFieldsChanged` without page reload and does not show appointment draft values unless extractionrules requested

### Implementation of user history 3

- [X] T032 [US3] In `Portal/Services/ChatAi/ChatOrchestrationService.cs` transfer `acceptedFieldStates` and `collectedFieldsChanged` from structured helper to post-collection `TryCreateCalendarServerAuthoredEventsAsync`
- [X] T033 [US3] Best-effort `NotifyCollectedFieldsChangedBestEffortAsync` call in server-authored bypass and normal provider paths, without changing SignalR event name
- [X] T034 [ZUS3] Start `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB050` after readiness `http://localhost:64921/Chats` and fix the result in `specs/FB-050-parallel-structureddata-calendar/quickstart.md` at completion of the implementation

**Checkpoint: US3 is functional and confirms owner-visible realtime behavior.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, no unnecessary changes and closeout backlog features.

- [X] T035 Update `specs/FB-050-parallel-structureddata-calendar/quickstart.md` with actual verification commands, results, and any documented blockers
- [X] T036 Check `git diff -- Database Portal/Data` and confirm no schema/EF changes for FB-050 without changing files
- [X] T037 [P] Verify that `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example` and `Util/.env.portal.example` are not modified for FB-050 without changing files
- [X] T038 [P] Check no new direct browser launches with the `rg -n "Chromium\\.LaunchAsync" Portal.UiTests` command and leave only shared `Portal.UiTests/UiBrowserLauncher.cs` without changing files.
- [X] T039 observability/security: logs/debug traces in `Portal/Services/ChatAi/ChatOrchestrationService.cs`, `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs` and `Portal/Services/Calendars/AppointmentDraftService.cs` do not log raw phone/email/name/transcript payloads beyond existing owner-scoped debug behavior
- [X] T040 [P] Check observability coverage: structured collection requested/completed/failed, appointment draft requested/completed/failed, calendar coordinatorserver-authored bypass and realtime collected-field notification failure are logged or diagnosable with safe IDs/reasoncodes in `Portal/Services/ChatAi/ChatOrchestrationService.cs`, `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`, `Portal/Services/Calendars/AppointmentDraftService.cs` and `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`
- [X] T041 Minimum build of `dotnet build Portal.sln --no-restore` without changing files
- [X] T042 Perform backend regression `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB050"|FB048|StructuredData|AppointmentDraft|CalendarAppointment without changing files
- [X] T043 Check availability `http://localhost:64921/Chats`; if the Portal is not running, pick up `docker compose -f Util/docker-compose.yml up --build -d`, wait for `/Chats`, then perform UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB050` without changing files
- [X] T044 If the compose stack was raised only for T043, stop it by `docker compose -f Util/docker-compose.yml down` command without changing the files.
- [X] T045 After successful checks, update exactly item `FB-050` with `[ ]` on `[x]` in `docs/Feature-Backlog.md`

---

## Dependencies and implementation

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundational; MVP scope and highest sequencing risk.
- **US2 (Phase 4)**: Depends on Foundational; can go after US1 or in parallel with US1 tests if helpers ready, but finally checked after US1 orchestration refactor.
- **US3 (Phase 5)**: depends on US1 notification flags and server-authored bypass path.
- **Final phase.**: User stories; backlog closeout only after successful checks.

## Parallel opportunities

- After T002, T003, T004 and T005 can be executed in parallel.
- After T006, T007 and ZZXPH3ZZ/ZZXPH4ZZ can be tested in parallel, but edits in `FB050_ParallelStructuredDataCalendarTests.cs` must be serialized.
- US1 tests T012-T014 can be drafted together conceptually, but because they share `Portal.Tests/ChatAi/FB050_ParallelStructuredDataCalendarTests.cs`, apply edits sequentially.
- US2 coordinator tests T022-T023 may be parallelized with US1 production refactor if they target `Portal.Tests/ChatAi/FB048_AppointmentDraftCoordinatorTests.cs`.
- US3 UI tasks T029-T031 can proceed in parallel with backend notification test T028 after the seed contract is clear.
- Final checks T036-T040 are independent read-only verifications and can run in parallel.

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Implement Phase 3 / US1 and run `FB050|FB048|ChatOrchestrationOperatorPauseTests`.
4. Stop and verify independent US1 behavior before adding ZZXPH1ZZ/ZZXPH2ZZ scope.

### Incremental delivery

1. Foundation helpers ready.
2. Add US1 order/paused/no-calendar behavior and verify.
3. Add US2 booking-source invariants and verify.
4. Add US3 realtime UI regression and verify.
5. Run final build/backend/UI checks and close `FB-050` in `docs/Feature-Backlog.md`.

## Notes

- Do not add EF migrations, Database project objects, new env vars, feature toggles, queues, workers, microservices, UI controls/pages, icon packs or frontend pipelines.
- `AppointmentDraft` remains the sole deterministic booking source; `StructuredDataState.BusinessDataJson` remains owner-visible business data only.
- Paused bot turns persist client message only and must not run `StructuredData`, `AppointmentDraft` or coordinator.
- UI work is limited to feature-specific Playwright regression for existing `Collected fields` realtime behavior; no UILib visual adaptation is required because no layout/navigation changes are introduced.
