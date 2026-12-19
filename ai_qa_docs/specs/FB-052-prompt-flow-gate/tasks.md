# FB-052 Prompt-derived flow gate

**Input data**: Design documents from `specs/FB-052-prompt-flow-gate/`  
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/prompt-contract.md`, `contracts/runtime-flow-gate.md`, `quickstart.md`

**Tests**: Backend tests are mandatory, so feature changes branching, prompt parsing, data readiness, calendar bookingGates and completion side effects. Playwright UI/e2e tests required for visible ChatWebApp behavior andCompleted-state. No new Portal UI/navigation; `UILib` review marked not applicable in spec/plan.

**Organization**: The tasks are grouped by user story so that each story can be implemented and verified independently after the Foundational phase.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`,...)
- The description specifies the exact path to the file or explicitly states that the task does not change the files.

## Phase 1: Setup

**Appointment**: Prepare context, test files and integration touch points without changing runtime behavior.

- [X] T001 Check no UI/schema/config scope and no `UILib` applicability in `specs/FB-052-prompt-flow-gate/spec.md`, `specs/FB-052-prompt-flow-gate/plan.md`, `specs/FB-052-prompt-flow-gate/contracts/prompt-contract.md`, `specs/FB-052-prompt-flow-gate/contracts/runtime-flow-gate.md` (no file changes)
- [X] T002 [P] Create feature-specific backend test file skeleton for prompt flow gate scenarios in `Portal.Tests/ChatAi/FB052_PromptFlowGateTests.cs`
- [X] T003 [P] Create feature-specific UI/e2e test file skeleton using `UiBrowserLauncher` in `Portal.UiTests/FB-052-prompt-flow-gate.cs`
- [X] T004 constructor/DI impact for flow gate integration in `Portal/Program.cs`, `Portal.Tests/ChatAi/ChatOrchestrationStreamingTests.cs`, `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs` (no file changes)

---

## Phase 2: Foundational

**Appointment**: A common prompt-flow framework that blocks all user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T005 Create runtime records/interfaces `PromptFlowPlan`, `StructuredFieldRequirement`, `StructuredDataProgress`, `AppointmentIntentSource` and `IPromptFlowGateService` in `Portal/Services/ChatAi/PromptFlowGateService.cs`
- [X] T006 `StructuredRequiredFieldResolver` with generic required/collect/pre-booking field detection in `Portal/Services/ChatAi/StructuredRequiredFieldResolver.cs`
- [X] T007 `PromptFlowGateService.BuildPlanAsync` with active calendar assignment lookup, prompt/template booking intent and transcript user appointment intent in `Portal/Services/ChatAi/PromptFlowGateService.cs`
- [X] T008 Implement deterministic `EvaluateStructuredProgress` helper that compares required fields to `BusinessDataJson`, treats placeholders/examples/unrelated transcript-only text as missing, and selects one next missing field in `Portal/Services/ChatAi/PromptFlowGateService.cs`
- [X] T009 User-safe field label/message formatting for one missing structured field per turn in `Portal/Services/ChatAi/PromptFlowGateService.cs`
- [X] T010 `StructuredRequiredFieldResolver` and `IPromptFlowGateService` in dependency injection in `Portal/Program.cs`
- [X] T011 Test construction helpers for new prompt-flow dependencies in `Portal.Tests/ChatAi/ChatOrchestrationStreamingTests.cs` and `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`
- [X] T012 Add sanitized Serilog/debug details for flow flags, required/missing counts, selected missing key and override reason in `Portal/Services/ChatAi/PromptFlowGateService.cs`

**Checkpoint**: prompt flow plan can be built independently, required fields can be resolved without field-specific code, and tests can construct services with the new dependencies.

---

## Phase 3: User Story 1 - Generic structured collection plan from prompt (Priority: P1)

**Purpose**: runtime detects arbitrary prompt-derived required structured fields from `### Extraction rules ###`, persists deterministic missing state and does not rely on provider readiness.

**Independent verification**: prompt with arbitrary fields such as `vehicle_make`, `policy_number`, `preferred_language` produces structured flow enabled, deterministic missing fields and no hardcoded field-name behavior.

### Testing/testing for US1

- [X] T013 [US1] Add resolver tests for required list, JSON collect block, booking-precondition wording, duplicate normalization and prompt-order preservation in `Portal.Tests/ChatAi/FB052_PromptFlowGateTests.cs`
- [X] T014 [US1] Add resolver tests proving `Dialog instructions` and output-shape-only fields do not create blocking fields in `Portal.Tests/ChatAi/FB052_PromptFlowGateTests.cs`
- [X] T015 [US1] Add structured collector tests for provider `missingFields=[]` and `isComplete=true` override when arbitrary required fields are absent or contain placeholder/example/unrelated transcript-only values in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`
- [X] T016 [P] [US1] Add prompt contract assertions for `StructuredDataCollectionPromptBuilder` generic required-field guidance and no `age`/`weight`/`height` reliance in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`
- [X] T017 [P] [US1] Add dialog prompt assertions for one missing structured field guidance in `Portal.Tests/ChatAi/ChatPromptBuilderTests.cs`

### Implementation of US1

- [X] T018 [US1] Inject `IPromptFlowGateService` into `SimplePromptStructuredDataCollector` and compute prompt-derived required fields before provider merge in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`
- [X] T019 [US1] Override provider `MissingFields` and `IsComplete` after merge using deterministic `StructuredDataProgress`, including placeholder/example/unrelated transcript-only value rejection, in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`
- [X] T020 [US1] Preserve previous non-null business values and optional scaffold/null keys without erasing collected values in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`
- [X] T021 [US1] Update extraction worker prompt with field-agnostic required-field and completeness contract in `Portal/Services/ChatAi/StructuredDataCollectionPromptBuilder.cs`
- [X] T022 [US1] Update dialog prompt context to expose deterministic missing fields and instruct exactly one missing structured question in `Portal/Services/ChatAi/ChatPromptBuilder.cs`
- [X] T023 [US1] Add structured extraction debug details for deterministic override without raw PII values in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`

**Checkpoint**: US1 passes independently with no calendar assignment and arbitrary required structured fields.

---

## Phase 4: User Story 2 - Structured data gates appointment confirmation/booking in mixed flow (Priority: P1)

**Purpose**: mixed structured+appointment chats cannot reach final appointment confirmation, calendar event creation or completed-state while required structured fields are missing.

**Independent verification**: active calendar, bookable appointment draft and missing required structured fields returns exactly one missing structured-field prompt and leaves `CalendarEvent` absent.

### Testing/testing for US2

- [X] T024 [US2] Add mixed-flow backend test where ready appointment draft is blocked by missing `policy_number` before confirmation/booking in `Portal.Tests/ChatAi/FB052_PromptFlowGateTests.cs`
- [X] T025 [US2] Add mixed-flow backend test proving appointment-specific missing service/date/time is still asked before structured fields when draft is incomplete in `Portal.Tests/ChatAi/FB052_PromptFlowGateTests.cs`
- [X] T026 [US2] Add mixed-flow backend test for structured extraction failure keeping booking blocked with recoverable prompt or provider fallback in `Portal.Tests/ChatAi/FB052_PromptFlowGateTests.cs`
- [X] T027 [P] [US2] Add UI/e2e mixed-flow scenario asserting one missing arbitrary field per turn, no early `This chat is complete`, and no early `CalendarEvent` in `Portal.UiTests/FB-052-prompt-flow-gate.cs`

### Implementation of US2

- [X] T028 [US2] Inject `IPromptFlowGateService` into `CalendarAppointmentCoordinator` without changing appointment draft ownership in `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`
- [X] T029 [US2] Add structured gate check after appointment required-field validation and before duplicate/availability/confirmation/booking in `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`
- [X] T030 [US2] Return `AppointmentBookingStatus.NeedsMoreInformation` with one user-safe structured missing-field message and no event creation when gate blocks in `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`
- [X] T031 [US2] Ensure calendar debug trace records `StructuredRequiredFieldsMissing` reason, required/missing counts and selected field key without raw field values in `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`
- [X] T032 [US2] Preserve `collectedFieldsChanged` notification behavior when server-authored structured block messages are returned in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T033 [US2] Ensure mixed-flow coordinator block keeps session open and bypasses completion side effects in `Portal/Services/ChatAi/ChatOrchestrationService.cs`

**Checkpoint**: US2 passes independently through server-authored calendar path without creating events early.

---

## Phase 5: User Story 3 - Appointment-only flow remains simple (Priority: P1)

**Purpose**: appointment-only chats with active calendar assignment and booking intent still book and complete without required structured data.

**Independent verification**: prompt/template booking intent or explicit user appointment request enables appointment flow; absence of required structured fields does not block booking or completion.

### Testing/testing for US3

- [X] T034 [US3] Add appointment-flow enablement tests for active calendar plus prompt/template booking intent in `Portal.Tests/ChatAi/FB052_PromptFlowGateTests.cs`
- [X] T035 [US3] Add appointment-flow enablement tests for active calendar plus explicit user appointment request in transcript in `Portal.Tests/ChatAi/FB052_PromptFlowGateTests.cs`
- [X] T036 [US3] Add regression test proving active calendar without prompt/user booking intent does not enable appointment completion blocking in `Portal.Tests/ChatAi/FB052_PromptFlowGateTests.cs`
- [X] T037 [P] [US3] Add UI/e2e appointment-only booking scenario that reaches completed state without required structured fields in `Portal.UiTests/FB-052-prompt-flow-gate.cs`

### Implementation of US3

- [X] T038 [US3] Implement prompt/template booking-intent detection without requiring specific business domain words in `Portal/Services/ChatAi/PromptFlowGateService.cs`
- [X] T039 [US3] Implement latest/transcript user appointment-request detection without client-controlled flow flags in `Portal/Services/ChatAi/PromptFlowGateService.cs`
- [X] T040 [US3] Use appointment flow plan to decide whether `TryUpdateAppointmentDraftAsync` runs instead of any active calendar assignment alone in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T041 [US3] Use appointment flow plan to decide whether server-authored calendar coordinator runs in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T042 [US3] Ensure optional structured fields and output-shape-only fields do not block appointment-only booking in `Portal/Services/ChatAi/PromptFlowGateService.cs`

**Checkpoint**: US3 passes independently with appointment-only prompts and no blocking structured requirements.

---

## Phase 6: User Story 4 - Completion remains composite and flow-specific (Priority: P1)

**Purpose**: completion closes chat only after every enabled flow succeeds: structured-only, appointment-only or mixed.

**Independent verification**: completion matrix covers structured-only, appointment-only, structured-complete/appointment-pending, appointment-booked/structured-missing and all-complete scenarios.

### Testing/testing for US4

- [X] T043 [US4] Extend completion matrix tests with prompt-derived structured readiness and appointment intent enablement in `Portal.Tests/ChatAi/FB052_PromptFlowGateTests.cs`
- [X] T044 [US4] Add pre-existing booked appointment plus missing structured fields regression that keeps chat open and asks one missing field in `Portal.Tests/ChatAi/FB052_PromptFlowGateTests.cs`
- [X] T045 [US4] Add idempotency tests for repeated confirmations, duplicate booking detection and completion side effects in `Portal.Tests/ChatAi/FB052_PromptFlowGateTests.cs`
- [X] T046 [P] [US4] Add UI/e2e structured-only scenario that reaches completed state after arbitrary required fields are collected in `Portal.UiTests/FB-052-prompt-flow-gate.cs`
- [X] T047 [P] [US4] Add UI/e2e mixed all-complete scenario asserting completion message, disabled input and created calendar event after booking in `Portal.UiTests/FB-052-prompt-flow-gate.cs`

### Implementation of US4

- [X] T048 [US4] Update `CompletionDetectionService` to evaluate `PromptFlowPlan` instead of active-calendar-only appointment flow and provider-only structured readiness in `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T049 [US4] Preserve backward-compatible sync `Evaluate`/`CanComplete` behavior for existing tests while routing async runtime through prompt flow plan in `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T050 [US4] Update normal provider branch completion side effects to use new composite prompt-flow decision in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T051 [US4] Update server-authored calendar branch completion side effects to keep booked-but-structured-missing sessions open in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T052 [US4] Ensure summary generation, completion message and `ChatCompleted` dispatch remain once-only after composite success in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T053 [US4] Add sanitized completion blocked/completed diagnostics for structured-only, appointment-only and mixed outcomes in `Portal/Services/ChatAi/CompletionDetectionService.cs`

**Checkpoint**: US4 passes independently through persisted states and full orchestration.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check and closeout only after implementation.

- [X] T054 Update `specs/FB-052-prompt-flow-gate/quickstart.md` with actual backend/UI/build command results, dates and blockers if any
- [X] T055 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB052|StructuredData|CalendarAppointment|CompletionDetection|ChatOrchestration|PromptFlow"` and record result in `specs/FB-052-prompt-flow-gate/quickstart.md`
- [X] T056 Run minimal build `dotnet build Portal.sln --no-restore` or document project-level fallback/blocker in `specs/FB-052-prompt-flow-gate/quickstart.md`
- [X] T057 Check UI readiness with `Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats`, start `docker compose -f Util/docker-compose.yml up --build -d` if needed, and record result in `specs/FB-052-prompt-flow-gate/quickstart.md`
- [X] T058 Run UI/e2e tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB052` and record result in `specs/FB-052-prompt-flow-gate/quickstart.md`
- [X] T059 Verify Playwright browser launch contract with `rg -n "Chromium\\.LaunchAsync" Portal.UiTests -g "!UiBrowserLauncher.cs" -g "!README.md"` and record result in `specs/FB-052-prompt-flow-gate/quickstart.md`
- [X] T060 Verify no Database schema, EF migration or `ApplicationDbContext` changes unless spec/plan were updated first by checking `Database/`, `Portal/Data/ApplicationDbContext.cs` and migration folders (no file changes)
- [X] T061 Verify no `.env.example` or new secret/config requirement changes unless spec/plan were updated first by checking `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example`, `Util/.env.portal.example` (no file changes)
- [X] T062 Verify observability/privacy: flow diagnostics include reason codes and counts but no secrets or raw PII-heavy values in `Portal/Services/ChatAi/PromptFlowGateService.cs`, `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`, `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`, `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T063 Verify no hardcoded reliance on `age`, `weight` or `height` in runtime code with `rg -n "age|weight|height" Portal/Services/ChatAi Portal/Services/Calendars Portal.Tests/ChatAi/FB052_PromptFlowGateTests.cs Portal.UiTests/FB-052-prompt-flow-gate.cs` and record intentional test-only mentions in `specs/FB-052-prompt-flow-gate/quickstart.md`
- [X] T064 Verify no new Portal UI/navigation changes and no UILib-dependent implementation by checking `Portal/Views/`, `Portal/wwwroot/`, `docs/Portal-UI-Conventions.md` relevance and `specs/FB-052-prompt-flow-gate/plan.md` (no file changes)
- [X] T065 After all checks pass, update only `FB-052` from `[ ]` to `[x]` in `docs/Feature-Backlog.md`; if blocked, leave `[ ]` and document blocker in `specs/FB-052-prompt-flow-gate/quickstart.md`

---

## Dependencies and implementation

- **Phase 1 Setup**: no dependencies.
- **Phase 2 Foundational**: depends on Phase 1 and blocks all stories.
- **US1 Generic structured collection**: depends on Phase 2; validates field-agnostic required fields and deterministic structured readiness.
- **US2 Mixed calendar block**: depends on US1 structured readiness and Phase 2 flow gate.
- **US3 Appointment-only**: depends on Phase 2; can run after or parallel with US1 once appointment intent detection exists, but must be regression-tested after US2.
- **US4 Composite completion**: depends on US1 and US3 semantics; should be finalized after US2 calendar block is stable.
- **Final phase**: after all P1 stories because all four are required for the agreed fix.

## Parallel Execution Examples

```text
# Phase 1:
T002 and T003 can run in parallel because they create different test files.

# After Phase 2:
T016 and T017 can run in parallel with other US1 tests because they touch different prompt test files.
T027 can run in parallel with US2 backend tests after the UI seed shape is clear.
T037 can run in parallel with US3 backend tests once appointment-only seed data is defined.
T046 and T047 can run in parallel with US4 backend completion tests after final runtime behavior is stable.
T054 should run after T055-T058 because it aggregates command results into the same quickstart file.
```

## Implementation Strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Complete US1 to make structured readiness deterministic and field-agnostic.
3. Stop and verify US1 independently with backend tests.

### Incremental delivery

1. Add US2 to block mixed-flow calendar final progress before structured data is complete.
2. Add US3 to preserve appointment-only behavior and new appointment intent rules.
3. Add US4 to wire composite completion through normal and server-authored branches.
4. Run backend and UI/e2e checks, then close `FB-052` in Feature Backlog only after successful verification.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack, frontend build pipeline, queue, worker or microservice.
- Do not add Portal UI/navigation changes; `UILib` references are not applicable for this feature.
- Required structured fields must be derived only from `### Extraction rules ###`; `Dialog instructions` cannot create blocking fields.
- Appointment flow is enabled only with active calendar assignment plus prompt/template booking intent or explicit user appointment request.
- Calendar event creation and final confirmation must remain server-owned and must not happen while required structured fields are missing.
- `StructuredDataState` and `AppointmentDraft` remain independent projections; do not copy values between them.
- Backlog item `FB-052` remains `[ ]` until implementation and verification complete.
