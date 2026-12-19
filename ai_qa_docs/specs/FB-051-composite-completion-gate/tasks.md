# FB-051 Composite completion gate

**Input data**: Design documents from `specs/FB-051-composite-completion-gate/`  
**Preconditions**: plan.md, spec.md, research.md, data-model.md, contracts/composite-completion-gate.md, quickstart.md

**Tests**: Backend tests are mandatory because feature changes branching/session lifecycle/event side effects. Playwright UI testExisting ChatWebApp completed-state behavior. No new Portal UI/navigation patterns; ZZXPH0Z review markednot applicable in spec/plan.

**Organization**: The tasks are grouped by user story so that each story can be implemented and verified independently after the Foundational phase.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`,...)
- The description specifies the exact path to the file or explicitly states that the task does not change the files.

## Phase 1: Setup

**Appointment**: Prepare context and test points without changing runtime behavior.

- [X] T001 Check spec/plan/contract scope for no UI/schema/config changes in `specs/FB-051-composite-completion-gate/spec.md`, `specs/FB-051-composite-completion-gate/plan.md`, `specs/FB-051-composite-completion-gate/contracts/composite-completion-gate.md` (no file changes)
- [X] T002 [P] Create feature-specific backend test file skeleton for composite gate scenarios in `Portal.Tests/ChatAi/FB051_CompositeCompletionGateTests.cs`
- [X] T003 [P] Create feature-specific UI test file skeleton using `UiBrowserLauncher` in `Portal.UiTests/FB-051-composite-completion-gate.cs`
- [X] T004 Record current server-authored hardcoded completion gap as planned regression coverage by locating assertions/call sites in `Portal/Services/ChatAi/ChatOrchestrationService.cs` and `Portal.Tests/ChatAi/ChatOrchestrationSimpleModeTests.cs` (no file changes)

---

## Phase 2: Foundational

**Appointment**: A common completion-gate framework that blocks user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T005 Add ZZXPH0ZZ/flow flags and async evaluation API in `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T006 Add explicit non-empty extraction-rules detection helper using `ChatPromptSectionParser` semantics in `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T007 Add bounded active-calendar assignment check for owner/template completion evaluation in `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T008 Update DI/tests construction impact for `CompletionDetectionService` in `Portal/Program.cs` and `Portal.Tests/ChatAi/ChatOrchestrationStreamingTests.cs`
- [X] T009 Add safe Serilog/debug-oriented completion gate diagnostics without PII in `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T010 Add shared completion side-effect helper shape in `Portal/Services/ChatAi/ChatOrchestrationService.cs` for completion message, summary and `ChatCompleted`
- [X] T011 Add paused-bot regression proving extraction/coordinator/completion gate are skipped in `Portal.Tests/ChatAi/FB051_CompositeCompletionGateTests.cs`
- [X] T012 Ensure paused-bot branch exits before composite gate and completion side effects in `Portal/Services/ChatAi/ChatOrchestrationService.cs`

**Checkpoint**: composite gate can be evaluated independently, paused turns remain excluded, and orchestration has a shared place to apply completion side effects.

---

## Phase 3: User Story 1 - Structured-only completion remains compatible (Priority: P1)

**Purpose**: Common chats with explicit `Extraction rules` and no active calendar complete exactly when structured state is complete.

**Independent verification**: backend tests show structured-only success completes with backward-compatible reason; incomplete/failed/absent structured states remain active.

### Testing/testing for US1

- [X] T013 [P] [US1] Add structured-only complete/incomplete/no-marker tests in `Portal.Tests/ChatAi/FB051_CompositeCompletionGateTests.cs`
- [X] T014 [P] [US1] Update existing structured-only orchestration completion regression in `Portal.Tests/ChatAi/ChatOrchestrationSimpleModeTests.cs`

### Implementation of US1

- [X] T015 [US1] Implement structured-only completion reason compatibility in `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T016 [US1] Ensure no-marker or fallback extraction parsing does not enable structured completion in `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T017 [US1] Apply composite gate in normal provider branch without changing existing structured completion message behavior in `Portal/Services/ChatAi/ChatOrchestrationService.cs`

**Checkpoint**: US1 passes independently with no calendar assignment.

---

## Phase 4: User Story 2 - Appointment-only completion after booking (Priority: P1)

**Purpose**: chats with active calendar and no explicit extraction rules complete after successful booking/draft `Booked`.

**Independent verification**: backend tests show draft `Booked` completes appointment-only sessions, intermediate draft states and non-success coordinator outcomes do not complete.

### Testing/testing for US2

- [X] T018 [P] [US2] Add appointment-only booked and intermediate draft-state tests in `Portal.Tests/ChatAi/FB051_CompositeCompletionGateTests.cs`
- [X] T019 [P] [US2] Add duplicate-booking-through-draft-booked regression using existing calendar fixtures in `Portal.Tests/ChatAi/FB051_CompositeCompletionGateTests.cs`
- [X] T020 [P] [US2] Add non-success coordinator outcome regressions for `NeedsMoreInformation`, `NeedsConfirmation`, `Unavailable`, `OutsideBookingHorizon`, `InvalidCalendar` and `NoAction` in `Portal.Tests/ChatAi/FB051_CompositeCompletionGateTests.cs`

### Implementation of US2

- [X] T021 [US2] Implement appointment-only completion reason when active calendar assignment and draft `Booked` are present in `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T022 [US2] Ensure `Collecting`, `ReadyForValidation`, `AwaitingConfirmation`, `Blocked` and `Failed` block appointment completion in `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T023 [US2] Ensure stale draft without active calendar assignment does not block structured-only completion in `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T024 [US2] Ensure server-authored non-success coordinator replies keep `IsSessionCompleted = false` in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T025 [US2] Ensure confirmation-required `NeedsConfirmation` and draft `AwaitingConfirmation` remain recoverable open-chat states in `Portal/Services/ChatAi/ChatOrchestrationService.cs`

**Checkpoint**: US2 passes independently with active calendar and no structured flow.

---

## Phase 5: User Story 3 - Mixed chat completes only after both flows (Priority: P1)

**Purpose**: active calendar + explicit extraction rules requires both structured success and appointment success.

**Independent verification**: backend matrix tests cover only structured complete, only appointment booked, neither complete, and both complete.

### Testing/testing for US3

- [X] T026 [P] [US3] Add mixed completion matrix tests in `Portal.Tests/ChatAi/FB051_CompositeCompletionGateTests.cs`
- [X] T027 [P] [US3] Add regression that `StructuredDataState.IsComplete == true` does not complete mixed chat before booking in `Portal.Tests/ChatAi/FB051_CompositeCompletionGateTests.cs`
- [X] T028 [P] [US3] Add regression that appointment `Booked` does not complete mixed chat before structured completion in `Portal.Tests/ChatAi/FB051_CompositeCompletionGateTests.cs`

### Implementation of US3

- [X] T029 [US3] Implement combined completion matrix and `StructuredDataAndAppointmentComplete` reason in `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T030 [US3] Ensure composite gate does not copy/sync fields between `AppointmentDraft` and `StructuredDataState` in `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T031 [US3] Add blocked-reason diagnostics for waiting structured, waiting appointment and waiting both in `Portal/Services/ChatAi/CompletionDetectionService.cs`

**Checkpoint**: US3 passes independently by setting persisted structured/draft states.

---

## Phase 6: User Story 4 - Server-authored branch uses same completion side effects (Priority: P1)

**Purpose**: deterministic calendar booking branch completes sessions with the same completion message, summary and `ChatCompleted` behavior as normal provider branch.

**Independent verification**: server-authored booked response applies composite gate, returns `IsSessionCompleted = true`, persists optional completion message, requests summary and dispatches `ChatCompleted` once; server-authored non-success responses keep the chat open.

### Testing/testing for US4

- [X] T032 [P] [US4] Add server-authored booked completion test in `Portal.Tests/ChatAi/FB051_CompositeCompletionGateTests.cs`
- [X] T033 [P] [US4] Add idempotency test for repeated completion/duplicate booking side effects in `Portal.Tests/ChatAi/FB051_CompositeCompletionGateTests.cs`
- [X] T034 [P] [US4] Add or update ChatWebApp completed-state Playwright scenario in `Portal.UiTests/FB-051-composite-completion-gate.cs` covering no completion for only-one-flow-complete, `NeedsConfirmation`, unavailable/blocked calendar responses, and completion after composite success

### Implementation of US4

- [X] T035 [US4] Replace server-authored hardcoded `IsSessionCompleted = false` with composite decision result in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T036 [US4] Reuse shared completion side-effect helper for normal provider and server-authored branches in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T037 [US4] Ensure summary generation and `DispatchChatCompletedBestEffortAsync` are called once after composite completion in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T038 [US4] Ensure completion stream event includes actual `SessionState`, `IsSessionCompleted`, `Message` and `IsServerAuthored` values in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T039 [US4] Verify Playwright test uses only `Portal.UiTests/UiBrowserLauncher.cs` for browser launch in `Portal.UiTests/FB-051-composite-completion-gate.cs`

**Checkpoint**: US4 passes independently through orchestration/server-authored path.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final inspection and closeout only after implementation.

- [X] T040 [P] Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB051|CompletionDetection|CalendarAppointment|ChatOrchestration"` and record result in `specs/FB-051-composite-completion-gate/quickstart.md`
- [X] T041 Run minimal build `dotnet build Portal.sln --no-restore` or document Database tooling blocker and fallback in `specs/FB-051-composite-completion-gate/quickstart.md`
- [X] T042 Run UI readiness `Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing`, start compose if needed, then run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB051`; record result in `specs/FB-051-composite-completion-gate/quickstart.md`
- [X] T043 Verify no direct Playwright launch outside shared helper with `rg -n "Chromium\\.LaunchAsync" Portal.UiTests -g "!UiBrowserLauncher.cs" -g "!README.md"` and record result in `specs/FB-051-composite-completion-gate/quickstart.md`
- [X] T044 Verify no Database schema or EF migration changes via `git diff -- Database Portal/Data` and record result in `specs/FB-051-composite-completion-gate/quickstart.md`
- [X] T045 Verify no env/example config changes via `git diff -- .env.example Portal/.env.example ChatWebApp/.env.example Util/.env.portal.example` and record result in `specs/FB-051-composite-completion-gate/quickstart.md`
- [X] T046 Verify observability and privacy: completion diagnostics contain reason codes/state names but no raw PII/secrets in `Portal/Services/ChatAi/CompletionDetectionService.cs` and `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T047 After all checks pass, update only `FB-051` from `[ ]` to `[x]` in `docs/Feature-Backlog.md`; if blocked, leave `[ ]` and document blocker in `specs/FB-051-composite-completion-gate/quickstart.md`

---

## Dependencies and implementation

- **Phase 1 Setup**: no dependencies.
- **Phase 2 Foundational**: depends on Phase 1 and blocks all stories.
- **US1 Structured-only**: depends on Phase 2; validates backward compatibility.
- **US2 Appointment-only**: depends on Phase 2; can run after or parallel with US1 once foundational gate exists.
- **US3 Mixed**: depends on US1 and US2 semantics.
- **US4 Server-authored side effects**: depends on Phase 2 and should be finalized after US1-US3 gate decisions are stable.
- **Final phase**: after selected implementation scope, ideally after all P1 stories because all four are P1.

## Parallel Execution Examples

```text
# After Phase 2:
T013 and T014 can run in parallel for US1 tests.
T018, T019 and T020 can run in parallel for US2 tests.
T026, T027 and T028 can run in parallel for US3 matrix coverage.
T032, T033 and T034 can run in parallel because they touch backend and UI test files separately.
```

## Implementation Strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Complete US1 to preserve existing structured-only behavior.
3. Complete US2 to enable appointment-only completion and protect non-success coordinator outcomes.
4. Complete US3 to enforce mixed gate.
5. Complete US4 to make server-authored booking path consistent.

### Incremental delivery

1. Land composite gate and paused-bot tests first.
2. Implement gate decisions without changing orchestration side effects.
3. Wire normal provider branch and preserve existing tests.
4. Wire server-authored branch and add UI regression for success and non-success calendar replies.
5. Run final checks and only then close `FB-051` in Feature Backlog.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack, frontend build pipeline, queue, worker or microservice.
- Do not add Portal UI/navigation changes; `UILib` references are not applicable for this feature.
- Completion gate must not use structured data to make booking decisions and must not copy/sync fields between draft and structured state.
- Paused bot turns and non-success coordinator outcomes must keep sessions open.
- Backlog item `FB-051` remains `[ ]` until implementation and verification complete.
