# FB-053 Single prompt orchestration for AI chat and appointment booking

**Input data**: Design documents from `specs/FB-053-single-prompt-orchestration/`  
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/prompt-runtime-contract.md`, `contracts/server-action-loop.md`, `quickstart.md`

**Tests**: Backend tests are mandatory because feature changes orchestration branching, prompt/runtime contract parsing, stateValidation, calendar action execution, booking gates and completion side effects. Playwright UI/e2e tests requiredFor visible ChatWebApp behavior and completed-state. No new Portal UI/navigation; `UILib` review marked not applicablein spec/plan.

**Organization**: The tasks are grouped by user story so that each story can be implemented and verified independently after the Foundational phase.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`,...)
- The description specifies the exact path to the file or explicitly states that the task does not change the files.

## Phase 1: Setup

**Appointment**: Prepare feature-specific files and verification surfaces without changing runtime behavior.

- [X] T001 Check no UI/schema/config scope and no `UILib` applicability in `specs/FB-053-single-prompt-orchestration/spec.md`, `specs/FB-053-single-prompt-orchestration/plan.md`, `specs/FB-053-single-prompt-orchestration/contracts/prompt-runtime-contract.md`, `specs/FB-053-single-prompt-orchestration/contracts/server-action-loop.md` (no file changes)
- [X] T002 [P] Create feature-specific orchestration backend test file skeleton in `Portal.Tests/ChatAi/FB053_SinglePromptOrchestrationTests.cs`
- [X] T003 [P] Create feature-specific runtime envelope contract test file skeleton in `Portal.Tests/ChatAi/FB053_RuntimeEnvelopeContractTests.cs`
- [X] T004 [P] Create feature-specific calendar action-loop test file skeleton in `Portal.Tests/ChatAi/FB053_CalendarActionLoopTests.cs`
- [X] T005 [P] Create feature-specific ChatWebApp UI/e2e test file skeleton using `UiBrowserLauncher` in `Portal.UiTests/FB-053-single-prompt-orchestration.cs`
- [X] T006 Create a canonical docs skeleton for server-expected prompt/runtime contract in `docs/Chat-Runtime-Prompt-Contract.md`
- [X] T007 constructor/DI impact for runtime envelope/action-loop integration in `Portal/Program.cs`, `Portal/Services/ChatAi/ChatOrchestrationService.cs`, `Portal.Tests/ChatAi/FakeStreamingAiProvider.cs` (no file changes)

---

## Phase 2: Foundational

**Appointment**: Common runtime DTOs, parser, prompt contract builder and action executor foundation that block all user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T008 Create runtime DTOs/enums for `ModelOrchestrationEnvelope`, `UnifiedStateUpdate`, `ServerActionRequest`, `ServerActionResult`, `CalendarSlotContext` and repair metadata in `Portal/Services/ChatAi/ChatRuntimeModels.cs`
- [X] T009 Implement strict JSON envelope parsing, validation result and failure reason codes in ZZXPH0Z
- [X] T010 Implement prompt/context builder for owner prompt, platform contract, structured state, appointment state, calendar constraints, slots and validation result in ZZXPH0Z
- [X] T011 Implement deterministic machine-readable prompt declarations parser for service whitelist, required booking fields and aliases in ZZXPH0Z
- [X] T012 Implement unified state mapping helper from `state_update` to `ChatSessionStructuredDataState` and `ChatSessionAppointmentDraft` in `Portal/Services/ChatAi/ChatRuntimeStateMapper.cs`
- [X] T013 Create calendar action request/result models and slot ID helpers for `find_slots`, `validate_appointment`, `book_appointment` in `Portal/Services/Calendars/CalendarServerActionModels.cs`
- [X] T014 `ICalendarServerActionExecutor` and initial action dispatch shell without behavior changes
- [X] T015 Register runtime parser, prompt contract builder, declaration parser, state mapper and calendar action executor in dependency injection in `Portal/Program.cs`
- [X] T016 Fake provider/test helper to emit full JSON envelopes and capture follow-up calls
- [X] T017 Add sanitized log/debug event constants for envelope parse/retry/reject, action requested/executed, slot count and validation result in `Portal/Services/ChatAi/ChatAiLogEvents.cs`, `Portal/Services/Calendars/CalendarLogEvents.cs`
- [X] T018 Complete initial field list and examples outline in canonical docs contract in `docs/Chat-Runtime-Prompt-Contract.md`
- [X] T019 Add paused-session regression proving bot paused skips unified model/action loop and server actions in `Portal.Tests/ChatAi/FB053_SinglePromptOrchestrationTests.cs`
- [X] T020 Implement paused-session guard before runtime envelope/action loop and before `ICalendarServerActionExecutor` dispatch in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T021 Add security boundary tests for quota/session/link scoping and rejection of client-controlled calendar IDs, slot IDs, flow flags and completion states in `Portal.Tests/ChatAi/FB053_SinglePromptOrchestrationTests.cs`
- [X] T022 Implement server-side guards so calendar/action/slot/completion state is resolved only from owner/session-scoped server context in `Portal/Services/ChatAi/ChatOrchestrationService.cs`, `Portal/Services/Calendars/CalendarServerActionExecutor.cs`

**Checkpoint**: runtime envelope can be parsed, model context can be built, and server action requests can be routed without applying user-visible behavior changes.

---

## Phase 3: User Story 1 - Owner's Prompt Manages Agent Behavior (Priority: P1)

**Purpose**: first visible response and normal intake questions are model-authored from the full Portal owner prompt, not generic server-generated appointment text.

**Independent verification**: dental appointment prompt with role, service whitelist, one-question-at-a-time rule and office phone guidance responds to `Hi` with a natural model-authored dental-agent question and does not show generic "Service, Date, Time, Phone, Name" text.

### Testing/testing for US1

- [X] T023 [US1] Add prompt context test proving full `Dialog instructions` and `Extraction rules` reach the main model request in `Portal.Tests/ChatAi/FB053_SinglePromptOrchestrationTests.cs`
- [X] T024 [US1] Add dental `Hi` orchestration regression proving no `NeedsMoreInformation` bypass and no generic multi-field server text in `Portal.Tests/ChatAi/FB053_SinglePromptOrchestrationTests.cs`
- [X] T025 [US1] Add unsupported-service prompt behavior regression proving visible reply comes from model-authored owner prompt guidance in `Portal.Tests/ChatAi/FB053_SinglePromptOrchestrationTests.cs`
- [X] T026 [P] [US1] Add ChatWebApp UI/e2e greeting regression for dental prompt and absence of generic missing-field response in `Portal.UiTests/FB-053-single-prompt-orchestration.cs`
- [X] T027 [P] [US1] Add ChatWebApp UI/e2e missing-field collection path proving the model asks one prompt-consistent field at a time in `Portal.UiTests/FB-053-single-prompt-orchestration.cs`
- [X] T028 [US1] Add streaming regression for normal and action follow-up `assistant_message` events in `Portal.Tests/ChatAi/FB053_SinglePromptOrchestrationTests.cs`

### Implementation of US1

- [X] T029 [US1] Update unified prompt/context generation to include full owner prompt plus platform contract and current state in `Portal/Services/ChatAi/ChatRuntimePromptContractBuilder.cs`
- [X] T030 [US1] Update `ChatPromptBuilder` integration so normal turns use the unified runtime prompt without dropping `Dialog instructions` in `Portal/Services/ChatAi/ChatPromptBuilder.cs`
- [X] T031 [US1] Route normal model-enabled turns through model-owned envelope flow before any appointment coordinator bypass in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T032 [US1] Replace appointment `NeedsMoreInformation` user-facing bypass with runtime context/action result behavior for normal turns in `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`
- [X] T033 [US1] Preserve server-generated user-facing messages only for platform/hard runtime failures in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T034 [US1] Add sanitized debug entries for owner prompt included, model-authored reply path and blocked server-authored business text in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T035 [US1] Preserve existing `ChatAiStreamEvent` tokenized/equivalent streaming semantics for model-authored normal and grounded follow-up replies in `Portal/Services/ChatAi/ChatOrchestrationService.cs`

**Checkpoint**: US1 passes independently: a greeting in appointment-enabled chat produces a model-authored prompt-consistent response and no generic server missing-fields text.

---

## Phase 4: User Story 2 - Model leads JSON state in one runtime contract (Priority: P1)

**Purpose**: every normal turn can produce one parseable envelope with `assistant_message`, `state_update` and optional `requested_server_action`; persisted business/appointment state follows deterministic alias and validation rules.

**Independent verification**: a turn that supplies full name/phone/preferred date time updates owner-defined JSON fields and typed appointment draft aliases without requiring separate LLM extractor prompts; invalid envelopes do not mutate state and get one repair retry.

### Testing/testing for US2

- [X] T036 Add envelope parser tests for valid envelope, missing top-level fields, invalid JSON and forbidden extra server-parsed shapes in ZZXPH0Z
- [X] T037 [US2] Add state alias mapping tests for ZZXPH0ZZ/ZZXPH1ZZ, ZZXPH2ZZ/ZZXPH3ZZ, ZZXPH4ZZ/date/time and notes in `Portal.Tests/ChatAi/FB053_RuntimeEnvelopeContractTests.cs`
- [X] T038 Add invalid-envelope repair tests proving exactly one retry and no partial state/action application
- [X] T039 Add happy-path no-extractor regression proving structured and appointment state update from one envelope in `Portal.Tests/ChatAi/FB053_SinglePromptOrchestrationTests.cs`
- [X] T040 Add prompt/docs contract assertions for server-parsed field names in `docs/Chat-Runtime-Prompt-Contract.md` and backend tests in `Portal.Tests/ChatAi/FB053_RuntimeEnvelopeContractTests.cs`
- [X] T041 [US2] Add fallback extractor regression proving any remaining structured/calendar extractor does not own user-facing behavior and does not drop Portal prompt constraints in `Portal.Tests/ChatAi/FB053_RuntimeEnvelopeContractTests.cs`

### Implementation of US2

- [X] T042 [US2] Complete strict envelope validation for `assistant_message`, `state_update`, `requested_server_action`, `completion_signal` and `error_retry` in `Portal/Services/ChatAi/ChatRuntimeEnvelopeParser.cs`
- [X] T043 [US2] Implement state alias mapping and placeholder/example rejection for owner business fields and appointment draft fields in `Portal/Services/ChatAi/ChatRuntimeStateMapper.cs`
- [X] T044 [US2] Apply validated non-action `state_update` to `ChatSessionStructuredDataState` and `ChatSessionAppointmentDraft` in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T045 [US2] Ensure separate structured/calendar extractor prompts are bypassed or fallback-only for normal happy path in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`, `Portal/Services/Calendars/AppointmentDraftService.cs`
- [X] T046 [US2] Implement one strict repair retry for invalid model envelope and safe platform failure after retry failure in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T047 [US2] Ensure completion/readiness hints from model are treated as non-authoritative and passed to server completion gate only as diagnostics in `Portal/Services/ChatAi/ChatRuntimeStateMapper.cs`
- [X] T048 [US2] Add sanitized debug/log entries for state keys applied/rejected, alias failures, repair attempt and repair failure in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T049 [US2] Update canonical docs with final envelope/state alias semantics and repair behavior in `docs/Chat-Runtime-Prompt-Contract.md`

**Checkpoint**: US2 passes independently: one model envelope updates state safely, invalid envelopes do not mutate state/action, and extractor prompts no longer own normal user-facing behavior.

---

## Phase 5: User Story 3 - Available slots are transmitted as server context (Priority: P1)

**Purpose**: model can request `find_slots`; server supplies bounded slot IDs only after that action; visible slot suggestions use only server-supplied slots.

**Independent verification**: a turn with enough appointment constraints requests `find_slots`, follow-up model context receives `available_slots`, and user-visible response offers only those slots; ordinal selection resolves to a server slot ID.

### Testing/testing for US3

- [X] T050 [US3] Add action-loop test proving concrete `available_slots` are absent before successful `find_slots` in `Portal.Tests/ChatAi/FB053_CalendarActionLoopTests.cs`
- [X] T051 [US3] Add `find_slots` action test for bounded server-supplied slot IDs, display labels, timezone and empty-slot recovery in `Portal.Tests/ChatAi/FB053_CalendarActionLoopTests.cs`
- [X] T052 [US3] Add ordinal/natural-language slot selection resolution test from "the second one" to server slot ID in `Portal.Tests/ChatAi/FB053_CalendarActionLoopTests.cs`
- [X] T053 [P] [US3] Add ChatWebApp UI/e2e slot suggestion scenario proving visible times come only from server-supplied slots in `Portal.UiTests/FB-053-single-prompt-orchestration.cs`

### Implementation of US3

- [X] T054 [US3] Implement `find_slots` execution using active calendar assignment and `CalendarAvailabilityService.GetAvailableSlotsAsync` in `Portal/Services/Calendars/CalendarServerActionExecutor.cs`
- [X] T055 [US3] Implement turn/session-scoped slot ID generation, bounded slot list and slot metadata projection in `Portal/Services/Calendars/CalendarServerActionExecutor.cs`
- [X] T056 [US3] Build calendar constraints without concrete slots before `find_slots` in `Portal/Services/ChatAi/ChatRuntimePromptContractBuilder.cs`
- [X] T057 [US3] Add follow-up model call context with `available_slots` after successful `find_slots` in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T058 [US3] Resolve ordinal/natural-language selected slot references against prior server-supplied slots before validation/booking in `Portal/Services/Calendars/CalendarServerActionExecutor.cs`
- [X] T059 [US3] Ensure model-visible prompt forbids invented concrete availability and names `find_slots` as the only slot source in `Portal/Services/ChatAi/ChatRuntimePromptContractBuilder.cs`
- [X] T060 [US3] Add sanitized debug/log entries for slot search constraints, slot count, slot IDs and no-slots reason codes in `Portal/Services/Calendars/CalendarServerActionExecutor.cs`
- [X] T061 [US3] Update canonical docs with `find_slots`, `calendar_context`, `available_slots` and slot selection examples in `docs/Chat-Runtime-Prompt-Contract.md`

**Checkpoint**: US3 passes independently: concrete slots are action results, visible slot suggestions are server supplied, and selected slots resolve deterministically.

---

## Phase 6: User Story 4 - The server remains the deterministic authority for booking (Priority: P1)

**Purpose**: model can request validation/booking, but server remains the only authority for exact service, availability, confirmation, duplicates, event creation and completion.

**Independent verification**: `validate_appointment`/`book_appointment` revalidate service/date/time/horizon/slot/confirmation; invalid or unavailable requests create no event, successful booking creates exactly one event and follow-up visible response is model-authored from server result.

### Testing/testing for US4

- [X] T062 Add validation tests for invalid service, missing required booking fields, out-of-horizon dates and disallowed calendar constraints
- [X] T063 [US4] Add booking tests for confirmation-required result, successful event creation and duplicate/idempotent retry in `Portal.Tests/ChatAi/FB053_CalendarActionLoopTests.cs`
- [X] T064 [US4] Add stale slot/unavailable revalidation test proving no `CalendarEvent` is created and follow-up model receives validation result in `Portal.Tests/ChatAi/FB053_CalendarActionLoopTests.cs`
- [X] T065 [US4] Add unsafe model claim regression proving booking/availability text without server result is blocked, repaired or regenerated in `Portal.Tests/ChatAi/FB053_SinglePromptOrchestrationTests.cs`
- [X] T066 [P] [US4] Add ChatWebApp UI/e2e booking flow for slot selection, confirmation-required, successful booking and completed-state in `Portal.UiTests/FB-053-single-prompt-orchestration.cs`

### Implementation of US4

- [X] T067 [US4] Implement `validate_appointment` action with machine-readable service whitelist, required booking fields and calendar constraints in `Portal/Services/Calendars/CalendarServerActionExecutor.cs`
- [X] T068 [US4] Implement `book_appointment` action using `CalendarAvailabilityService.CheckSlotAsync` and `CalendarBookingService.CreateAiEventAsync` in `Portal/Services/Calendars/CalendarServerActionExecutor.cs`
- [X] T069 [US4] Enforce confirmation-required behavior and appointment summary handoff before event creation in `Portal/Services/Calendars/CalendarServerActionExecutor.cs`
- [X] T070 [US4] Enforce duplicate/idempotent booking behavior and already-booked result without second event creation in `Portal/Services/Calendars/CalendarServerActionExecutor.cs`
- [X] T071 [US4] Apply only validated non-terminal `state_update` before action and persist booking/completion state only after server result in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T072 [US4] Perform grounded follow-up model call with `server_validation_result` and display only the follow-up `assistant_message` in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T073 [US4] Update completion integration so model hints cannot complete chat and server result gates final completed-state in `Portal/Services/ChatAi/CompletionDetectionService.cs`, `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T074 [US4] Block, repair or regenerate visible model text that claims booking/availability without current server validation result in `Portal/Services/ChatAi/ChatRuntimeEnvelopeParser.cs`, `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T075 [US4] Add sanitized debug/log entries for validation status, reason code, booked event ID, duplicate result and completion decision in `Portal/Services/Calendars/CalendarServerActionExecutor.cs`, `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T076 [US4] Update canonical docs with `validate_appointment`, `book_appointment`, confirmation-required, unavailable recovery and duplicate booking examples in `docs/Chat-Runtime-Prompt-Contract.md`

**Checkpoint**: US4 passes independently: booking authority remains server-owned, event creation is idempotent, and visible booking/availability claims are grounded in server results.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final verification, documentation alignment and closeout only after implementation.

- [X] T077 Update `specs/FB-053-single-prompt-orchestration/quickstart.md` with actual backend/UI/build command results, dates and blockers if any
- [X] T078 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB053|SinglePrompt|ChatOrchestration|CalendarAppointment|Prompt|StructuredData"` and record result in `specs/FB-053-single-prompt-orchestration/quickstart.md`
- [X] T079 Run minimal build `dotnet build Portal.sln --no-restore` or document project-level fallback/blocker in `specs/FB-053-single-prompt-orchestration/quickstart.md`
- [X] T080 Check UI readiness with `Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats`, start `docker compose -f Util/docker-compose.yml up --build -d` if needed, and record result in `specs/FB-053-single-prompt-orchestration/quickstart.md`
- [X] T081 Run UI/e2e tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB053` and record result in `specs/FB-053-single-prompt-orchestration/quickstart.md`
- [X] T082 Verify Playwright browser launch contract with `rg -n "Chromium\\.LaunchAsync" Portal.UiTests -g "!UiBrowserLauncher.cs" -g "!README.md"` and record result in `specs/FB-053-single-prompt-orchestration/quickstart.md`
- [X] T083 Verify docs/tests contract alignment with `rg -n "assistant_message|state_update|requested_server_action|find_slots|available_slots|server_validation_result" docs/Chat-Runtime-Prompt-Contract.md specs/FB-053-single-prompt-orchestration/contracts Portal.Tests` and record result in `specs/FB-053-single-prompt-orchestration/quickstart.md`
- [X] T084 Verify no Database schema, EF migration or `ApplicationDbContext` changes unless spec/plan were updated first by checking `Database/`, `Portal/Data/ApplicationDbContext.cs` and migration folders (no file changes)
- [X] T085 Verify no `.env.example` or new secret/config requirement changes unless spec/plan were updated first by checking `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example`, `Util/.env.portal.example` (no file changes)
- [X] T086 Verify observability/privacy: diagnostics include reason codes, field keys/counts and slot IDs/counts but no secrets or raw PII-heavy values in `Portal/Services/ChatAi/ChatOrchestrationService.cs`, `Portal/Services/ChatAi/ChatRuntimeEnvelopeParser.cs`, `Portal/Services/Calendars/CalendarServerActionExecutor.cs`, `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T087 Verify no new Portal UI/navigation changes and no UILib-dependent implementation by checking `Portal/Views/`, `Portal/wwwroot/`, `docs/Portal-UI-Conventions.md` relevance and `specs/FB-053-single-prompt-orchestration/plan.md` (no file changes)
- [X] T088 After all checks pass, update only `FB-053` from `[ ]` to `[x]` in `docs/Feature-Backlog.md`; if blocked, leave `[ ]` and document blocker in `specs/FB-053-single-prompt-orchestration/quickstart.md`

---

## Dependencies and implementation

- **Phase 1 Setup**: no dependencies.
- **Phase 2 Foundational**: depends on Phase 1 and blocks all stories.
- **US1 Prompt-owned visible behavior**: depends on Phase 2; establishes model-authored replies and removes generic appointment bypass for normal turns.
- **US2 Unified JSON state**: depends on Phase 2; can run after or alongside US1 implementation, but final orchestration integration should be regression-tested with US1.
- **US3 Server-supplied slots**: depends on US2 envelope/action request semantics and Phase 2 calendar action shell.
- **US4 Server-owned booking authority**: depends on US2 state mapping and US3 slot resolution for selected-slot booking.
- **Final phase**: after all four P1 stories because they are all required for the agreed feature direction.

## Parallel Execution Examples

```text
# Phase 1:
T002, T003, T004, T005 and T006 can run in parallel because they create different files.

# Phase 2:
T008, T013 and T018 can start in parallel after Setup because they touch different DTO/docs files.
T009, T010, T011 and T012 should wait for T008.
T014 should wait for T013.

# US1:
T026 and T027 can run in parallel with backend US1 tests T023-T025 after the UI seed shape is known.

# US2:
T036-T038 can be split by parser/state/repair test focus, but coordinate because they share `Portal.Tests/ChatAi/FB053_RuntimeEnvelopeContractTests.cs`.
T039 can run in parallel with T036-T038 because it touches `Portal.Tests/ChatAi/FB053_SinglePromptOrchestrationTests.cs`.

# US3:
T053 can run in parallel with backend slot tests after test seed data is agreed.
T056 can run in parallel with T054-T055 because prompt context and calendar executor are separate files.

# US4:
T066 can run in parallel with backend booking tests after UI seed data is stable.
T073 can run in parallel with T067-T070 after server result contract is stable.

# Final:
T078-T083 are verification commands and can be run in the most efficient order once implementation is complete.
```

## Implementation Strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Complete US1 to restore prompt-owned visible behavior and eliminate the generic missing-fields bypass.
3. Stop and verify US1 independently with backend and UI greeting tests.

### Incremental delivery

1. Add US2 to make state updates and envelope validation deterministic.
2. Add US3 to make slot discovery explicit and server-supplied.
3. Add US4 to preserve deterministic validation/booking/completion authority.
4. Run backend and UI/e2e checks, then close `FB-053` in Feature Backlog only after successful verification.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack, frontend build pipeline, queue, worker or microservice.
- Do not add Portal UI/navigation changes; `UILib` references are not applicable for this feature.
- `Dialog instructions` are behavioral guidance; exact service whitelist and required booking fields must be declared in documented machine-readable prompt/contract sections for server validation.
- Concrete `available_slots` must appear only after explicit model-requested `find_slots`.
- First envelopes with `requested_server_action` are internal; only grounded follow-up model replies are visible.
- No partial state/action can be applied from invalid envelopes; repair retry is exactly once.
- Calendar event creation and completion remain server-owned and idempotent.
- Backlog item `FB-053` remains `[ ]` until implementation and verification complete.
