# Tasks: Chat link management

**Input**: design documents from `/specs/FB-006-chat-links/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Backend logic FB-006 includes branching, validation, authorization, data access, public API contract and counter updates, so test tasks are mandatory. Portal UI functionality is also covered by Playwright diagnostics in `Portal.UiTests`; a Portal running on `http://localhost:64921` is required before running UI tests.

**Observability**: Ficha requires Serilog logging for link lifecycle, validation/access denied, API resolution, duplicate-key/collision paths and no-secrets logging.

**Organization: Tasks are grouped by user story so that each story can be implemented and verified independently after foundation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`, `US4`).
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose: Prepare a feature structure without changing behavior.

- [X] T001 Verify UI/API/data-compliant FB-006 solutions in specs/ZZXPH1ZZ/spec.md
- [X] T002 Check Constitution Check and scope/out-of-scope in specs/ZZXPH0ZZ/plan.md
- [X] T003 [P] Create a directory of chat links models in Portal/Models/ChatLinks/
- [X] T004 [P] Create a directory of chat links services in Portal/Services/ChatLinks/
- [X] T005 [P] Create a directory of API controllers in Portal/Controllers/Api/
- [X] T006 [P] Create a directory of chat links tests in Portal.Tests/ChatLinks/

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose: A common framework that blocks user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T007 Add a server base URL table with default `https://chatby.link` to Database/dbo/Tables/ChatLinkServers.sql
- [X] T008 Add chat links table with FK, constraints and unique `(ChatLinkServerId, IdentifierNormalized)` to Database/dbo/Tables/ChatLinks.sql
- [X] T009 [P] Add schema tests for ChatLinkServers/ChatLinks/default row to Portal.Tests/ChatLinks/ChatLinkSchemaTests.cs
- [X] T010 [P] Add EF/domain entities and enums `ChatLinkServer`, `ChatLink`, `ChatLinkIdentifierType`, `ChatLinkUsageMode` in Portal/Models/ChatLinks/ChatLinkModels.cs
- [X] T011 Synchronize EF mappings, indexes and DbSet for chat link entities in ZZXPH0Z
- [X] T012 Add API DTOs and `ChatLinkResolutionStatus` enum to Portal/Models/ChatLinks/LinkResolutionContracts.cs
- [X] T013 Add Portal UI view models for links tab/forms/list rows in Portal/Models/ChatLinks/ChatLinkViewModels.cs
- [X] T014 [P] Add service interfaces for link management, identifier generation and resolution in Portal/Services/ChatLinks/IChatLinkService.cs
- [X] T015 [P] Add `ILinkIdentifierGenerator` to Portal/Services/ChatLinks/ILinkIdentifierGenerator.cs
- [X] T016 [P] Add `ILinkResolutionService` to Portal/Services/ChatLinks/ILinkResolutionService.cs
- [X] T017 Register chat link services in dependency injection in ZZXPH0Z
- [X] T018 Add Swagger/OpenAPI dev-mode wiring without new package reference to Portal/Program.cs
- [X] T019 Add no-secrets/no-EF-migrations guard tests for FB-006 paths in Portal.Tests/ChatLinks/ChatLinkSchemaTests.cs

**Checkpoint: database/EF/contracts/service skeleton is ready, user stories can be implemented.

---

## Phase 3: User Story 1 (Priority: P1)

**Goal**: The user creates a random link for chat template, selects a server base URL, and sees the full URL.

**Independent Test**: Open edit page template, create random link, see links tab with `{serverBaseUrl}/{identifier}` and active state.

### Tests / Verification for User Story 1

- [X] T020 [P] [US1] Add tests for random identifier generation, collision retry and max attempts in Portal.Tests/ChatLinks/LinkIdentifierGeneratorTests.cs
- [X] T021 [P] [US1] Add tests to create random link validation and ownership in Portal.Tests/ChatLinks/ChatLinkValidationTests.cs
- [X] T022 [P] [US1] Add authorization tests to create a link only by the template owner in Portal.Tests/ChatLinks/ChatLinkAuthorizationTests.cs
- [X] T023 [US1] Create random link desktop/mobile/empty state in specs/ZZXPH0ZZ/quickstart.md

### Implementation for User Story 1

- [X] T024 [US1] Implement random identifier generator using active LinkGenerationRules in Portal/Services/ChatLinks/LinkIdentifierGenerator.cs
- [X] T025 [US1] Create random link, server dropdown loading and owner checks
- [X] T026 [US1] Expand chat template editor model links data in Portal/Models/Chats/ChatTemplateViewModels.cs
- [X] T027 [US1] Download links tab data in edit GET action and preserve existing FB-005 behavior in Portal/Controllers/ChatsController.cs
- [X] T028 [US1] Add POST create link route `/Chats/{templateId}/Links/Create` to Portal/Controllers/ChatsController.cs
- [X] T029 [US1] Add links tab partial with server dropdown, random create form, empty state and links table in Portal/Views/Chats/_LinksTab.cshtml
- [X] T030 [US1] Integrate links tab into existing edit view without new sidebar item in Portal/Views/Chats/Edit.cshtml
- [X] T031 [US1] Add minimal scripts for tab persistence/copy URL without new frontend dependencies in Portal/Views/Chats/_EditorScripts.cshtml
- [X] T032 [US1] Serilog events for random link creation and generation collision outcomes in Portal/Services/ChatLinks/ChatLinkService.cs

Checkpoint: User Story 1 is functional and verifiable independently.

---

## Phase 4: User Story 2 - Custom link and uniqueness (Priority: P1)

**Goal**: Gold-eligible user creates custom identifier, and inaccessible / occupied / invalid identifiers give understandable errors.

**Independent Test**: Gold user saves free custom identifier; Free/Basic user cannot save custom identifier; duplicate identifier on same server returns inline error without data loss.

### Tests / Verification for User Story 2

- [X] T033 [P] [US2] Add tests for custom identifier format/reserved/length validation to Portal.Tests/ChatLinks/ChatLinkValidationTests.cs
- [X] T034 [P] [US2] Add tests for case-insensitive uniqueness per server to Portal.Tests/ChatLinks/ChatLinkValidationTests.cs
- [X] T035 [P] [US2] Add entitlement tests for Gold-only custom link to Portal.Tests/ChatLinks/ChatLinkAuthorizationTests.cs
- [X] T036 [US2] Prepare a manual UI check of custom disabled/upgrade state and duplicate error in specs/ZZXPH0ZZ/quickstart.md

### Implementation for User Story 2

- [X] T037 [US2] Implement custom identifier validation and normalization in Portal/Services/ChatLinks/ChatLinkService.cs
- [X] T038 [US2] Implement custom link entitlement check using plan capabilities/settings in Portal/Services/ChatLinks/ChatLinkService.cs
- [X] T039 [US2] Process duplicate-key race and validation result mapping in Portal/Services/ChatLinks/ChatLinkService.cs
- [X] T040 [US2] Create link POST binding for custom identifier and validation errors in Portal/Controllers/ChatsController.cs
- [X] T041 [US2] Add custom identifier UI state, inline errors and disabled/upgrade messaging to Portal/Views/Chats/_LinksTab.cshtml
- [X] T042 [US2] Serilog events for custom validation/uniqueness/entitlement failures without identifiers/passwords in Portal/Services/ChatLinks/ChatLinkService.cs

Checkpoint: User Stories 1 and 2 work independently.

---

## Phase 5: User Story 3 - Access and Deactivation Rules (Priority: P2)

**Goal**: the user specifies reusable/single-use, open limit, password protection state, active/deactivated state and manages links independently.

**Independent Test**: the owner changes the parameters of one link, deactivates / activates it, password state is saved without displaying a password, sibling links are changed.

### Tests / Verification for User Story 3

- [X] T043 [P] [US3] Add tests for usage mode, open limit and sibling-link independence to Portal.Tests/ChatLinks/ChatLinkValidationTests.cs
- [X] T044 [P] [US3] Add tests for password protection state without plaintext display to Portal.Tests/ChatLinks/ChatLinkValidationTests.cs
- [X] T045 [P] [US3] Add authorization tests for update/activate/deactivate/regenerate owner-only routes to Portal.Tests/ChatLinks/ChatLinkAuthorizationTests.cs
- [X] T046 [US3] Prepare a manual UI check of edit/deactivate/activate/password states in specs/ZZXPH0ZZ/quickstart.md

### Implementation for User Story 3

- [X] T047 [US3] Implement update, activate, deactivate and regenerate operations in Portal/Services/ChatLinks/ChatLinkService.cs
- [X] T048 [US3] Implement password protection hashing/update/clear behavior without plaintext exposure in Portal/Services/ChatLinks/ChatLinkService.cs
- [X] T049 [US3] Add POST routes for update/deactivate/activate/regenerate to Portal/Controllers/ChatsController.cs
- [X] T050 [US3] Add edit row/actions for mode, open limit, password state, activate/deactivate and regenerate in Portal/Views/Chats/_LinksTab.cshtml
- [X] T051 [US3] Add client-side affordances only for show/hide password fields and confirmations in Portal/Views/Chats/_EditorScripts.cshtml
- [X] T052 [US3] Serilog events for update/deactivate/activate/regenerate/password-state changes without secret values in Portal/Services/ChatLinks/ChatLinkService.cs

**Checkpoint: User Stories 1-3 work independently.

---

## Phase 6: User Story 4 - Public Link Verification (Priority: P2)

**Goal**: End client/tester opens public URL in `ChatWebApp` and sees safe status from Portal API; Swagger documents API in dev mode.

**Independent Test**: request `/{identifier}` in `ChatWebApp` for ready/passwordRequired/inactive/limitReached/notFound and verify safe display; open Swagger in development mode and inspect API contract.

### Tests / Verification for User Story 4

- [X] T053 [P] [US4] Add tests for link resolution statuses and open-count increment rules in Portal.Tests/ChatLinks/ChatLinkResolutionApiTests.cs
- [X] T054 [P] [US4] Add tests for API response privacy/no prompt/no owner/no password data to Portal.Tests/ChatLinks/ChatLinkResolutionApiTests.cs
- [X] T055 Add Swagger/OpenAPI development-mode verification test or planned manual check in Portal.Tests/ChatLinks/ChatLinkResolutionApiTests.cs
- [X] T056 [US4] Prepare manual ChatWebApp resolver state checks in specs/ZZXPH0ZZ/quickstart.md

### Implementation for User Story 4

- [X] T057 [US4] `ILinkResolutionService` statuses and ready-state open count transaction
- [X] T058 [US4] Implement public API controller `/api/chat-links/resolve` in Portal/Controllers/Api/ChatLinkResolutionController.cs
- [X] T059 [US4] Swagger/OpenAPI exposes only safe LinkResolution DTOs in development in Portal/Program.cs
- [X] T060 [US4] Add ChatWebApp API client configuration and service to ChatWebApp/Services/LinkResolutionClient.cs
- [X] T061 [US4] Register HttpClient/link resolution client in ChatWebApp/Program.cs
- [X] T062 [US4] Add public solver page model route for `/{identifier}` to ChatWebApp/Pages/Link.cshtml.cs
- [X] T063 [US4] Add safe resolver Razor page states to ChatWebApp/Pages/Link.cshtml
- [X] T064 [US4] Add Serilog/logging checks for API error resolution without secrets/PII to Portal/Services/ChatLinks/LinkResolutionService.cs

**Checkpoint: User Stories 1-4 work independently.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final check and overall improvements.

- [X] T065 Update specs/ZZXPH0ZZ/quickstart.md with actual commands, URLs and validation results
- [X] T066 [P] Check the absence of EF migrations/direct schema workflow in the repository; the task does not change files
- [X] T067 [P] Check the absence of new hardcoded secrets/connection strings/passwords/API keys in Portal/, ChatWebApp/ and specs/; the task does not change files
- [X] T068 Execute `dotnet build Portal/Portal.csproj --no-restore`; the task does not change files
- [X] T069 Execute `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`; the task does not change files
- [X] T070 Execute `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore`; the task does not change files
- [X] T071 Execute or lock blocker for `dotnet build Portal.sln --no-restore` with SSDT tooling; task does not change files
- [X] T072 Portal UI desktop/mobile empty/error/validation states and no text overlap for links tab.
- [X] T073 Check ChatWebApp public solver desktop/mobile states and no full chat/password gate UI
- [X] T074 Swagger/OpenAPI is available in development mode and unavailable outside development; the task does not change files
- [X] T075 Check Database schema compare/sync plan for remote target DB and no unexpected loss/change to FB-001.
- [X] T076 Check observability: important link/API events logged, errors diagnosable, no passwords/prompts/PII in logs; task does not change files
- [X] T077 navigation/layout/sidebar/topbar changed except links tab in Chat Templates edit page
- [X] T078 Add and execute Playwright UI diagnostics for delete confirmation flows in Portal.UiTests/DeleteConfirmationDiagnosticsTests.cs; check/lift Portal on `http://localhost:64921` before starting, then execute `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~DeleteConfirmationDiagnostics`; task does not change production files

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: depends on Setup and blocks all stories.
- **US1 Random Link Creation (Phase 3)**: depends on Foundation; MVP slice.
- **US2 Custom Link and Uniqueness (Phase 4)**: depends on Foundation and reuses US1 create flow; can start tests after T013-T016 but implementation depends on T025/T028/T029.
- **US3 Access Rules and Deactivation (Phase 5)**: depends on Foundation and link rows from US1; can be developed after basic create/list exists.
- **US4 Public Resolver/API/ChatWebApp (Phase 6)**: depends on Foundation and link data model; can parallelize API service/controller with ChatWebApp shell after DTOs exist, but ready-state end-to-end needs US1 data.
- **Final Phase**: after selected user story scope is complete.

## Parallel Execution Examples

### Foundation

- T009 schema tests, T010 EF models, T012 API DTOs, T013 view models, T014-T016 service interfaces can run in parallel after directories exist.

### US1

- T020 generator tests, T021 validation tests, T022 authorization tests can run in parallel.
- T029 `_LinksTab.cshtml` can start after T013 view models while T024/T025 services are implemented.

### US2

- T033, T034 and T035 tests can run in parallel.
- T041 UI work can proceed after T040 controller binding shape is agreed.

### US3

- T043, T044 and T045 tests can run in parallel.
- T050 view work and T051 scripts can run in parallel after T049 route names are stable.

### US4

- T053, T054 and T055 tests can run in parallel.
- T058 API controller and T060 ChatWebApp API client can run in parallel after T012 DTOs and T057 service contract are stable.

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1.
4. Validate: user can create random link with default `https://chatby.link` and see full URL.

### Incremental Delivery

1. Add US2 custom identifier validation/entitlement without breaking random links.
2. Add US3 access rules and lifecycle controls.
3. Add US4 Portal API, Swagger and ChatWebApp resolver.
4. Run final build/test/UI/database/observability checks, including `Portal.UiTests` after Portal readiness check/startup.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add new UI framework, icon pack or frontend build pipeline.
- Do not create a separate API application in FB-006; keep extractable module boundary inside `Portal`.
- Swagger/OpenAPI is development-mode only.
- Public API and ChatWebApp must not expose owner id, prompts, required fields, password hashes/secrets or private settings.
- New schema changes belong in the `Database` project and remote DB sync must use schema compare/sync.
