# Tasks: Removing advanced scripts

**Input**: design documents from `specs/FB-028-remove-advanced-scenarios/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`

**Tests**: The feature removes UI/runtime/schema behavior and affects data access, so tests are mandatory. Pre-change UI baselinealready added and passed to production changes; post-change tasks update the same feature-specific suite and backend/schematests.

**Observability**: Tasks include Serilog/error handling and no raw transcript, full business JSON, contact details, provider secrets, password values/hashes and PII-heavy extracted log data.

**Organization: Tasks are grouped by user story so that each story can be implemented and verified independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`, `US4`).
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Set baseline and scope before changing the production code.

- [X] T001 Check the active feature path in `.specify/feature.json` indicates `specs/FB-028-remove-advanced-scenarios`
- [X] T002 Check the agreed owner solution for Advanced tab, schema removal and UI baseline in `specs/FB-028-remove-advanced-scenarios/spec.md`
- [X] T003 Check Constitution Check and destructive DB decision in `specs/FB-028-remove-advanced-scenarios/plan.md`
- [X] T004 Check pre-change UI baseline evidence 7/7 in ZZXPH0Z
- [X] T005 Check Database expected destructive diff checklist in ZZXPH0Z
- [X] T006 [P] Lock the current advanced reference inventory with the command `rg -n' Advanced FeaturesEnabled|RequiredFields|ConditionalBranch|ChatSessionFieldValue Portal Portal.Tests Portal.UiTests Database

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Prepare a test and compile-safe framework that blocks all user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T007 Update post-change assertions in `Portal.UiTests/FB-028-remove-advanced-scenarios.cs`: Advanced tab/controls absent, simple save still works, sessions without current business JSON display `Unknown`
- [X] T008 Update legacy seeding in `Portal.UiTests/FB-028-remove-advanced-scenarios.cs` so that tests do not depend on removed EF advanced entities after schema/model removal
- [X] T009 Verify that `Portal.UiTests/FB-028-remove-advanced-scenarios.cs` only launches the browser through `Portal.UiTests/UiBrowserLauncher.cs`
- [X] T010 [P] Update or delete obsolete advanced UI coverage in ZZXPH0Z
- [X] T011 [P] Update or remove obsolete mode-aware advanced UI coverage in ZZXPH0Z
- [X] T012 [P] Update or remove advanced seeding/cleanup in ZZXPH0Z
- [X] T013 [P] Update or remove advanced diagnostics seeding in `Portal.UiTests/ChatWebAppDiagnosticsTests.cs`
- [X] T014 [P] Update shared UI cleanup that deletes field values in `Portal.UiTests/FB-010-session-dashboard.cs`
- [X] T015 Backend test rewrite list in `Portal.Tests/ChatAi/` for simple-only collection, completion and prompt builder behavior
- [X] T016 Schedule backend test rewrite list in `Portal.Tests/ChatSessions/` for dashboard simple business JSON and `Unknown` state
- [X] T017 Schedule backend test rewrite list in `Portal.Tests/Chats/` for template validation/authorization without required fields or branch actions
- [X] T018 No EF migrations workflow is introduced; schema source remains `Database/Database.sqlproj`

**Checkpoint**: post-change tests and cleanup plan are ready; production code removal can start.

---

## Phase 3: User Story 4 - Pre-change simple UI regression baseline (Priority: P0)

**Goal**: Prior to production changes, there is an agreed and passed UI safety net for simple chats with LLM prompt.

**Independent Test**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB028_RemoveAdvancedScenarios"` passed before production changes.

### Tests / Verification for User Story 4

- [X] T019 [US4] Check that the agreed 7-test baseline list is saved in `specs/FB-028-remove-advanced-scenarios/spec.md`
- [X] T020 [US4] Check that feature-specific baseline class exists in `Portal.UiTests/FB-028-remove-advanced-scenarios.cs`
- [X] T021 [US4] Check that baseline run result `Passed: 7, Failed: 0, Skipped: 0` is saved in `specs/FB-028-remove-advanced-scenarios/spec.md`
- [X] T022 [US4] Check compile-only guard for UI tests with filter `FullyQualifiedName~FB028_RemoveAdvancedScenarios&FullyQualifiedName~__compile_only__` without changing files

**Checkpoint: US4 is closed as a prerequisite; further production changes are permitted.

---

## Phase 4: User Story 1 - Configure chat only with simple prompt (Priority: P1)

**Goal**: authenticated owner creates/edits templates with Template and Links surfaces only; no advanced mode, required fields or conditional branches.

**Independent Test**: open `/Chats/Create` and `/Chats/Edit/{id}`, save a simple prompt template, confirm no Advanced controls/routes are usable and stale tab references land on supported editor surface.

### Tests / Verification for User Story 1

- [X] T023 [P] [US1] Rewrite template validation tests to simple-only model in `Portal.Tests/Chats/ChatTemplateValidationTests.cs`
- [X] T024 [P] [US1] Rewrite template authorization tests to remove branch action and required-field expectations in `Portal.Tests/Chats/ChatTemplateAuthorizationTests.cs`
- [X] T025 [P] [US1] Rewrite schema assertions for removed required-field table/advanced column in `Portal.Tests/Chats/ChatTemplateSchemaTests.cs`
- [X] T026 [US1] Update UI assertions for create/edit simple template and removed Advanced tab in `Portal.UiTests/FB-028-remove-advanced-scenarios.cs`

### Implementation for User Story 1

- [X] T027 [US1] Remove `AdvancedFeaturesEnabled`, `RequiredFields`, branch rule binding and validation from `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T028 [US1] Remove advanced EF properties/enums/navigation from `Portal/Models/Chats/ChatTemplateModels.cs`
- [X] T029 [US1] Simplify create/edit/save/index paths and remove branch actions/injection in `Portal/Controllers/ChatsController.cs`
- [X] T030 [US1] Remove Advanced tab link and normalize stale selected tab to Template in `Portal/Views/Chats/_EditorTabs.cshtml`
- [X] T031 [US1] Delete Advanced partial from `Portal/Views/Chats/_AdvancedTab.cshtml`
- [X] T032 [US1] Delete Branches partial from `Portal/Views/Chats/_BranchesTab.cshtml`
- [X] T033 [US1] Remove advanced/branch client script and stale hash handling from `Portal/Views/Chats/_EditorScripts.cshtml`
- [X] T034 [US1] Remove branch service registration from `Portal/Program.cs`
- [X] T035 [US1] Delete branch rule service from `Portal/Services/Chats/ConditionalBranchRuleService.cs`
- [X] T036 [US1] Remove obsolete branch service tests from `Portal.Tests/Chats/ConditionalBranchRuleServiceTests.cs`

**Checkpoint**: US1 functional independently; template editor is simple-only and saves.

---

## Phase 5: User Story 2 - Simple ChatWebApp continues through LLM prompt (Priority: P1)

**Goal**: public simple chat keeps opening behavior, password gate, transcript reload and LLM-assisted business JSON without strict field values or branch activation.

**Independent Test**: run FB-028 UI filter and focused `Portal.Tests/ChatAi` tests; simple prompt chat persists transcript and current business JSON.

### Tests / Verification for User Story 2

- [X] T037 [P] [US2] Rewrite simple-mode orchestration tests to assert no advanced field value dependency in `Portal.Tests/ChatAi/ChatOrchestrationSimpleModeTests.cs`
- [X] T038 [P] [US2] Remove advanced-mode orchestration tests from `Portal.Tests/ChatAi/ChatOrchestrationAdvancedModeTests.cs`
- [X] T039 [P] [US2] Rewrite structured collection tests to simple-only service behavior in `Portal.Tests/ChatAi/StructuredDataCollectionServiceTests.cs`
- [X] T040 [P] [US2] Rewrite completion detection tests to simple structured state only in `Portal.Tests/ChatAi/CompletionDetectionTests.cs`
- [X] T041 [P] [US2] Rewrite prompt builder tests to remove required-field prompt content in `Portal.Tests/ChatAi/ChatPromptBuilderTests.cs`
- [X] T042 [P] [US2] Remove strict field extraction/validation/retry tests from `Portal.Tests/ChatAi/FieldExtractionServiceTests.cs`
- [X] T043 [P] [US2] Remove strict validation/retry tests from `Portal.Tests/ChatAi/FieldValidationServiceTests.cs`
- [X] T044 [P] [US2] Remove criticality retry tests from `Portal.Tests/ChatAi/CriticalityRetryServiceTests.cs`
- [X] T045 [P] [US2] Remove strict field value tests from `Portal.Tests/ChatAi/ChatSessionFieldValueTests.cs`
- [X] T046 [P] [US2] Remove conditional branch runtime tests from `Portal.Tests/ChatAi/ConditionalBranchRuntimeTests.cs`

### Implementation for User Story 2

- [X] T047 [US2] Remove `FieldValues` navigation and strict field enums from `Portal/Models/ChatSessions/ChatSessionModels.cs`
- [X] T048 [US2] Remove advanced DbSets/configuration and includes from `Portal/Data/ApplicationDbContext.cs`
- [X] T049 [US2] Simplify orchestration includes and runtime flow to simple-only in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T050 [US2] Simplify `StructuredDataCollectionService` to delegate only to `SimplePromptStructuredDataCollector` in `Portal/Services/ChatAi/StructuredDataCollectionService.cs`
- [X] T051 [US2] Simplify completion readiness to simple structured state only in `Portal/Services/ChatAi/CompletionDetectionService.cs`
- [X] T052 [US2] Remove required-field prompt construction from `Portal/Services/ChatAi/ChatPromptBuilder.cs`
- [X] T053 [US2] Delete strict field state service from `Portal/Services/ChatAi/ChatSessionFieldStateService.cs`
- [X] T054 [US2] Delete strict field extraction service from `Portal/Services/ChatAi/FieldExtractionService.cs`
- [X] T055 [US2] Delete strict field validation service from `Portal/Services/ChatAi/FieldValidationService.cs`
- [X] T056 [US2] Delete criticality retry service from `Portal/Services/ChatAi/CriticalityRetryService.cs`
- [X] T057 [US2] Remove advanced ChatAi service registrations from `Portal/Program.cs`
- [X] T058 [US2] Update Chat AI log event names/usages for simple-only collection without PII in `Portal/Services/ChatAi/ChatAiLogEvents.cs`

**Checkpoint**: US2 functional independently; simple ChatWebApp runtime has no strict fields/branches.

---

## Phase 6: User Story 3 - Advanced runtime no longer influences sessions (Priority: P1)

**Goal**: legacy advanced settings/data cannot create strict field values, activate branches, affect completion, or pollute Portal Sessions collected data.

**Independent Test**: dashboard backend/UI tests show only simple business JSON or `Unknown`; no field-value table/model/runtime references remain.

### Tests / Verification for User Story 3

- [X] T059 [P] [US3] Rewrite dashboard tests to remove advanced field-value fixtures and add `Unknown` state in `Portal.Tests/ChatSessions/ChatSessionDashboardTests.cs`
- [X] T060 [P] [US3] Rewrite structured dashboard tests for simple business JSON and metadata hiding in `Portal.Tests/ChatSessions/ChatSessionDashboardStructuredDataTests.cs`
- [X] T061 [P] [US3] Rewrite session schema tests for removed advanced column/table references in `Portal.Tests/ChatSessions/ChatSessionSchemaTests.cs`
- [X] T062 [P] [US3] Rewrite Chat AI schema tests to assert advanced SQL files/project includes are absent in `Portal.Tests/ChatAi/ChatAiSchemaTests.cs`
- [X] T063 [P] [US3] Update link/session test data that seeds field values in `Portal.Tests/ChatLinks/ChatLinkTestData.cs`
- [X] T064 [P] [US3] Update link authorization cleanup assertions that expect field values in `Portal.Tests/ChatLinks/ChatLinkAuthorizationTests.cs`
- [X] T065 [US3] Update FB-028 UI tests to cover Portal Sessions list/detail `Unknown` in `Portal.UiTests/FB-028-remove-advanced-scenarios.cs`

### Implementation for User Story 3

- [X] T066 [US3] Simplify collected-field mapping/progress to simple business JSON or `Unknown` in `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`
- [X] T067 [US3] Update dashboard contracts for `Unknown` progress payload in `Portal/Services/ChatSessions/ChatSessionDashboardContracts.cs`
- [X] T068 [US3] Update dashboard view models to remove advanced progress assumptions in `Portal/Models/ChatSessions/ChatSessionDashboardViewModels.cs`
- [X] T069 [US3] Update realtime/session contracts for `collectedFieldsProgressKnown=false` and `Unknown` in `Portal/Models/ChatSessions/ChatSessionContracts.cs`
- [X] T070 [US3] Update sessions list rendering to show `Unknown` without internal metadata in `Portal/Views/ChatSessions/Index.cshtml`
- [X] T071 [US3] Update session detail collected fields panel to show `Unknown` for missing/pending/failed/unparseable simple state in `Portal/Views/ChatSessions/Details.cshtml`
- [X] T072 [US3] Ensure realtime updates preserve `Unknown` semantics in `Portal/Services/ChatSessions/ChatSessionRealtimeEventService.cs`

**Checkpoint**: US3 functional independently; Portal Sessions ignores advanced data and displays simple data or `Unknown`.

---

## Phase 7: Database Schema Removal

**Purpose**: destructive schema cleanup approved by owner, synchronized with EF model removal.

- [X] T073 Delete advanced table file `Database/dbo/Tables/ChatTemplateRequiredFields.sql`
- [X] T074 Delete advanced table file `Database/dbo/Tables/ChatTemplateConditionalBranchRules.sql`
- [X] T075 Delete advanced table file `Database/dbo/Tables/ChatTemplateConditionalBranchRuleFields.sql`
- [X] T076 Delete advanced table file `Database/dbo/Tables/ChatSessionFieldValues.sql`
- [X] T077 Remove `AdvancedFeaturesEnabled` column and default constraint from `Database/dbo/Tables/ChatTemplates.sql`
- [X] T078 Remove deleted table `<Build Include=...>` entries from `Database/Database.sqlproj`
- [X] T079 Verify `Database/Database.sqlproj` still includes retained simple tables `ChatSessionStructuredDataStates`, `ChatSessionSummaries`, `ChatSessions`, `ChatMessages`, `ChatLinks`, `ChatSessionAttachments`
- [X] T080 Document schema compare/sync review result or blocker in `specs/FB-028-remove-advanced-scenarios/quickstart.md`

**Checkpoint**: Database source of truth matches EF/runtime simple-only model.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose: Final check, cleanup and regression run.

- [X] T081 [P] Remove advanced references from retained source comments/copy where obsolete in `Portal/`
- [X] T082 [P] Remove advanced references from retained tests/fixtures where obsolete in `Portal.Tests/`
- [X] T083 [P] Remove advanced references from retained UI tests/fixtures where obsolete in `Portal.UiTests/`
- [X] T084 Run `rg -n "AdvancedFeaturesEnabled|ChatTemplateRequiredField|ChatTemplateConditionalBranchRule|ChatSessionFieldValue|FieldExtractionService|FieldValidationService|CriticalityRetryService|ChatSessionFieldStateService|ConditionalBranchRuleService" Portal Portal.Tests Portal.UiTests Database` and resolve unexpected production references
- [X] T085 Run `rg -n "Chromium\\.LaunchAsync" Portal.UiTests` and verify only `Portal.UiTests/UiBrowserLauncher.cs` launches browser
- [X] T086 Run `dotnet build Portal.sln` or record SSDT/Database blocker and run `dotnet build Portal/Portal.csproj`, `dotnet build ChatWebApp/ChatWebApp.csproj`, `dotnet build Portal.Tests/Portal.Tests.csproj`, `dotnet build Portal.UiTests/Portal.UiTests.csproj`
- [X] T087 Run focused backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatAi|FullyQualifiedName~ChatSessions|FullyQualifiedName~Chats"`
- [X] T088 Run schema/backend guard tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Schema|FullyQualifiedName~NoEfMigrations"`
- [X] T089 Check `http://localhost:64921/Chats`; if unavailable start `docker compose -f Util/docker-compose.yml up --build -d` and wait for `/Chats`
- [X] T090 Run post-change UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB028_RemoveAdvancedScenarios"`
- [X] T091 If compose was started only for tests, stop it with `docker compose -f Util/docker-compose.yml down`
- [X] T092 Verify UI manually or with screenshots for desktop/mobile no overlap/no horizontal overflow in ChatWebApp and Portal Sessions without changing files
- [X] T093 Verify Portal UI conventions for remaining tabs, notifications and absence of new confirmation dialog needs using `docs/Portal-UI-Conventions.md`
- [X] T094 Verify no new env/config keys were added and `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example` remain unchanged unless a documented blocker exists
- [X] T095 Verify observability: important simple collection/error events are diagnosable and logs avoid raw transcript, full JSON, contact details, provider secrets and password values
- [X] T096 Update actual verification commands/results in `specs/FB-028-remove-advanced-scenarios/quickstart.md`
- [X] T097 Update final implementation notes and any deviations in `specs/FB-028-remove-advanced-scenarios/plan.md`
- [X] T098 Verify remaining template POST actions preserve authenticated owner validation, antiforgery validation and safe redirect/result patterns in `Portal/Controllers/ChatsController.cs` and `Portal.Tests/Chats/ChatTemplateAuthorizationTests.cs`
- [X] T099 Verify FB-028/simple UI coverage preserves password gate, open-count/one-time link behavior where applicable and attachments-safe transcript rendering in `Portal.UiTests/FB-028-remove-advanced-scenarios.cs`

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: depends on Setup and blocks production changes.
- **US4 (Phase 3)**: should already be verified before production changes; keep as audit gate.
- **US1 (Phase 4)**: depends on Foundation; can be implemented before US2/US3 as MVP editor removal.
- **US2 (Phase 5)**: depends on Foundation and should follow US1 model/controller cleanup where shared model changes overlap.
- **US3 (Phase 6)**: depends on Foundation and can run after US2 model cleanup; dashboard changes depend on removed `FieldValues`.
- **Database Schema Removal (Phase 7)**: depends on US1/US2/US3 model/runtime references being removed.
- **Final Phase**: after selected scope, but full FB-028 requires all phases.

## Parallel Execution Examples

### US1

- T023, T024, T025 can be worked in parallel because they target different test files.
- T030, T031, T032, T033 can be worked in parallel after T029 shapes the remaining editor contract.

### US2

- T037 through T046 are parallelizable test rewrites/removals by file.
- T053 through T056 are parallelizable deletions after T049 through T052 remove callers.

### US3

- T059 through T064 are parallelizable test rewrites by area.
- T066 through T072 are sequential enough to keep query contracts, view models and UI rendering aligned.

### Final

- T081, T082, T083 can run in parallel before the global `rg` check T084.

## Implementation Strategy

### MVP First

1. Complete Phase 1 and Phase 2.
2. Verify Phase 3 audit gate for pre-change baseline.
3. Complete Phase 4 / US1 so the editor is simple-only.
4. Run US1 tests and a minimal create/edit smoke check.

### Incremental Delivery

1. Remove editor surface and branch actions first.
2. Remove runtime strict collection services and simple-only orchestration.
3. Simplify Portal Sessions display to simple JSON or `Unknown`.
4. Remove Database advanced schema objects only after C# and tests no longer reference them.
5. Run backend, schema and UI regression filters.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack or frontend build pipeline.
- Do not add new visible extraction prompt textarea or navigation item.
- For UI tests, use only `Portal.UiTests/UiBrowserLauncher.cs`.
- Database project remains source of truth; schema compare/sync must show only approved advanced object removals.
- Existing simple prompt sections `Dialog instructions` and `Extraction rules` remain supported.
