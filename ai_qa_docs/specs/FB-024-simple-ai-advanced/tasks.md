# Tasks: Simplified configuration of AI chat and advanced mode

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
**Input**: design documents from `/specs/FB-024-simple-ai-advanced/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/simple-ai-advanced-contract.md, quickstart.md

**Tests**: Ficha changes UI, schema, EF data access, AI runtime branching, prompt parsing and summary persistence.Backend tests in `Portal.Tests` and feature-specific Playwright UI tests in `Portal.UiTests/FB-024-simple-ai-advanced.cs` are required.

**Observability**: Feecha requires Serilog events for prompt fallback, mode selection, summary lifecycle, missing legacy data and checking for the absence of raw transcript/summary/contact data/secrets in logs.

**Organization: Tasks are grouped by user story and dependency order so that each slice is verified independently after foundation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`,...)
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm context and prepare feature-specific test/documentation surface without changing behavior.

- [X] T001 Check that the active feature path points to `specs/FB-024-simple-ai-advanced` in `.specify/feature.json`
- [X] T002 Check the UI/navigation agreed FB-024 solutions in `specs/FB-024-simple-ai-advanced/spec.md`
- [X] T003 Check Constitution Check and source structure for FB-024 in `specs/FB-024-simple-ai-advanced/plan.md`
- [X] T004 [P] Create a placeholder test class for FB-024 UI scenarios in `Portal.UiTests/FB-024-simple-ai-advanced.cs`
- [X] T005 [P] Create a placeholder backend test class for prompt parsing in ZZXPH0Z
- [X] T006 [P] Create a placeholder backend test class for summary/schema behavior in `Portal.Tests/ChatSessions/ChatSessionSummaryTests.cs`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: a common schema/model/service database, without which it is impossible to correctly implement user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T007 Add a `[AdvancedFeaturesEnabled] BIT NOT NULL` column with default constraint to `Database/dbo/Tables/ChatTemplates.sql`
- [X] T008 Create a `dbo.ChatSessionSummaries` table with FK, unique session index, status/error constraints in `Database/dbo/Tables/ChatSessionSummaries.sql`
- [X] T009 Insert `dbo\Tables\ChatSessionSummaries.sql` in the Database project item list in `Database/Database.sqlproj`
- [X] T010 [P] Add schema text tests for `AdvancedFeaturesEnabled` and `ChatSessionSummaries` to `Portal.Tests/ChatSessions/ChatSessionSchemaTests.cs`
- [X] T011 Add `AdvancedFeaturesEnabled` to EF model `ChatTemplate` in `Portal/Models/Chats/ChatTemplateModels.cs`
- [X] T012 Add enum/model `ChatSessionSummaryStatus` and `ChatSessionSummary` to `Portal/Models/ChatSessions/ChatSessionModels.cs`
- [X] T013 Update EF mapping and DbSet for `ChatSessionSummary` in `Portal/Data/ApplicationDbContext.cs`
- [X] T014 Add `AdvancedFeaturesEnabled` and advanced tab state to `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T015 Create a tolerant parser DTO/service `ChatPromptSectionParser` in `Portal/Services/ChatAi/ChatPromptSectionParser.cs`
- [X] T016 Implement default English US-market prompt template constant/helper in `Portal/Services/Chats/ChatTemplateDefaults.cs`
- [X] T017 Register new services for prompt parsing and summary extraction in `Portal/Program.cs`
- [X] T018 Check the absence of new secret/bootstrap variables and fix no-op `.env.example` decision in `specs/FB-024-simple-ai-advanced/quickstart.md`

**Checkpoint**: Database/EF/service foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Set up a simple AI chat via prompt sections (Priority: P1)

**Goal**: New and existing user configures simple chat via one system prompt textarea with `Dialog instructions` and `Extraction rules`, without the required fields/branches.

**Independent Test**: create template, ensure default prompt sections, default advanced off, successful save without required fields/branch rules, fallback parser behavior.

### Tests / Verification for User Story 1

- [X] T019 [P] [US1] Add parser tests for full sections, missing dialog, missing extraction, duplicate marker fallback in `Portal.Tests/ChatAi/ChatPromptSectionParserTests.cs`
- [X] T020 [P] [US1] Add controller/view-model tests for default prompt and advanced default off to `Portal.Tests/Chats/ChatTemplateDefaultsTests.cs`
- [X] T021 [US1] Add Playwright test for Create template default English prompt sections and advanced off in `Portal.UiTests/FB-024-simple-ai-advanced.cs`
- [X] T022 [US1] Add Playwright test to save template without required fields when advanced off in `Portal.UiTests/FB-024-simple-ai-advanced.cs`

### Implementation for User Story 1

- [X] T023 [US1] Use `ChatTemplateDefaults` with GET Create instead of empty prompt in `Portal/Controllers/ChatsController.cs`
- [X] T024 [US1] Save `AdvancedFeaturesEnabled` at Create/Edit template at `Portal/Controllers/ChatsController.cs`
- [X] T025 [US1] Hydrogen `AdvancedFeaturesEnabled` and default prompt in editor model mapping in `Portal/Controllers/ChatsController.cs`
- [X] T026 [US1] Update Template tab to leave prompt-first settings and remove required fields block in `Portal/Views/Chats/_Editor.cshtml`
- [X] T027 [US1] Update editor scripts for tab query value `advanced` and existing tab sync in `Portal/Views/Chats/_EditorScripts.cshtml`
- [X] T028 [US1] UI copy/helper text for English US-market prompt guidance in ZZXPH0Z
- [X] T029 [US1] Serilog event for prompt section fallback without raw prompt body in `Portal/Services/ChatAi/ChatPromptSectionParser.cs`

**Checkpoint**: US1 is functional: simple template can be created through prompt sections without advanced settings.

---

## Phase 4: User Story 2 - Use simple summary extraction instead of strict fields (Priority: P1)

**Goal**: simple-mode chat does not create a strict field values/branches and after completion saves the AI-generated business-facing summary.

**Independent Test**: pass simple chat to completion, check transcript, absence of `ChatSessionFieldValues`, presence of `ChatSessionSummary` completed/failed, missing information behavior.

### Tests / Verification for User Story 2

- [X] T030 [P] [US2] Add backend tests for simple mode no field values/no branch evaluation in ZZXPH0Z
- [X] T031 [P] [US2] Add backend tests for `ChatSessionSummaryService` completed/failed/missing information paths to `Portal.Tests/ChatAi/ChatSessionSummaryServiceTests.cs`
- [X] T032 [P] [US2] Add backend tests for summary logging redaction expectations in `Portal.Tests/ChatAi/ChatSummaryLoggingTests.cs`
- [X] T033 [US2] Add runtime smoke/contract test for simple completion summary persistence in `Portal.Tests/ChatSessions/ChatSessionSummaryTests.cs`

### Implementation for User Story 2

- [X] T034 [ZUS2] Update `ChatPromptBuilder` to use `DialogInstructions` in simple mode and strict field prompt only in advanced mode in `Portal/Services/ChatAi/ChatPromptBuilder.cs`
- [X] T035 [US2] Update `ChatOrchestrationService` to avoid field state and branch applicability services in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T036 [US2] Simple completion path that can trigger summary extraction without strict required fields
- [X] T037 [ZUS2] Create `IChatSessionSummaryService` and `ChatSessionSummaryService` for extraction prompt, persistence and failure handling in `Portal/Services/ChatAi/ChatSessionSummaryService.cs`
- [X] T038 [US2] Integrate summary service after simple-mode completion in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T039 [US2] Create summary extraction request builder with guardrails and structured JSON guidance in `Portal/Services/ChatAi/ChatSessionSummaryPromptBuilder.cs`
- [X] T040 [US2] `ChatSessionService` load paths to tolerate missing summary/field legacy records in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T041 [US2] Add Serilog events for summary requested/completed/failed and no raw transcript/summary logging in `Portal/Services/ChatAi/ChatSessionSummaryService.cs`

**Checkpoint: US2 is functional: simple runtime leads prompt-first chat and persists summary without strict fields.

---

## Phase 5: User Story 3 - Manage strict collection in Advanced tab (Priority: P2)

**Goal**: owner includes `Enable advanced features`, after which the required fields/branch rules become editable and active; when off they are visible read-only/inactive.

**Independent Test**: open editor, see Advanced tab, verify controls disabled when off, enable toggle, add/edit field/rule, verify strict runtime priority over prompt.

### Tests / Verification for User Story 3

- [X] T042 [P] [US3] Add backend tests for advanced off blocking branch rule mutations server-side to `Portal.Tests/Chats/ConditionalBranchRuleServiceTests.cs`
- [X] T043 [P] [US3] Backend tests for advanced on strict priority over conflicting prompt
- [X] T044 [US3] Playwright test for Advanced tab rename and controls disabled when toggle off
- [X] T045 [US3] Playwright test for enabling advanced features and editing required fields/branch rules

### Implementation for User Story 3

- [X] T046 [ZUS3] Rename tab header `Branches` to `Advanced` and pane id/query mapping in `Portal/Views/Chats/_EditorTabs.cshtml`
- [X] T047 [US3] Create `_AdvancedTab.cshtml` combining toggle, required fields editor and branch rules UI in `Portal/Views/Chats/_AdvancedTab.cshtml`
- [X] T048 [US3] Transfer the required field template and list markup from `_Editor.cshtml` to `Portal/Views/Chats/_AdvancedTab.cshtml`
- [X] T049 [US3] Update `_BranchesTab.cshtml` or replace usage partial composition to support disabled/read-only state in `Portal/Views/Chats/_BranchesTab.cshtml`
- [X] T050 [ZUS3] Update `BranchRulesTabViewModel` with `AdvancedFeaturesEnabled` and disabled helper state in `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T051 [US3] `ConditionalBranchRuleService` to reject create/update/activate/delete when advanced off
- [X] T052 [ZUS3] `ChatsController.BranchOperationRedirect` to redirect to `tab=advanced` in `Portal/Controllers/ChatsController.cs`
- [X] T053 [US3] Update required fields POST validation so fields are ignored/preserved appropriately when advanced off in `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T054 [US3] Update advanced mode prompt composition to include strict field prompt and ignore extraction rules for collection
- [X] T055 [US3] Serilog events for advanced enabled/disabled and strict runtime selected in `Portal/Controllers/ChatsController.cs`

**Checkpoint**: US3 functionality: Advanced tab manages strict collection and runtime respects advanced priority.

---

## Phase 6: User Story 4 - Securely open templates after clearing old runtime data (Priority: P3)

**Goal**: After controlled cleanup or missing legacy records Portal/ChatWebApp do not fall, templates/links remain managed, simple runtime starts cleanly.

**Independent Test**: delete/clean old runtime chat/intake records in local/test DB, open `/Chats`, editor, Advanced tab, start new simple session and verify no unhandled exceptions.

### Tests / Verification for User Story 4

- [X] T056 [P] [US4] Backend tests for missing session summary/field values safe handling
- [X] T057 [P] [US4] Add backend tests for template editor hydration with missing branch/field records
- [X] T058 [US4] Playwright test for empty/missing advanced data state after cleanup

### Implementation for User Story 4

- [X] T059 [US4] Add documented local cleanup SQL script for test/dev only to `specs/FB-024-simple-ai-advanced/cleanup-local-runtime-data.sql`
- [X] T060 [US4] Editor hydration to handle missing branch/field related rows without throwing
- [X] T061 [US4] Update branch service list/build paths for missing field references in `Portal/Services/Chats/ConditionalBranchRuleService.cs`
- [X] T062 [US4] ChatWebApp session entry/rendering to tolerate missing old related records in ZZXPH0Z
- [X] T063 [US4] Add missing legacy data log events without PII to `Portal/Services/Chats/ConditionalBranchRuleService.cs`
- [X] T064 [US4] Document cleanup execution and post-cleanup smoke results in `specs/FB-024-simple-ai-advanced/quickstart.md`

**Checkpoint**: US4 functional: cleanup/missing legacy data does not break Portal/ChatWebApp.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final verification, documentation and quality prior to completion.

- [X] T065 Update `specs/FB-024-simple-ai-advanced/quickstart.md` with actual commands, results and local constraints after implementation
- [X] T066 Check no EF migrations directories/files in `Portal/` and repository root; task does not change files
- [X] T067 Check the absence of secrets/connection strings/provider keys/raw transcript dumps in `Portal/`, `ChatWebApp/`, `Database/`, `specs/FB-024-simple-ai-advanced/`; the task does not change files
- [X] T068 Execute `dotnet build Portal.sln`; the task does not change files
- [X] T069 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatTemplate"|FullyQualifiedName~ChatAi|FullyQualifiedName~ChatSession"; task does not change files
- [X] T070 Check readiness `GET http://localhost:64921/Chats`; if necessary, raise stack `docker compose -f Util/docker-compose.yml up --build -d`; task does not change files
- [X] T071 Run UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_024"`; the task does not change files
- [X] T072 If the compose stack was raised only for UI tests, stop it `docker compose -f Util/docker-compose.yml down`; the task does not change files.
- [X] T073 Check visual/UI compliance desktop/mobile, empty state, error state, no overlap and keyboard basics for `Portal/Views/Chats/_EditorTabs.cshtml` and `Portal/Views/Chats/_AdvancedTab.cshtml`; task does not change files
- [X] T074 Check `docs/Portal-UI-Conventions.md` compliance for tabs, notification stack and confirmation dialog in changed chat editor views
- [X] T075 Database schema compare/sync plan for remote target DB and confirm optional cleanup is separate from schema diff
- [X] T076 Observability: required events logged and logs exclude raw transcript, full summary, contact data, secrets and password hashes

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundation; gives prompt-first template creation.
- **US2 (Phase 4)**: depends on Foundation and parser/default decisions from US1; gives simple runtime + summary.
- **US3 (Phase 5)**: depends on the Foundation; can go after US1 UI restructuring; gives Advanced tab strict mode.
- **US4 (Phase 6)**: depends on Foundation and changed runtime/UI paths; checks for cleanup/missing-data resilience.
- **Final Phase**: After the selected user stories

## Parallel Execution Examples

### Phase 2 Foundation

- T010 schema tests can run in parallel with T011/T012 model edits after T007/T008 are drafted.
- T014 view model prep can run in parallel with T015 parser service.
- T016 default prompt helper can run in parallel with T008 summary table.

### US1

- T019 parser tests and T020 default tests can run in parallel.
- T026 view cleanup and T027 editor scripts can run in parallel after T023-T025 model/controller changes.

### US2

- T030 orchestration tests, T031 summary service tests and T032 logging tests can run in parallel.
- T037 summary service and T039 summary prompt builder can run in parallel after T012/T013.

### US3

- T044 and T045 UI tests can be drafted in parallel with T046/T047 view work.
- T051 service guard and T052 redirect naming can run in parallel.

### US4

- T056 and T057 backend tests can run in parallel.
- T060 controller hydration and T061 branch service missing-reference handling can run in parallel.

## Implementation Strategy

### MVP First

1. Complete Phase 1 and Phase 2.
2. Complete US1 to make simple template creation prompt-first.
3. Validate US1 independently with backend/parser tests and UI create/edit smoke.

### Incremental Delivery

1. Add US2 for simple runtime summary extraction.
2. Add US3 for Advanced tab and strict mode priority.
3. Add US4 for cleanup/missing legacy data resilience.
4. Run Final Phase verification.

### Risk Notes

- Do not use EF migrations; schema belongs to `Database`.
- Do not hide destructive cleanup in app startup or schema diff.
- Do not log raw transcript, full summary, contact data, provider secrets, password values or hashes.
- Do not add a second extraction prompt textarea or new navigation item.
- Keep UI copy English for US-market runtime while project specs remain Russian.
