# Tasks: Incremental collection of structured data

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
**Input**: design documents from `specs/FB-027-incremental-structured-data/`  
**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/structured-data-collection-contract.md](./contracts/structured-data-collection-contract.md), [contracts/portal-collected-fields-contract.md](./contracts/portal-collected-fields-contract.md), [quickstart.md](./quickstart.md)

**Tests**: Ficha changes schema, EF data access, AI runtime branching, provider output validation, prompt construction andPortal Sessions UI mapping, so backend tests in `Portal.Tests` and feature-specific Playwright UI tests are required.`Portal.UiTests/FB-027-incremental-structured-data.cs`.

**Observability**: Ficha requires Serilog events for structured collection requested/completed/failed, invalid JSON/envelope failure, fields/missingcounts, prompt context preparation and check the absence of raw transcript/full business JSON/contact details/secrets/provider keys in the logs.

**Organization: Tasks are grouped by user story and dependency order so that each slice is verifiable independently after the common foundation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`,...)
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose: Confirm the context and prepare a feature-specific test surface without changing behavior.

- [X] T001 Check that the active feature path points to `specs/FB-027-incremental-structured-data` in `.specify/feature.json`
- [X] T002 Check the agreed clarifying decisions of FB-027 in `specs/FB-027-incremental-structured-data/spec.md`
- [X] T003 Check Constitution Check and structure decision for FB-027 in `specs/FB-027-incremental-structured-data/plan.md`
- [X] T004 [P] Create feature-specific backend test skeleton for collection runtime in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`
- [X] T005 [P] Create feature-specific backend test skeleton for dashboard mapping in `Portal.Tests/ChatSessions/ChatSessionDashboardStructuredDataTests.cs`
- [X] T006 [P] Create feature-specific Playwright UI test skeleton in `Portal.UiTests/FB-027-incremental-structured-data.cs` using `Portal.UiTests/UiBrowserLauncher.cs`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: a common schema/model/service database, without which it is impossible to correctly implement user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T007 Create a `dbo.ChatSessionStructuredDataStates` table from FK to `ChatSessions`, status constraints, no `nextQuestion`, timestamps and unique session index in `Database/dbo/Tables/ChatSessionStructuredDataStates.sql`
- [X] T008 Insert `dbo\Tables\ChatSessionStructuredDataStates.sql` in the Database project item list in `Database/Database.sqlproj`
- [X] T009 [P] Add schema text tests for `ChatSessionStructuredDataStates`, FK, unique session index, status check and no `nextQuestion` in `Portal.Tests/ChatAi/ChatAiSchemaTests.cs`
- [X] T010 Add enum `ChatSessionStructuredDataStateStatus` and entity `ChatSessionStructuredDataState` to `Portal/Models/ChatSessions/ChatSessionModels.cs`
- [X] T011 Update `ChatSession` navigation property for `StructuredDataState` in `Portal/Models/ChatSessions/ChatSessionModels.cs`
- [X] T012 Update EF mapping, relationship, indexes and DbSet for `ChatSessionStructuredDataState` in `Portal/Data/ApplicationDbContext.cs`
- [X] T013 [P] Create collection of DTOs/status contracts in `Portal/Services/ChatAi/StructuredDataCollectionResult.cs`
- [X] T014 Create interface/shell `IStructuredDataCollectionService` and coordinator class in `Portal/Services/ChatAi/StructuredDataCollectionService.cs`
- [X] T015 [P] Create a simple-mode prompt builder shell for internal envelope in `Portal/Services/ChatAi/StructuredDataCollectionPromptBuilder.cs`
- [X] T016 [P] Create a simple-mode collector shell in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`
- [X] T017 Update DI registrations for structured collection services in ZZXPH0Z
- [X] T018 Serilog event constants for structured collection lifecycle in `Portal/Services/ChatAi/ChatAiLogEvents.cs`
- [X] T019 Check the absence of new secret/bootstrap variables and fix no-op `.env.example` decision in `specs/FB-027-incremental-structured-data/quickstart.md`

**Checkpoint**: Database/EF/service foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Simple mode saves business JSON after each message (Priority: P1)

**Goal**: simple-mode chat updates current business JSON immediately after each client message and before completion/final summary.

**Independent Test**: create simple template with `{ "firstName": null, "lastName": null }`, send "My name is John Smith", check persisted current state before completion and before `GenerateSummaryAsync`.

### Tests / Verification for User Story 1

- [X] T020 [P] [US1] Add backend tests for successful simple per-message state insert/update in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`
- [X] T021 [P] [US1] Add backend tests for partial simple data keeping unknown scalar fields null
- [X] T022 [P] [US1] Add backend tests that `GenerateSummaryAsync` is not required for per-step collection in `Portal.Tests/ChatAi/ChatOrchestrationSimpleModeTests.cs`
- [X] T023 [US1] Add integration-style orchestration test that collection runs before assistant prompt in `Portal.Tests/ChatAi/ChatOrchestrationSimpleModeTests.cs`

### Implementation for User Story 1

- [X] T024 Implement internal envelope request creation using transcript, extraction rules and previous business JSON
- [X] T025 [US1] Implement simple collector provider call and JSON parsing in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`
- [X] T026 [US1] Implement simple current state upsert and merge preservation rules in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`
- [X] T027 [US1] Implement coordinator mode selection for simple mode in `Portal/Services/ChatAi/StructuredDataCollectionService.cs`
- [X] T028 [US1] Load `StructuredDataState` with session in orchestration query in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T029 [US1] Invoke structured collection after client message is persisted/saved and before AI run/prompt build in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T030 [US1] Ensure simple mode does not create fake `ChatSessionFieldValues` in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T031 [US1] Add Serilog events for simple collection requested/completed with counts only in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`
- [X] T092 [US1] Update default simple-mode prompt and tests so `Portal/Services/Chats/ChatTemplateDefaults.cs` and `Portal.Tests/Chats/ChatTemplateDefaultsTests.cs` include recommended clean `Extraction rules` JSON shape without internal runtime fields

**Checkpoint**: US1 functional: simple current business JSON updates per client message independently of final summary.

---

## Phase 4: User Story 2 - Advanced mode updates strict required fields (Priority: P1)

**Goal**: advanced-mode sessions continue to update validated `ChatSessionFieldValues` through strict required-field logic under the unified collection entrypoint.

**Independent Test**: advanced template with `first_name`/`last_name`, send "John Smith", verify accepted values in `ChatSessionFieldValues` only after backend validation.

### Tests / Verification for User Story 2

- [X] T032 [P] [US2] Add backend tests for unified collection entrypoint selecting advanced mode in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`
- [X] T033 [P] [US2] Add backend tests for advanced validated field update and invalid candidate rejection in `Portal.Tests/ChatAi/ChatOrchestrationAdvancedModeTests.cs`
- [X] T034 [P] [US2] Add backend tests that conflicting prompt extraction rules do not override advanced required fields in `Portal.Tests/ChatAi/ChatOrchestrationAdvancedModeTests.cs`

### Implementation for User Story 2

- [X] T035 [US2] Implement advanced branch in `StructuredDataCollectionService` using existing `ChatSessionFieldStateService` and `CompletionDetectionService` in `Portal/Services/ChatAi/StructuredDataCollectionService.cs`
- [X] T036 [US2] Move or wrap existing advanced `EnsureFieldValues`, `UpdateFromClientMessage`, and branch applicability calls from orchestration into the collection entrypoint in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T037 [US2] Preserve accepted advanced field states in stream accepted event in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T038 [US2] Ensure advanced mode does not write `ChatSessionStructuredDataState` rows in `Portal/Services/ChatAi/StructuredDataCollectionService.cs`
- [X] T039 [US2] Add Serilog event for advanced collection mode selected and updated field count in `Portal/Services/ChatAi/StructuredDataCollectionService.cs`

**Checkpoint**: US2 functionality: advanced strict fields still work through unified collection without weakening validation.

---

## Phase 5: User Story 3 - Business JSON is not contaminated with runtime metadata (Priority: P1)

**Goal**: persisted/displayed user business JSON contains only business data, while minimal metadata is stored separately and `nextQuestion` remains transient.

**Independent Test**: simulate envelope with `businessData`, `missingFields`, `nextQuestion`, `isComplete`; verify persisted `BusinessDataJson` excludes metadata, metadata columns are populated, and no `nextQuestion` is persisted.

### Tests / Verification for User Story 3

- [X] T040 [P] [US3] Backend tests for top-level metadata persisted separately from `BusinessDataJson` in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`
- [X] T041 [P] [US3] Backend tests proving `nextQuestion` is transient and not persisted in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`
- [X] T042 [P] [US3] Add backend tests that `isComplete` does not automatically complete session in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`
- [X] T043 [P] [US3] Add logging redaction tests for no raw transcript/full business JSON/contact data in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`

### Implementation for User Story 3

- [X] T044 [US3] Implement top-level envelope validation and metadata separation in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`
- [X] T045 [US3] Persist `MissingFieldsJson`, `IsComplete`, status/error/timestamps without persisted `nextQuestion` in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`
- [X] T046 [US3] Ensure `ChatSessionStatus`, `CompletedUtc`, and `CompletionReason` are not changed by `IsComplete` in `Portal/Services/ChatAi/StructuredDataCollectionService.cs`
- [X] T047 [US3] Update structured collection logging to use ids/counts/categories only in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`
- [X] T048 [US3] Document deferred service-field contamination behavior in implementation notes in `specs/FB-027-incremental-structured-data/quickstart.md`

**Checkpoint: US3 is functional: business JSON is clean, metadata is separate, and completion semantics remain unchanged.

---

## Phase 6: User Story 4 - Current state affects the next assistant response (Priority: P2)

**Goal**: assistant prompt includes current structured state and missing metadata so the AI can ask the next focused question without repeating already collected values.

**Independent Test**: collect `firstName = John` while `lastName` is missing, inspect built prompt/request, verify current state and missing metadata are present without logging full JSON.

### Tests / Verification for User Story 4

- [X] T049 [P] [US4] Add prompt builder tests for simple current state included in request in `Portal.Tests/ChatAi/ChatPromptBuilderTests.cs`
- [X] T050 [P] [US4] Quick builder tests for missing metadata included without full JSON logging expectations in `Portal.Tests/ChatAi/ChatPromptBuilderTests.cs`
- [X] T051 [US4] Add orchestration test that updated state from current client message reaches next assistant prompt in `Portal.Tests/ChatAi/ChatOrchestrationSimpleModeTests.cs`

### Implementation for User Story 4

- [X] T052 [US4] Extend `ChatPromptBuilder.Build` to include simple current state context when advanced mode is off in `Portal/Services/ChatAi/ChatPromptBuilder.cs`
- [X] T053 [US4] Ensure prompt context is generated after collection result and before `_liteLlmClient.StreamAsync` in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T054 [US4] Add safe prompt-context-prepared log event without full business JSON in `Portal/Services/ChatAi/ChatPromptBuilder.cs`
- [X] T055 [US4] Keep advanced field prompt behavior unchanged when `AdvancedFeaturesEnabled` is true in `Portal/Services/ChatAi/ChatPromptBuilder.cs`

**Checkpoint**: US4 functionality: next assistant prompt uses current structured state without leaking full data into logs.

---

## Phase 7: User Story 5 - Safe failure does not break the dialogue or delete the state (Priority: P2)

**Goal**: invalid provider JSON, provider failure or envelope mismatch preserves transcript and previous current state, logs safe failure, and allows dialog to continue.

**Independent Test**: existing successful state is present, fake provider returns malformed JSON, verify previous state remains and orchestration continues to assistant response.

### Tests / Verification for User Story 5

- [X] T056 [P] [US5] Backend tests for malformed JSON preserving previous state in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`
- [X] T057 [P] [US5] Add backend tests for provider exception preserving saved client message and previous state in `Portal.Tests/ChatAi/ChatOrchestrationSimpleModeTests.cs`
- [X] T058 [P] [US5] Add backend tests for missing top-level `businessData` envelope safe failure in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`
- [X] T059 [P] [US5] Add backend tests for failed latest collection with no previous state safe empty behavior in `Portal.Tests/ChatSessions/ChatSessionDashboardStructuredDataTests.cs`

### Implementation for User Story 5

- [X] T060 [US5] Implement safe failure status/error update while preserving previous `BusinessDataJson` in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`
- [X] T061 [US5] Ensure collection exceptions do not prevent assistant prompt/response flow when client message is accepted in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T062 [US5] Add safe failure logging for invalid JSON/envelope/provider exceptions without raw provider output in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`
- [X] T063 [US5] Ensure dashboard shows previous business data or safe empty state after collection failure in `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`

**Checkpoint**: US5 functionality: collection failures are recoverable and do not erase data.

---

## Phase 8: Portal Sessions UI Integration

**Purpose**: integrate mode-aware collected fields into existing Portal Sessions UI after runtime/data stories.

**UI Story Mapping**:

| Tasks | Primary story | Requirements | Rationale |
|-------|---------------|--------------|-----------|
| T064, T074 | US2 | FR-021 | Advanced sessions must continue rendering validated `ChatSessionFieldValues`. |
| T065, T068-T072, T075, T077 | US1 | FR-021, FR-022 | Simple sessions must render current `BusinessDataJson` and safe progress after per-message collection. |
| T066, T073, T076 | US3 | FR-021, FR-023 | UI must not treat final summary or internal metadata as user business fields. |

- [X] T064 [P] [US2] Add backend dashboard mapping tests for advanced `ChatSessionFieldValues` still rendering in `Portal.Tests/ChatSessions/ChatSessionDashboardStructuredDataTests.cs`
- [X] T065 [P] [US1] Add backend dashboard mapping tests for simple `BusinessDataJson` key/value rendering in `Portal.Tests/ChatSessions/ChatSessionDashboardStructuredDataTests.cs`
- [X] T066 [P] [US3] Backend dashboard tests that `ChatSessionSummaries.SummaryJson` is not used as current fields in `Portal.Tests/ChatSessions/ChatSessionDashboardStructuredDataTests.cs`
- [X] T067 [P] [US1] Backend dashboard tests for unknown/empty progress when simple schema is best-effort without reliable `MissingFieldsJson` in `Portal.Tests/ChatSessions/ChatSessionDashboardStructuredDataTests.cs`
- [X] T068 [US1] Dashboard view models for mode-aware field source and progress label in `Portal/Models/ChatSessions/ChatSessionDashboardViewModels.cs`
- [X] T069 [US1] Update `GetIndexAsync`, `GetDetailAsync`, and `GetOnlineRowAsync` includes/projections for `StructuredDataState` in `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`
- [X] T070 [US1] Implement simple business JSON to collected field rows mapping in `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`
- [X] T071 [US1] Implement conservative simple progress mapping from explicit schema or `MissingFieldsJson` in `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`
- [X] T072 [US1] Update list field progress rendering for unknown/empty simple progress in `Portal/Views/ChatSessions/Index.cshtml`
- [X] T073 [US3] Update details collected fields rendering to hide internal metadata and support simple JSON fields in `Portal/Views/ChatSessions/Details.cshtml`
- [X] T074 [US2] Add Playwright test for advanced collected fields still rendering in `Portal.UiTests/FB-027-incremental-structured-data.cs`
- [X] T075 [US1] Add Playwright test for simple current business JSON rendering in `Portal.UiTests/FB-027-incremental-structured-data.cs`
- [X] T076 [US3] Add Playwright test for no final summary JSON usage and no internal metadata visible in `Portal.UiTests/FB-027-incremental-structured-data.cs`
- [X] T077 [US1] Add Playwright test for best-effort simple unknown/empty progress and desktop/mobile no-overlap in `Portal.UiTests/FB-027-incremental-structured-data.cs`

**Checkpoint**: Portal Sessions UI is mode-aware and covered by backend/UI tests.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final check, diagnostics and no unexpected schema/config/security changes.

- [X] T078 Update `specs/FB-027-incremental-structured-data/quickstart.md` with actual test filters, local blockers and verification results after implementation
- [X] T079 [P] Verify that `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example` and `Util/` env examples do not require changes for FB-027; the task does not change files
- [X] T080 [P] Check no EF migrations directories/files in repository after schema work; task does not change files
- [X] T081 [P] Check no raw transcript, full business JSON, contact details, provider secrets, password values/hashes in changed logging/source files under `Portal/Services/ChatAi/`; task does not change files
- [X] T082 Run `dotnet build Portal.sln`; if SSDT/Database tooling blocks, lock blocker and run fallback project builds listed in `specs/FB-027-incremental-structured-data/quickstart.md`; task does not change files
- [X] T083 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~StructuredDataCollection"|FullyQualifiedName~ChatOrchestration|FullyQualifiedName~ChatPromptBuilder"; task does not change files
- [X] T084 Perform backend dashboard/schema tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatSessionDashboard"|FullyQualifiedName~ChatAiSchema|FullyQualifiedName~ChatSessionSchema"; task does not change files
- [X] T085 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack and wait for `/Chats`; task does not change files
- [X] T086 Run UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_027"`; if the compose stack was run only for the test, stop `docker compose -f Util/docker-compose.yml down`; the task does not change files
- [X] T087 Verify that `Portal.UiTests/FB-027-incremental-structured-data.cs` uses `Portal.UiTests/UiBrowserLauncher.cs` and does not call `playwright.Chromium.LaunchAsync(...)` directly
- [X] T088 Database schema compare/sync plan for remote target DB and confirm diff is additive for `ChatSessionStructuredDataStates`
- [X] T089 UI desktop/mobile, empty state, failed collection state, no overlap and keyboard basics for `Portal/Views/ChatSessions/Index.cshtml` and `Portal/Views/ChatSessions/Details.cshtml`; task does not change files
- [X] T090 Check `docs/Portal-UI-Conventions.md` compliance for notifications and no new tabs/confirmation/navigation in changed Sessions views
- [X] T091 Service-field contamination inside `businessData` remains documented deferred risk and no unrequested strip/reject policy was added in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks all user stories.
- **US1 Simple current JSON (Phase 3)**: varies by Foundation; MVP runtime value.
- **US2 Advanced strict fields (Phase 4)**: depends on Foundation; can proceed after collection coordinator shape is stable.
- **US3 Clean business JSON (Phase 5)**: depends on US1 simple persistence and metadata model.
- **US4 Prompt context (Phase 6)**: depends on US1 current state and should run after prompt builder contract is stable.
- **US5 Safe failure (Phase 7)**: depends on US1 simple collector and can run in parallel with parts of US4 after collector exists.
- **Portal UI Integration (Phase 8)**: depends on Foundation plus US1/US2 data sources; should finalize after US3/US5 states are known.
- **Final Phase**: after selected implementation scope.

## Parallel Execution Examples

### Phase 2 Foundation

```text
T009 schema tests can be drafted while T010-T012 EF model/context work is implemented.
T013 DTOs, T015 prompt builder shell and T016 simple collector shell can proceed in parallel after naming is agreed.
```

### US1

```text
T020 and T021 can run in parallel in the same test file before implementation.
T024 prompt builder and T026 persistence merge rules can proceed in parallel after T013-T016 exist.
```

### US2

```text
T032, T033 and T034 can be drafted in parallel.
T035 collection coordinator advanced branch and T037 accepted event preservation can proceed after T036 moves existing calls.
```

### US3

```text
T040, T041, T042 and T043 are test additions that can be drafted in parallel.
T045 persistence and T046 completion-semantics guard touch different services and can proceed in parallel after T044.
```

### US4

```text
T049 and T050 prompt builder tests can run in parallel.
T052 prompt context and T054 safe logging can proceed in parallel after current state DTOs are stable.
```

### US5

```text
T056, T057, T058 and T059 can be drafted in parallel.
T060 collector failure persistence and T063 dashboard failure display can proceed in parallel after the state model exists.
```

### Portal UI Integration

```text
T064-T067 backend mapping tests can be drafted in parallel.
T072 list view and T073 detail view can proceed in parallel after T068-T071 view model/query mapping is complete.
T074-T077 UI tests can be drafted in parallel once stable test data helpers exist.
```

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1.
4. Validate simple current JSON independently before completing dashboard UI and advanced refinements.

### Incremental Delivery

1. Deliver schema/EF/service foundation.
2. Deliver US1 simple collection and validate no dependency on final summary.
3. Deliver US2 advanced strict compatibility.
4. Deliver US3 metadata separation and completion safety.
5. Deliver US4 prompt context.
6. Deliver US5 safe failures.
7. Deliver Portal Sessions UI integration.
8. Run Final Phase checks.

### Risk Notes

- Do not use EF migrations; schema belongs to `Database`.
- Do not reuse `ChatSessionSummaries.SummaryJson` for current collected fields.
- Do not persist `nextQuestion`.
- Do not auto-complete `ChatSessions` from internal `IsComplete`.
- Do not create `ChatSessionFieldValues` for simple mode.
- Do not add new external APIs, exports, navigation, tabs, modals or visible extraction prompt controls.
- Do not log raw transcript, full business JSON, contact details, provider secrets, password values or hashes.
- Keep service-field contamination inside `businessData` as deferred risk unless owner opens a follow-up/fix.
