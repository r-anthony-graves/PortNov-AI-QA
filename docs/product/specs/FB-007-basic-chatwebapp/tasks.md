# Tasks: Basic client ChatWebApp

**Input**: design documents from `/specs/FB-007-basic-chatwebapp/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: For backend logic with branching, password gate, session start, transcript persistence and data access, test tasks are mandatory. For `ChatWebApp` UI, Playwright diagnostics are added to `Portal.UiTests` plus manual verification of mobile/desktop/error states.

**Organization: Tasks are grouped by user story so that each story can be implemented and verified independently after foundational phase.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`, `US4`).
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose: confirm the initial state and prepare the structure without changing behavior.

- [X] T001 Check that UI/navigation FB-007 solutions are fixed without open clarification markers in `specs/FB-007-basic-chatwebapp/spec.md`
- [X] T002 Verify that Constitution Check has only PASS/NOT APPLICABLE without FAIL in `specs/FB-007-basic-chatwebapp/plan.md`
- [X] T003 Check the current placeholder public solver in `ChatWebApp/Pages/Link.cshtml` and `ChatWebApp/Pages/Link.cshtml.cs`
- [X] T004 Check the current FB-006 link resolver/open-count behavior in `Portal/Services/ChatLinks/LinkResolutionService.cs`
- [X] T005 [P] Check existing settings/schema patterns in `Portal/Data/ApplicationDbContext.cs` and `Database/dbo/Tables/SystemLimits.sql`
- [X] T006 [P] Create a folder for session models in `Portal/Models/ChatSessions/`
- [X] T007 [P] Create a folder for ChatWebApp feature services in `ChatWebApp/Services/ChatSessions/`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose: A common framework that blocks user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T008 Create a SQL schema object for sessions in `Database/dbo/Tables/ChatSessions.sql`
- [X] T009 Create SQL schema object for transcript messages in `Database/dbo/Tables/ChatMessages.sql`
- [X] T010 Update database-backed limit seed/settings for `ChatMessage.MaxLength` and `ChatSession.MaxMessages` in `Database/dbo/Tables/SystemLimits.sql`
- [X] T011 [P] Add schema tests for `ChatSessions` and `ChatMessages` to `Portal.Tests/ChatSessions/ChatSessionSchemaTests.cs`
- [X] T012 [P] Add schema tests for FB-007 settings keys to `Portal.Tests/ChatSessions/ChatSessionSchemaTests.cs`
- [X] T013 Create EF/domain models `ChatSession`, `ChatMessage` and enums in `Portal/Models/ChatSessions/ChatSessionModels.cs`
- [X] T014 Create service contracts/result DTOs for session flow in `Portal/Models/ChatSessions/ChatSessionContracts.cs`
- [X] T015 Update `Portal/Data/ApplicationDbContext.cs` with `DbSet<ChatSession>`, `DbSet<ChatMessage>`, relationships, indexes and enum conversions
- [X] T016 Update `ChatWebApp/ChatWebApp.csproj` so that `ChatWebApp` can use shared Portal data/model assembly without a new backend service
- [X] T017 Configure EF Core database access for `ChatWebApp` in `ChatWebApp/Program.cs`
- [X] T018 Create session token service contract and implementation in `ChatWebApp/Services/ChatSessions/ChatSessionTokenService.cs`
- [X] T019 Create business limits reader for message/session limits in `ChatWebApp/Services/ChatSessions/ChatSessionLimitService.cs`
- [X] T020 Create a basic `IChatSessionService` contract in `ChatWebApp/Services/ChatSessions/IChatSessionService.cs`
- [X] T021 Create skeleton `ChatSessionService` with safe logging placeholders in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T022 Register session services and limit services in `ChatWebApp/Program.cs`
- [X] T023 [P] Foundational service tests for token hashing and no raw token persistence in `Portal.Tests/ChatSessions/ChatSessionTokenTests.cs`
- [X] T024 [P] Add foundational tests for database-backed limits in ZZXPH0Z
- [X] T025 Check that EF migrations are not created by the `Get-ChildItem -Recurse -Directory -Filter Migrations` team without changing files

**Checkpoint: schema, EF model, DI and shared service skeleton ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Opening a Public Link (Priority: P1)

**Goal**: End client opens active/unavailable public link without registration and receives chat, password gate or safe unavailable state.

**Independent Test**: open active unprotected, protected, inactive, limit-reached and unknown link in `ChatWebApp`; active unprotected creates/returns session and shows chat UI, unavailable states do not create session.

### Tests / Verification for User Story 1

- [X] T026 [P] [US1] Add tests for unprotected session start and unavailable states in `Portal.Tests/ChatSessions/ChatSessionEntryTests.cs`
- [X] T027 [P] [US1] Add tests that session start increments `ChatLinks.OpenCount` once and refresh does not in `Portal.Tests/ChatSessions/ChatSessionEntryTests.cs`
- [X] T028 [P] [US1] Add Playwright diagnostics for active/unavailable public link entry in `Portal.UiTests/ChatWebAppDiagnosticsTests.cs`

### Implementation for User Story 1

- [X] T029 [US1] Implement `ResolveEntryAsync` for active, passwordGate and unavailable states in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T030 [US1] Move open-count increment from simple ready resolution to session start semantics in `Portal/Services/ChatLinks/LinkResolutionService.cs`
- [X] T031 [US1] Implement idempotent `StartSessionAsync` for `(ChatLinkId, SessionTokenHash)` in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T032 [US1] Create page state/view models for unavailable/password/chat states in `ChatWebApp/Models/ChatPageViewModels.cs`
- [X] T033 [US1] Update GET handler to resolve entry state in `ChatWebApp/Pages/Link.cshtml.cs`
- [X] T034 [US1] Replace placeholder resolver markup with safe unavailable/password/chat shell states in `ChatWebApp/Pages/Link.cshtml`
- [X] T035 [US1] Add local responsive base styles for public chat page in `ChatWebApp/wwwroot/css/chat.css`
- [X] T036 [US1] Link the local chat stylesheet from `ChatWebApp/Pages/Link.cshtml`
- [X] T037 [US1] Add Serilog-safe log events for public link opened, session started and unavailable states in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`

Checkpoint: User Story 1 is functional and verifiable independently.

---

## Phase 4: User Story 2 - Password gate (Priority: P1)

**Goal**: Protected link requires server-side password verification, wrong password stays on gate, correct password opens/continues chat session.

**Independent Test**: protected link shows password gate; wrong password does not create session/open count; correct password opens chat UI; refresh remains in chat UI in the same browser session.

### Tests / Verification for User Story 2

- [X] T038 [P] [US2] Add password gate service tests in `Portal.Tests/ChatSessions/ChatLinkPasswordGateTests.cs`
- [X] T039 [P] [US2] Tests that failed password does not create session or increment open count in `Portal.Tests/ChatSessions/ChatLinkPasswordGateTests.cs`
- [X] T040 [P] [US2] Add Playwright diagnostics for wrong/correct password gate flow in `Portal.UiTests/ChatWebAppDiagnosticsTests.cs`

### Implementation for User Story 2

- [X] T041 [US2] Create password verifier contract in `ChatWebApp/Services/ChatSessions/IChatLinkPasswordVerifier.cs`
- [X] T042 [US2] Implement password verifier using existing `ChatLinks.PasswordHash` representation in `ChatWebApp/Services/ChatSessions/ChatLinkPasswordVerifier.cs`
- [X] T043 [US2] Register password verifier in `ChatWebApp/Program.cs`
- [X] T044 [US2] Implement POST password handler with antiforgery in `ChatWebApp/Pages/Link.cshtml.cs`
- [X] T045 [US2] Add password gate form and inline error state in `ChatWebApp/Pages/Link.cshtml`
- [X] T046 [US2] Store successful gate marker in browser-session token/session record without plaintext password in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T047 [US2] Add Serilog-safe password gate success/failure logging without password value in `ChatWebApp/Services/ChatSessions/ChatLinkPasswordVerifier.cs`

Checkpoint: User Stories 1 and 2 work independently.

---

## Phase 5: User Story 3 - Mobile chat UI and messaging (Priority: P1)

Goal: The end client sends text messages via mobile-first single-line composer and sees transcript plus static acknowledgement.

**Independent Test**: on mobile viewport, the client sends at least 5 messages; input is cleared; messages and acknowledgements are displayed in the correct order after refresh; empty/too-long states recoverable.

### Tests / Verification for User Story 3

- [X] T048 [P] [US3] Add message validation tests for empty, whitespace and too-long input in `Portal.Tests/ChatSessions/ChatSessionValidationTests.cs`
- [X] T049 [P] [US3] append/order tests with static acknowledgement in `Portal.Tests/ChatSessions/ChatSessionServiceTests.cs`
- [X] T050 [P] [US3] Add Playwright diagnostics for composer empty/valid send and mobile no-overlap screenshot in `Portal.UiTests/ChatWebAppDiagnosticsTests.cs`

### Implementation for User Story 3

- [X] T051 [US3] Implement `AppendClientMessageAsync` validation and max length checks in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T052 [US3] Implement atomic sequence assignment for client/system messages in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T053 [US3] Persist static system acknowledgement after accepted client message in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T054 [US3] Implement POST message handler with antiforgery and safe errors in `ChatWebApp/Pages/Link.cshtml.cs`
- [X] T055 [US3] Add single-line composer, Send button and validation message area in `ChatWebApp/Pages/Link.cshtml`
- [X] T056 [US3] Add duplicate-submit guard and Enter-to-send behavior in `ChatWebApp/Pages/Link.cshtml`
- [X] T057 [US3] Add responsive transcript scrolling and bubble wrapping styles in `ChatWebApp/wwwroot/css/chat.css`
- [X] T058 [US3] Add Serilog-safe message accepted/rejected logging without transcript body in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`

**Checkpoint**: User Stories 1, 2 and 3 provide the P1 client chat MVP.

---

## Phase 6: User Story 4 - Session Saving and Transcript (Priority: P2)

**Goal**: sessions and transcript are durable, owner-linked and ready for FB-008/FB-010; deactivated links block further messages while preserving transcript.

**Independent Test**: after opening a link and sending messages, database contains owner/template/link references, ordered messages and block state after link deactivation.

### Tests / Verification for User Story 4

- [X] T059 [P] [US4] Add persistence tests for owner/template/link references in `Portal.Tests/ChatSessions/ChatSessionPersistenceTests.cs`
- [X] T060 [P] [US4] Add tests for link deactivation blocking further messages while preserving transcript in `Portal.Tests/ChatSessions/ChatSessionServiceTests.cs`
- [X] T061 [P] [US4] Add Playwright diagnostics for deactivated-after-start blocked composer state in `Portal.UiTests/ChatWebAppDiagnosticsTests.cs`

### Implementation for User Story 4

- [X] T062 [US4] Ensure `ChatSession` stores owner/template/link references on start in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T063 [US4] Implement existing-session transcript reload in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T064 [US4] Implement blocked state when linked `ChatLink.IsActive` becomes false in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T065 [US4] Render blocked transcript-readable state with disabled composer in `ChatWebApp/Pages/Link.cshtml`
- [X] T066 [US4] Update `ChatSession.LastActivityUtc`, `Status`, `BlockedUtc` and `BlockReason` consistently in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T067 [US4] Add safe blocked-session logging without transcript body in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`

**Checkpoint**: User Stories 1-4 meet FB-007 data persistence and blocking requirements.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final inspection, documentation and general quality gates.

- [X] T068 [P] Update implementation notes and actual verification results in `specs/FB-007-basic-chatwebapp/quickstart.md`
- [X] T069 [P] Review public copy for unavailable, password, chat and blocked states in `ChatWebApp/Pages/Link.cshtml`
- [X] T070 [P] Review CSS for mobile/desktop layout, text wrapping, composer visibility and no viewport-width font scaling in `ChatWebApp/wwwroot/css/chat.css`
- [X] T071 Check for plaintext passwords, raw session tokens, transcript body logging and new hardcoded business limits in ZZXPH0Z
- [X] T072 secrets/connection strings/tokens introduced in `ChatWebApp/Program.cs`, `Portal/Data/ApplicationDbContext.cs` and `ChatWebApp/appsettings.json`
- [X] T073 Run `dotnet build Portal/Portal.csproj --no-restore` without changing files
- [X] T074 Run `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore` without changing files
- [X] T075 Run `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore` without changing files
- [X] T076 Check the availability of `http://localhost:64921/Chats`, run Portal if necessary, then execute `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~ChatWebApp` without changing files
- [X] T077 Perform `dotnet build Portal.sln --no-restore` or fix SSDT blocker for `Database.sqlproj` in `specs/FB-007-basic-chatwebapp/quickstart.md`
- [X] T078 Check Database schema compare/sync plan for remote target DB and no unexpected changes to FB-001 objects without changing files.
- [X] T079 Check local target smoke scripts for session start and order transcript against current configured fallback target DB without changing files
- [X] T080 Check the absence of EF migrations by the `Get-ChildItem -Recurse -Directory -Filter Migrations` command without changing files
- [X] T081 `docs/Portal-UI-Conventions.md` as NOT APPLICABLE for Portal UI and confirm no Portal sidebar/topbar/layout changes in `AGENTS.md`

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: depends on Setup and blocks all user stories.
- **US1 Opening public link (Phase 3)**: depends on Foundational; provides session entry and safe states.
- **US2 Password gate (Phase 4)**: depends on Foundational and uses US1 page state conventions; can be developed after US1 shell is present.
- **US3 Chat UI/message send (Phase 5)**: depends on Foundational and US1 active session; can run partly in parallel with US2 after session service skeleton exists.
- **US4 Persistence/blocking (Phase 6)**: depends on US1 and US3; extends durable transcript and deactivation behavior.
- **Final Phase**: after selected story scope is complete.

## Parallel Execution Examples

### After Phase 1

- T008 and T009 can be started together if two workers own different SQL files.
- T011, T012, T013 and T014 can run in parallel because they target tests/models/contracts in different files.
- T018 and T019 can run in parallel after service folders exist.

### User Story 1

- T026, T027 and T028 can run in parallel before implementation.
- T032 and T035 can run in parallel with T029 after state names are agreed.
- T033 and T034 should wait for T032.

### User Story 2

- T038, T039 and T040 can run in parallel.
- T041 and T042 should precede T044.
- T045 can run in parallel with T044 after handler names are fixed.

### User Story 3

- T048, T049 and T050 can run in parallel.
- T055 and T057 can run in parallel with T051.
- T056 should wait for composer markup in T055.

### User Story 4

- T059, T060 and T061 can run in parallel.
- T065 can run after T064 defines blocked state contract.
- T066 and T067 can run after T064.

## Implementation Strategy

### MVP First

1. Complete Phase 1 and Phase 2.
2. Complete US1 to establish safe public entry and session start.
3. Complete US2 for protected links.
4. Complete US3 for the P1 chat MVP.
5. Validate P1 with backend tests and Playwright diagnostics before US4.

### Incremental Delivery

1. Foundation ready: schema, EF, DI, session service skeleton.
2. US1: public entry with idempotent session creation and safe unavailable states.
3. US2: password gate.
4. US3: composer and transcript interaction.
5. US4: durable owner-linked transcript and blocked-session semantics.
6. Final verification: builds, tests, UI checks, schema compare/sync, no EF migrations.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add microservices, queues, SignalR/realtime infrastructure, new UI framework, icon pack or frontend build pipeline.
- Business limits such as message length and max messages per session must be database-backed.
- Do not log plaintext passwords, raw session tokens or transcript bodies.
- Portal UI conventions are not directly applied because Portal UI is unchanged, but any accidental Portal UI change must follow `docs/Portal-UI-Conventions.md`.
