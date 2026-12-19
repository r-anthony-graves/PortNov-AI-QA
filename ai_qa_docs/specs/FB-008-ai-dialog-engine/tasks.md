# Tasks: AI-engine dialogue

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
**Input**: design documents from `/specs/FB-008-ai-dialog-engine/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Mandatory for backend logic AI orchestration, streaming, validation, retry, branch rules, completion and data access. FB-008 UI changes require Playwright UI tests in the feature-specific `Portal.UiTests/FB-008-ai-dialog-engine.cs` file plus manual verification of desktop/mobile/error states.

**Organization: Tasks are grouped by user story so that each story can be implemented and verified independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`,...)
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose: Prepare the FB-008 structure without changing behavior.

- [X] T001 Verify harmonized solutions for Portal branch UI, backend boundary, streaming and LiteLLM target in specs/ZZXPH0ZZ/spec.md
- [X] T002 Check Constitution Check and target directory structure in specs/ZZXPH0ZZ/plan.md
- [X] T003 [P] Create a Portal/Services/ChatAi directory for backend AI orchestration services
- [X] T004 [P] Create a ChatWebApp/Services/ChatAi directory for ChatWebApp orchestration client and stream event models
- [X] T005 [P] Create a Portal.Tests/ChatAi directory for backend AI tests
- [X] T006 [P] Check that raw LiteLLM API key is not written to specs/ZZXPH0ZZ, Portal, ChatWebApp, Database or appsettings files

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: A common data/schema/config/contracts framework that blocks user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T007 Create SQL table Database/dbo/Tables/ChatSessionFieldValues.sql according to specs/ZZXPH0ZZ/data-model.md
- [X] T008 Create SQL table Database/dbo/Tables/ChatSessionAiRuns.sql according to specs/ZZXPH0ZZ/data-model.md
- [X] T009 Create SQL table Database/dbo/Tables/ChatTemplateConditionalBranchRules.sql according to specs/ZZXPH0ZZ/data-model.md
- [X] T010 Create SQL table Database/dbo/Tables/ChatTemplateConditionalBranchRuleFields.sql according to specs/ZZXPH0ZZ/data-model.md
- [X] T011 Update Database/dbo/Tables/ChatSessions.sql to Additive AI state/completion fields
- [X] T012 Update Database/dbo/Tables/ChatMessages.sql for assistant/stream finalization fields if they are not available
- [X] T013 Update Database/dbo/Tables/ProviderSettings.sql or Database/dbo/Tables/RuntimeSettings.sql for DB-backed LiteLLM base URL/model/streaming settings without API key
- [X] T014 [P] Add schema tests for FB-008 tables/settings in Portal.Tests/ChatAi/ChatAiSchemaTests.cs
- [X] T015 Add EF models for AI session state, field values, AI runs and branch rules in Portal/Models/ChatSessions/ChatSessionModels.cs and Portal/Models/Chats/ChatTemplateModels.cs
- [X] T016 Update Portal/Data/ApplicationDbContext.cs with DbSet and model configuration for FB-008 entities
- [X] T017 [P] Add shared orchestration DTOs and stream event contracts in Portal/Models/ChatSessions/ChatSessionContracts.cs
- [X] T018 Add LiteLLM provider settings model or resolver contracts in Portal/Services/ChatAi/LiteLlmProviderSettings.cs
- [X] T019 [P] Add baseline fake streaming provider for tests in ZZXPH0Z
- [X] T020 Serilog event names and safe logging helpers for AI stream/provider events in Portal/Services/ChatAi/ChatAiLogEvents.cs
- [X] T021 Check no EF migrations directories by Get-ChildItem -Recurse -Directory -Filter Migrations without changing files

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - AI dialogs and saves answers (Priority: P1)

**Goal**: The end client sends a message, receives a streamed AI reply until the full response, and the finalized transcript is saved correctly.

**Independent Test**: Open active link, send a message, see streamed tokens, receive final assistant message after completion, refresh preserves transcript.

### Tests / Verification for User Story 1

- [X] T022 [P] [US1] Backend tests for streaming token relay and final completion in Portal.Tests/ChatAi/ChatOrchestrationStreamingTests.cs
- [X] T023 [P] [US1] Add backend tests for interrupted stream not finalizing assistant message in Portal.Tests/ChatAi/ChatOrchestrationInterruptionTests.cs
- [X] T024 [P] [US1] Backend tests for no direct LiteLLM calls from ChatWebApp boundary in Portal.Tests/ChatAi/ChatOrchestrationBoundaryTests.cs
- [X] T025 [P] [US1] Add integration test skeleton for litellm.corp.ltaresearch.com llama3 when local API key exists in Portal.Tests/ChatAi/LiteLlmIntegrationTests.cs
- [X] T026 [P] [US1] Update Playwright tests for ChatWebApp pending/streaming/finalized/error states in Portal.UiTests/ZZXPH0ZZ.cs

### Implementation for User Story 1

- [X] T027 [US1] LiteLLM streaming client interface in Portal/Services/ChatAi/ILiteLlmStreamingClient.cs
- [X] T028 [US1] LiteLLM streaming client without storing API key in Portal/Services/ChatAi/LiteLlmStreamingClient.cs
- [X] T029 AI prompt/context builder with secret and private-data guardrails in Portal/Services/ChatAi/ChatPromptBuilder.cs
- [X] T030 ChatOrchestrationService for accepted message, AI run lifecycle, stream relay and final message persistence in Portal/Services/ChatAi/ChatOrchestrationService.cs
- [X] T031 Implement Portal-hosted streaming endpoint in Portal/Controllers/ChatOrchestrationController.cs
- [X] T032 [US1] ChatWebApp stream event models in ChatWebApp/Services/ChatAi/ChatStreamEventModels.cs
- [X] T033 [US1] ChatWebApp orchestration client that calls Portal endpoint only in ChatWebApp/Services/ChatAi/ChatOrchestrationClient.cs
- [X] T034 [US1] ChatWebApp/Pages/Link.cshtml.cs to submit messages through streaming orchestration client
- [X] T035 [US1] ChatWebApp/Pages/Link.cshtml to render pending, streaming, finalized and interrupted assistant states
- [X] T036 [US1] ChatWebApp/wwwroot/css/chat.css for streaming assistant bubble and interrupted/error states without mobile overlap
- [X] T037 [US1] Add safe Serilog logging for stream started, stream completed, stream interrupted and provider failures in Portal/Services/ChatAi/ChatOrchestrationService.cs

Checkpoint: User Story 1 is functional and verifiable independently.

---

## Phase 4: User Story 2 - Gathering and Validation of Required Fields (Priority: P1)

**Goal**: AI-assisted extraction updates server-owned field state, and validators confirm collected/invalid/skipped states.

**Independent Test**: template with email, US phone and numeric fields accepts valid values, rejects invalid values with guidance, and persists field states.

### Tests / Verification for User Story 2

- [X] T038 [P] [US2] Tests for field value persistence and state transitions in Portal.Tests/ChatAi/ChatSessionFieldValueTests.cs
- [X] T039 [P] [US2] Add tests for validators email, US phone, date, number, integer, boolean and regex in Portal.Tests/ChatAi/FieldValidationServiceTests.cs
- [X] T040 [P] [US2] Tests for AI response parsing and safe extraction candidates in Portal.Tests/ChatAi/FieldExtractionServiceTests.cs
- [X] T041 [P] [US2] Playwright ChatWebApp validation guidance test in Portal.UiTests/ZZXPH0ZZ.cs

### Implementation for User Story 2

- [X] T042 [US2] Implementation of field validation service in Portal/Services/ChatAi/FieldValidationService.cs
- [X] T043 [US2] Implementation of field extraction service in Portal/Services/ChatAi/FieldExtractionService.cs
- [X] T044 [US2] Implementation of field state update service in Portal/Services/ChatAi/ChatSessionFieldStateService.cs
- [X] T045 [US2] Integrate extraction and validation into Portal/Services/ChatAi/ChatOrchestrationService.cs after finalized AI response
- [X] T046 [US2] Portal/Models/ChatSessions/ChatSessionContracts.cs with safe field state response s
- [X] T047 [US2] ChatWebApp/Pages/Link.cshtml to display validation guidance as assistant text without exposing internal field metadata

Checkpoint: User Stories 1 and 2 work independently.

---

## Phase 5: User Story 3 - Retry Behavior (Priority: P1)

**Goal**: retry_on_invalid and criticality attempts are enforced separately for Mandatory, High, Medium and Low fields.

**Independent Test**: template with all criticality levels follows expected attempts; Mandatory never completes while invalid/missing.

### Tests / Verification for User Story 3

- [X] T048 [P] [US3] Tests for retry on invalid independent from criticality in Portal.Tests/ChatAi/RetryOnInvalidTests.cs
- [X] T049 [P] [US3] Add tests for Mandatory/High/Medium/Low attempt limits in Portal.Tests/ChatAi/CriticalityRetryServiceTests.cs
- [X] T050 Add completion-blocking tests for missing or invalid Mandatory fields in Portal.Tests/ChatAi/CompletionDetectionTests.cs

### Implementation for User Story 3

- [X] T051 Implement CriticalityRetryService in Portal/Services/ChatAi/CriticalityRetryService.cs
- [X] T052 Implement CompletionDetectionService basic required-field gating in Portal/Services/ChatAi/CompletionDetectionService.cs
- [X] T053 [US3] Retry counters and criticality state transitions into Portal/Services/ChatAi/ChatSessionFieldStateService.cs
- [X] T054 [US3] Complete detection and completion message persistence into Portal/Services/ChatAi/ChatOrchestrationService.cs
- [X] T055 [US3] ChatWebApp/Pages/Link.cshtml and ChatWebApp/Pages/Link.cshtml.cs to render completed session state and disable composer

**Checkpoint: User Stories 1, 2 and 3 work independently.

---

## Phase 6: User Story 4 (Priority: P2)

**Goal**: Owner configures branch rules in Portal, runtime activates dependent fields and completion handles true/false paths.

**Independent Test**: owner creates branch rule, reloads editor, active condition adds dependent field in chat, false condition does not block completion.

### Tests / Verification for User Story 4

- [X] T056 [P] [US4] Backend tests for branch rule CRUD, ownership and validation in Portal.Tests/Chats/ConditionalBranchRuleServiceTests.cs
- [X] T057 [P] [US4] Backend tests for branch activation true/false paths in Portal.Tests/ChatAi/ConditionalBranchRuntimeTests.cs
- [X] T058 [P] [US4] Playwright Portal branch rule UI tests in Portal.UiTests/ZZXPH0ZZ.cs
- [X] T059 [P] [US4] Update Playwright ChatWebApp branch true/false completion tests in Portal.UiTests/ZZXPH0ZZ.cs

### Implementation for User Story 4

- [X] T060 [US4] Conditional branch rule view models in Portal/Models/Chats/ChatTemplateViewModels.cs
- [X] T061 Implement ConditionalBranchRuleService with ownership, validation and cycle checks in Portal/Services/Chats/ConditionalBranchRuleService.cs
- [X] T062 [US4] Update Portal/Controllers/ChatsController.cs with create/edit/disable/delete branch rule POST actions using antiforgery
- [X] T063 [US4] Portal/Views/Chats/_EditorTabs.cshtml to add Branches tab without sidebar/topbar changes
- [X] T064 [US4] Create Portal/Views/Chats/_BranchesTab.cshtml using ibox, Bootstrap form controls and Font Awesome actions
- [X] T065 [US4] Portal/Views/Chats/_EditorScripts.cshtml for branch tab synchronization and dynamic rule controls
- [X] T066 [US4] Sector rule loading into Portal/Views/Chats/_Editor.cshtml
- [X] T067 [US4] Integrate branch activation and NotApplicable/Pending dependent fields into Portal/Services/ChatAi/CompletionDetectionService.cs
- [X] T068 [US4] Serilog logging for branch rule save/delete/validation failure and runtime branch activated/skipped in Portal/Services/Chats/ConditionalBranchRuleService.cs and Portal/Services/ChatAi/CompletionDetectionService.csZ

**Checkpoint: All user stories are verifiable.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final check and overall improvements.

- [X] T069 Update specs/ZZXPH0ZZ/quickstart.md with actual verification results after implementation
- [X] T070 Check for raw LiteLLM API key, tokens, connection strings and provider secrets in Portal, ChatWebApp, Database, specs and appsettings files
- [X] T071 Run dotnet build Portal/Portal.csproj --no-restore and dotnet build ChatWebApp/ChatWebApp.csproj --no-restore
- [X] T072 Run dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter ChatAi
- [X] T073 Run dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter ConditionalBranch
- [X] T074 Run LiteLLM integration tests dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FullyQualifiedName~LiteLlmIntegration when local API key is available
- [X] T075 Run dotnet build Portal.sln --no-restore or document SSDT target blocker for Database.sqlproj in specs/ZZXPH0ZZ/quickstart.md
- [X] T076 Check availability http://localhost:64921/Chats before UI tests, starting docker compose -f Util/docker-compose.yml up --build -d if needed
- [X] T077 Run dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB 008 ai dialog engine
- [X] T078 Run dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB 008 ai dialog engine
- [X] T079 If the compose has been raised only for UI tests, stop it with the command docker compose -f Util/docker-compose.yml down.
- [X] T080 Check Database schema compare/sync plan for FB-008 objects against remote target DB without unexpected changes to FB-001 objects.
- [X] T081 Perform local DB smoke insert/update/select for field values, AI runs, branch rules and completion transition without changing files
- [X] T082 stream/provider/validation/branch/completion errors are logged and logs contain no secrets, provider keys or full transcript body
- [X] T083 Check manual UI desktop/mobile layout, empty states, error states, no overlap and keyboard access for Portal branch tab and ChatWebApp streaming UI
- [X] T084 Check compliance with docs/Portal-UI-Conventions.md for tabs, confirmation dialog and notifications in Portal branch rules UI
- [X] T085 Check no EF migrations directories using Get-ChildItem -Recurse -Directory -Filter Migrations without changing files

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundational; MVP scope.
- **US2 (Phase 4)**: depends on the US1 streaming/finalization foundation.
- **US3 (Phase 5)**: depends on the US2 field state and validation.
- **US4 (Phase 6)**: depends on Foundational for schema/UI models and benefits from ZZXPH1ZZ/ZZXPH2ZZ runtime state; Portal branch UI can begin after Foundation, runtime activation after US2.
- **Final Phase**: After the selected user stories

## Parallel Execution Examples

### User Story 1

- T022, T023, T024 and T025 can be written in parallel with T032 because test files and ChatWebApp event models are separate.
- T028 and T029 can proceed in parallel after T027 because provider client and prompt builder touch separate files.
- T035 and T036 can proceed in parallel after T034 because Razor markup and CSS are separate files.

### User Story 2

- T038, T039 and T040 are parallelizable test tasks.
- T042 and T043 can proceed in parallel because validator and extraction services are separate files.
- T046 and T047 can proceed in parallel after T045.

### User Story 3

- T048, T049 and T050 are parallelizable test tasks.
- T051 and T052 can proceed in parallel after tests are defined.

### User Story 4

- T056, T057, T058 and T059 are parallelizable test tasks.
- T060 and T061 can proceed in parallel once schema/models exist.
- T063, T064 and T065 can proceed in parallel after T060 defines view model shape.

## Implementation Strategy

### MVP First

1. Complete Phase 1 Setup.
2. Complete Phase 2 Foundation.
3. Complete Phase 3 / User Story 1.
4. Validate streaming AI reply independently with fake provider and, if available, LiteLLM integration test.

### Incremental Delivery

1. Add US2 field extraction/validation and validate without changing Portal branch UI.
2. Add US3 retry/criticality/completion rules and validate completion behavior.
3. Add US4 Portal conditional branch UI and runtime branch activation.
4. Run final backend, UI, Database and observability checks.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack or frontend build pipeline.
- Do not add a new backend service, queue or workflow engine.
- `ChatWebApp` never calls LiteLLM directly; it calls Portal-hosted orchestration endpoint only.
- LiteLLM API key is local secret/environment only and must not be committed or logged.
- For UI changes, add/update Playwright UI tests to `Portal.UiTests/FB-008-ai-dialog-engine.cs`; check `http://localhost:64921/Chats` before starting; run filter `FullyQualifiedName~FB_008_ai_dialog_engine` at the final stage.
