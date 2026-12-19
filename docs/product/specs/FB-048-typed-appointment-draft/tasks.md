# FB-048 Typed appointment draft and LLM-first extraction

**Input data**: Design documents from `specs/FB-048-typed-appointment-draft/`  
**Preconditions**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/)

**Tests**: mandatory because the feature changes Database schema, EF Core model, LLM extraction, merge policy,Coordinator validation, deterministic booking and ChatWebApp transcript behavior. UI layout/navigation does not change, but it is necessary.feature-specific Playwright regression for ChatWebApp behavior.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: A task can run in parallel if the files are different and independent of unfinished tasks.
- **[Story]**: `US1`, `US2`, `US3` are specified in user story phases only.
- All tasks below use the format `- [] T### [P?] [US?] Description with file path.

## Phase 1: Setup

**Appointment**: Prepare feature context and security checks before changing runtime behavior.

- [X] T001 Verify that the current branch `FB-048-typed-appointment-draft` corresponds to plan/spec and record the result in `specs/FB-048-typed-appointment-draft/quickstart.md`
- [X] T002 Verify that `specs/FB-048-typed-appointment-draft/spec.md` does not contain UI/navigation alternatives and UILib is not applicable to FB-048.
- [X] T003 Check the constitutional gates plan.md before implementation and record any blocker in `specs/FB-048-typed-appointment-draft/quickstart.md`
- [X] T004 [P] Check that `AGENTS.md` points to `specs/FB-048-typed-appointment-draft/plan.md`
- [X] T005 [P] Prepare a baseline review of current calendar runtime files `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`, `Portal/Services/ChatAi/ChatOrchestrationService.cs`, `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`

---

## Phase 2: Foundational

**Appointment**: A common DB/model/service framework that blocks all user stories.

**CRITICAL: ZZXPH0ZZ/ZZXPH1ZZ/ZZXPH2ZZ implementation cannot be started until Phase 2 is complete.

- [X] T006 [P] Add schema tests for `ChatSessionAppointmentDrafts`, `AppointmentDraftFieldDefinitions`, `ExtraFieldsJson`, `BookedEventId`, built-in seed rows and sqlproj include in ZZXPH4Z
- [X] T007 Create SQL table definition `dbo.ChatSessionAppointmentDrafts` with status check, `ExtraFieldsJson`, `BookedEventId`, defaults, FK, unique session index and diagnostics indexes in `Database/dbo/Tables/ChatSessionAppointmentDrafts.sql`
- [X] T008 Create SQL table definition `dbo.AppointmentDraftFieldDefinitions` with active built-in rows for `service`, `date`, `time`, `phone`, `name`, `email` and no default required Z`notes`Z row in `Database/dbo/Tables/AppointmentDraftFieldDefinitions.sql`
- [X] T009 Add both `<Build Include="dbo\\Tables\\ChatSessionAppointmentDrafts.sql" />` and `<Build Include="dbo\\Tables\\AppointmentDraftFieldDefinitions.sql" />` to `Database/Database.sqlproj`
- [X] T010 Add `ChatSessionAppointmentDraftStatus` enum and `ChatSessionAppointmentDraft` model with `ExtraFieldsJson`, `BookedEventId` and navigation in `Portal/Models/ChatSessions/ChatSessionModels.cs`Z
- [X] T011 Add `AppointmentDraftFieldDefinition` model for Database-backed supported intake field catalog in `Portal/Models/Calendars/CalendarModels.cs`
- [X] T012 Update `ChatSession` navigation property for `AppointmentDraft` in `Portal/Models/ChatSessions/ChatSessionModels.cs`
- [X] T013 Synchronize `ApplicationDbContext` mapping, one-to-one relationship, status conversion, field-definition mapping, indexes and `DbSet` registrations in `Portal/Data/ApplicationDbContext.cs`
- [X] T014 [P] Add DTOs `AppointmentDraftExtractionEnvelope`, `AppointmentDraftUpdateResult`, `AppointmentDraftFieldProvenance`, `AppointmentDraftFieldDefinitionDto` and `extraFields` shape in `Portal/Models/Calendars/CalendarViewModels.cs`
- [X] T015 [P] Add an appointment draft log event names without PII to `Portal/Services/Calendars/CalendarLogEvents.cs`
- [X] T016 Draft services, validators and supported field catalog access in DI
- [X] T017 EF Core model and Database project stay paired and no EF migrations were added, recording the check in `specs/FB-048-typed-appointment-draft/quickstart.md`
- [X] T018 Document owner-approved full calendar cleanup safety gates and no automatic destructive cleanup in ZZXPH0Z

**Checkpoint**: Database and EF model foundation exists, schema tests can be written/run, and user-story services can use typed draft state.

---

## Phase 3: User Story 1 - Draft is updated with LLM extraction (Priority: P1)

**Purpose**: LLM-assisted extraction updates typed draft fields, missing fields and provenance without leaking metadata into clean business JSON.

**Independent verification**: calendar-enabled chat session receives service/date/time/contact turns; `ChatSessionAppointmentDraft` updates expected fields and `ChatSessionStructuredDataState.BusinessDataJson` remains clean.

### Testing/testing for US1

- [X] T019 [P] [US1] Add tests for extraction prompt schema, `extraFields` and JSON-only response contract in `Portal.Tests/ChatAi/FB048_AppointmentDraftExtractionTests.cs`
- [X] T020 [P] [US1] Add tests for schema validator rejecting malformed JSON, unknown core fields, unsupported `extraFields` keys and invalid date/time/email in `Portal.Tests/ChatAi/FB048_AppointmentDraftExtractionTests.cs`
- [X] T021 [P] [US1] Add tests for merge preserving previous non-null values, unrelated `extraFields` and provenance without raw PII in `Portal.Tests/ChatAi/FB048_AppointmentDraftMergeTests.cs`
- [X] T022 [P] [US1] Orchestration tests proving draft extraction runs before coordinator for calendar-enabled sessions
- [X] T023 [P] [US1] Add tests proving clean business JSON has no draft status/provenance/internal fields or field-definition catalog data in ZZXPH0Z

### Implementation of US1

- [X] T024 [ZUS1] `IAppointmentDraftPromptBuilder` and prompt text for typed draft extraction with active field catalog and `extraFields` in `Portal/Services/Calendars/AppointmentDraftPromptBuilder.cs`
- [X] T025 [ZUS1] `AppointmentDraftSchemaValidator` for extraction envelope, built-in supported fields and DB-backed `extraFields` in `Portal/Services/Calendars/AppointmentDraftSchemaValidator.cs`
- [X] T026 Implement `AppointmentDraftMergePolicy` preserving valid fields, unrelated `extraFields` and writing safe provenance in `Portal/Services/Calendars/AppointmentDraftMergePolicy.cs`
- [X] T027 Implement `IAppointmentDraftService.UpdateAsync` with create/load draft, active field definitions, LiteLLM extraction, validation, merge and status update in `Portal/Services/Calendars/AppointmentDraftService.cs`
- [X] T028 [US1] `ChatOrchestrationService.StreamReplyAsync` to run appointment draft extraction after accepting client message and before coordinator validation
- [X] T029 Remove calendar fallback appointment extraction as coordinator source of truth while preserving owner-defined clean structured extraction
- [X] T030 [US1] Ensure ChatOrchestration loads `AppointmentDraft` with session includes where needed in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T031 Add Serilog safe reason-code logging for draft extraction requested/completed/failed and merge rejected in `Portal/Services/Calendars/AppointmentDraftService.cs`
- [X] T032 [US1] Verify no raw transcript, phone, email, name, event notes or `extraFields` values are logged from extraction failure previews in `Portal/Services/Calendars/AppointmentDraftService.cs`

**Checkpoint**: US1 is independently testable by draft extraction tests and clean JSON separation checks.

---

## Phase 4: User Story 2 - Coordinator verifies draft before creating an event (Priority: P1)

**Purpose**: deterministic coordinator books only from typed draft after prompt-required fields, allowed services and calendar rules pass.

**Independent verification**: backend tests feed complete/incomplete draft states and verify event creation, deterministic rejection, confirmation and status transitions.

### Testing/testing for US2

- [X] T033 [P] [US2] Add coordinator tests for supported complete draft creating one event, setting `Booked` and persisting `BookedEventId` in `Portal.Tests/ChatAi/FB048_AppointmentDraftCoordinatorTests.cs`
- [X] T034 [P] [US2] Add tests for unsupported service blocking without `CalendarEvent` and status `Blocked` in `Portal.Tests/ChatAi/FB048_AppointmentDraftCoordinatorTests.cs`
- [X] T035 [P] [US2] Add tests for missing required phone/name/email and DB-registered extra field keeping no event and status `Collecting` in `Portal.Tests/ChatAi/FB048_AppointmentDraftCoordinatorTests.cs`
- [X] T036 [P] [US2] Add tests for booking horizon, weekday, excluded date, capacity and duplicate failures setting `Blocked` in `Portal.Tests/ChatAi/FB048_AppointmentDraftCoordinatorTests.cs`
- [X] T037 [P] [US2] Add tests for `AwaitingConfirmation` then `Booked` after explicit confirmation in `Portal.Tests/ChatAi/FB048_AppointmentDraftCoordinatorTests.cs`
- [X] T038 [P] [US2] Add tests for whole-system-prompt required field parsing, incidental mentions not blocking,`notes` not blocking by default and DB-active extra fields blocking when missing

### Implementation of US2

- [X] T039 Extend `CalendarBookingPromptConstraints` to include required active supported appointment fields from whole system prompt and DB-backed field definitions in `Portal/Services/Calendars/CalendarBookingPromptConstraints.cs`
- [X] T040 [ZUS2] Refactor `CalendarAppointmentCoordinator` to load/read `ChatSessionAppointmentDraft` instead of parsing appointment fields from `BusinessDataJson`
- [X] T041 [US2] Implement required-field validation for service/date/time/phone/name/email and DB-backed `extraFields`, with `notes` excluded by default
- [X] T042 Preserve allowed-service deterministic validation using typed draft service value in ZZXPH0Z
- [X] T043 [US2] Keep availability, horizon, weekday, excluded date, capacity and duplicate checks before `CreateAiEventAsync` in `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`
- [X] T044 [US2] Update confirmation-before-add flow to set `AwaitingConfirmation` and book only after explicit confirmation in `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`
- [X] T045 [US2] Update draft status transitions to `ReadyForValidation`, `AwaitingConfirmation`, `Booked`, `Blocked` and `Failed` in coordinator outcomes in `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`
- [X] T046 [US2] Update `AppointmentSummaryBuilder` to build confirmation summary and notes from typed draft fields without leaking internal provenance or `extraFields` internals in `Portal/Services/Calendars/AppointmentSummaryBuilder.cs`
- [X] T047 [ZUS2] Update `AppointmentBookingRequest` use to receive typed draft values and optional `BookedEventId` flow to `Portal/Models/Calendars/CalendarViewModels.cs`
- [X] T048 [US2] Add sanitized logging for coordinator draft validation blocked/booked outcomes in `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`

**Checkpoint**: US2 is independently testable by feeding draft rows and verifying deterministic event creation/rejection without relying on LLM provider behavior.

---

## Phase 5: User Story 3 - Corrections and suggested slot selection remain safe (Priority: P1)

**Purpose**: client corrections and suggested slot choices update only intended draft fields and prevent stale deterministic refusals.

**Independent verification**: regression tests cover ordinal slot selection, repeated suggested slot text, stale unsupported service correction and invalid draft recovery.

### Testing/testing for US3

- [X] T049 [P] [US3] Add merge tests for ordinal suggested slot selection updating only date/time in `Portal.Tests/ChatAi/FB048_AppointmentDraftMergeTests.cs`
- [X] T050 [P] [US3] Add merge tests for repeated suggested slot text preserving service/contact fields and unrelated `extraFields` in `Portal.Tests/ChatAi/FB048_AppointmentDraftMergeTests.cs`
- [X] T051 [P] [US3] Add tests for latest allowed service correction overriding stale unsupported service in `Portal.Tests/ChatAi/FB048_AppointmentDraftCoordinatorTests.cs`
- [X] T052 [P] [US3] Add tests for stale/invalid date-time recovery to clarification instead of `we don't offer 07/01` to `Portal.Tests/ChatAi/FB048_AppointmentDraftCoordinatorTests.cs`
- [X] T053 [P] [US3] Add ChatWebApp Playwright regression for allowed-service chat completing under 6 client turns, suggested slot selection and required contact fields in ZZXPH0Z
- [X] T054 [P] [US3] Tests proving provider prompt/orchestration does not allow LLM-authored availability or booking claims without deterministic coordinator result in `Portal.Tests/ChatAi/ChatPromptBuilderTests.cs`

### Implementation of US3

- [X] T055 Implement suggested slot extraction from previous assistant server-authored offers in `AppointmentDraftMergePolicy`
- [X] T056 Implement ordinal choice handling for first/second/third option without changing service/contact fields or unrelated `extraFields`
- [X] T057 Implement latest allowed service correction against prompt allowed-service list before booking validation in ZZXPH0Z
- [X] T058 Implement stale/invalid draft recovery to safe clarification or provider continuation instead of deterministic unsupported-service refusal
- [X] T059 [US3] Ensure provider prompt still bans invented availability/booking claims when coordinator does not handle the turn in `Portal/Services/ChatAi/ChatPromptBuilder.cs`
- [X] T060 [US3] Update ChatWebApp test seed helpers for appointment draft/calendar state in `Portal.UiTests/FB-048-typed-appointment-draft.cs`
- [X] T061 [US3] Verify feature-specific UI test uses `UiBrowserLauncher` and no direct Chromium launch in `Portal.UiTests/FB-048-typed-appointment-draft.cs`

**Checkpoint**: US3 is independently testable by regression scenarios that previously caused stale services, date-as-service, and suggested-slot overwrites.

---

## Main article: Polish & Cross-Cutting Concerns

**Appointment**: Final check, documentation of results and closeout.

- [X] T062 [P] Update `specs/FB-048-typed-appointment-draft/quickstart.md` with actual build/backend/UI command results or blockers
- [X] T063 [P] Verify `.env.example` has no required FB-048 changes and record no-new-env decision in `specs/FB-048-typed-appointment-draft/quickstart.md`
- [X] T064 [P] Verify no EF migrations were added and record Database-project-only schema workflow in `specs/FB-048-typed-appointment-draft/quickstart.md`
- [X] T065 [P] Verify no raw phone/email/name/transcript/notes/extraFields/secrets appear in new logs or diagnostics by reviewing `Portal/Services/Calendars/AppointmentDraftService.cs` and `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`
- [X] T066 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB048|FB047|FIX042|FIX041|FIX040|FIX039|FIX038|StructuredDataCollection"` and record result in `specs/FB-048-typed-appointment-draft/quickstart.md`
- [X] T067 Run minimum build `dotnet build Portal.sln --no-restore` or documented project fallback and record result in `specs/FB-048-typed-appointment-draft/quickstart.md`
- [X] T068 Check `http://localhost:64921/Chats` readiness for UI tests and record result in `specs/FB-048-typed-appointment-draft/quickstart.md`
- [X] T069 Run UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB048` and record result in `specs/FB-048-typed-appointment-draft/quickstart.md`
- [X] T070 If compose was started only for UI tests, stop it with `docker compose -f Util/docker-compose.yml down` and record result in `specs/FB-048-typed-appointment-draft/quickstart.md`
- [X] T071 Verify all Playwright tests launch through `Portal.UiTests/UiBrowserLauncher.cs` and no feature-specific direct Chromium launch exists in `Portal.UiTests/FB-048-typed-appointment-draft.cs`
- [X] T072 Review Database schema compare/sync plan for remote target DB and document expected `ChatSessionAppointmentDrafts` and `AppointmentDraftFieldDefinitions` diff in `specs/FB-048-typed-appointment-draft/quickstart.md`
- [X] T073 If full calendar cleanup is used, document explicit owner/operator approval, backup/rollback note and non-calendar data exclusion in `specs/FB-048-typed-appointment-draft/quickstart.md`
- [X] T074 Verify Portal Sessions/export/event-notification collected data still excludes appointment draft metadata by reviewing `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`, `Portal/Services/DialogExport/DialogExportQueryService.cs` and `Portal/Services/EventNotifications/EventPayloadBuilder.cs`
- [X] T075 Verify existing regression tests for `FB047|FIX038|FIX039|FIX040|FIX041|FIX042` remain compatible with typed draft changes and record result in `specs/FB-048-typed-appointment-draft/quickstart.md`
- [X] T076 After successful checks, update only `FB-048` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`

---

## Dependencies and implementation

1. **Phase 1 Setup**: no dependencies.
2. **Phase 2 Foundational**: depends on Phase 1 and blocks all user stories.
3. **US1 Draft extraction**: depends on Phase 2 and should be completed before US2/US3 because coordinator and corrections need draft service.
4. **US2 Coordinator validation**: depends on Phase 2 and US1 draft model/service/catalog contracts; can start tests after Phase 2, implementation after US1 service contracts stabilize.
5. **US3 Corrections/suggested slots**: depends on US1 merge policy and US2 coordinator draft input; tests can be authored in parallel once contracts exist.
6. **Final Phase**: after selected story scope is implemented.

## Parallel Execution Examples

### US1

- T019, T020, T021, T022 and T023 can be authored in parallel after T006-T018.
- T024 and T025 can proceed in parallel; T026 depends on T025; T027 depends on T024-T026.

### US2

- T033-T038 can be authored in parallel after T006-T018.
- T039 and T046 can proceed in parallel; T040-T045 should be coordinated because they touch `CalendarAppointmentCoordinator.cs`.

### US3

- T049-T054 can be authored in parallel after foundational DTOs exist.
- T055 and T056 both touch `AppointmentDraftMergePolicy.cs` and should be sequential; T057-T059 touch separate concerns and can proceed after US2 coordinator draft input is stable.

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Complete US1 to establish typed draft extraction and clean JSON separation.
3. Stop and run US1 backend tests before coordinator refactor.

### Incremental delivery

1. Add US2 deterministic coordinator validation and run backend tests for booking/rejection/status lifecycle and field-definition required fields.
2. Add US3 correction/suggested-slot regressions, prompt-guard tests and ChatWebApp UI test.
3. Run final backend/UI/build/Database checks.
4. Close `FB-048` in `docs/Feature-Backlog.md` only after successful checks.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add new Portal UI pages, navigation, UI frameworks, icon packs or frontend build pipeline.
- Do not introduce microservices, queues, external workflow engines or external calendar providers.
- Do not log raw transcript, phone, email, names, event notes, extra field values or provider raw JSON.
- `notes` remains optional event-summary content and is not a required-field candidate by default.
- Runtime debug panel is not used for FB-048.
- Full calendar cleanup is allowed by clarification but must be explicitly documented and approved before remote execution.
