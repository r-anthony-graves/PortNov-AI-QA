# Tasks: FB-049 Detailed dialog in the Chat Session Debug Panel

**Input data**: Design documents from `specs/FB-049-dialog-debug-details/`
**Preconditions**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/), [quickstart.md](./quickstart.md)

**Tests**: The feature changes schema/data access, authorization, branching runtime capture, redaction/error handling and UI.

**Organization**: The tasks are grouped by user story so that the MVP can be delivered via US1 and deterministic/error scripts can be added incrementally.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and do not depend on the unfinished task
- **[Story]**: `US1`, `US2`, `US3` only in user story phases
- Each task contains an exact path to the file or is explicitly marked as “does not change files.”

## Phase 1: Setup (General Training)

**Appointment**: confirm the context of the feature and prepare the implementation without changing behavior.

- [X] T001 Verify that the agreed UI/navigation solution and UILib references are recorded in `specs/FB-049-dialog-debug-details/spec.md`
- [X] T002 Check that the plan does not introduce new env vars, EF migrations, SignalR/live updates or new frontend pipeline in `specs/FB-049-dialog-debug-details/plan.md`
- [X] T003 [P] Verify UI conventions for `ibox`, tabs/collapse and read-only panels in `docs/Portal-UI-Conventions.md`
- [X] T004 [P] Compare reference patterns for detail page/debug blocks in `UILib/project_detail.html`, `UILib/tabs_panels.html`, `UILib/widgets.html`, `UILib/code_editor.html`
- [X] T005 [P] Examine existing capture points in `Portal/Services/ChatAi/ChatOrchestrationService.cs`, `Portal/Services/ChatAi/ChatPromptBuilder.cs`, `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`, `Portal/Services/Calendars/AppointmentDraftService.cs`, `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`
- [X] T006 [P] Examine test patterns for Chat Session and feature-specific UI tests in `Portal.Tests/ChatSessions/ChatSessionDashboardTests.cs`, `Portal.Tests/ChatSessions/ChatSessionSchemaTests.cs`, `Portal.UiTests/FB-038-service-debug-panel.cs`, `Portal.UiTests/UiBrowserLauncher.cs`

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: add a common schema/model/service framework without which user stories cannot write or read debug entries.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T007 Create a SQL table definition for `dbo.ChatSessionDebugLogEntries` in `Database/dbo/Tables/ChatSessionDebugLogEntries.sql`
- [X] T008 Add `dbo\Tables\ChatSessionDebugLogEntries.sql` to build items of the `Database/Database.sqlproj` project
- [X] T009 Add EF entity `ChatSessionDebugLogEntry` and navigation `ChatSession.DebugLogEntries` to `Portal/Models/ChatSessions/ChatSessionModels.cs`
- [X] T010 Add `DbSet<ChatSessionDebugLogEntry>` and mapping/indexes/FK rules for debug entries to `Portal/Data/ApplicationDbContext.cs`
- [X] T011 Add schema/mapping tests for new table, FK, indexes and ban EF migrations in `Portal.Tests/ChatSessions/FB049_ChatSessionDebugLogSchemaTests.cs`
- [X] T012 Create a contracts/draft DTO for debug logging service in `Portal/Services/ChatSessions/ChatSessionDebugLogContracts.cs`
- [X] T013 Create sanitizer for prompt/raw output payload without truncation and with redaction secrets in `Portal/Services/ChatSessions/ChatSessionDebugPayloadSanitizer.cs`
- [X] T014 Create a basic implementation of `IChatSessionDebugLogService` with owner/pattern eligibility, sequence allocation and best-effort append in `Portal/Services/ChatSessions/ChatSessionDebugLogService.cs`
- [X] T015 Register `IChatSessionDebugLogService` and sanitizer in DI next to Chat Session services in `Portal/Program.cs`
- [X] T016 [P] Add unit tests for eligibility, sequence allocation, best-effort append and redaction sanitizer to `Portal.Tests/ChatSessions/FB049_ChatSessionDebugLogServiceTests.cs`
- [X] T017 Verify that `.env.example` and `Portal/.env.example` do not require new variables because an existing `ServiceDebugPanel__LoginPattern` is used; the task does not change files

**Checkpoint**: Database/EF/service is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - View debug snapshot dialogue (Priority: P1)

**Purpose**: debug-authorized owner opens Chat Session Details and sees persistent snapshot with user/system messages, final LLM prompt, LLM metadata and raw provider output without live updates.

**Independent verification**: create a new session with LLM interaction at owner login/email matching `ServiceDebugPanel__LoginPattern`, open details with this owner and see Debug Panel entries; non-owner/non-pattern user payload does not receive.

### Tests / Verification for User History 1

- [X] T018 [P] [US1] Add backend tests for LLM request/response debug entries, provider/model/status/timestamps/token counts, transcript message count,assistant/operator transcript roles, full raw provider output and debug persistence failure non-blocking behavior
- [X] T019 [P] [US1] Add backend tests for owner + `ServiceDebugPanel__LoginPattern` view authorization and disallow payload to owner scope in `Portal.Tests/ChatSessions/FB049_ChatSessionDashboardDebugTests.cs`
- [X] T020 [P] [US1] Add Playwright UI tests for visible Debug Panel within one click/expand action, hidden unauthorized payload and no live update without reload in `Portal.UiTests/FB-049-dialog-debug-details.cs`

### Implementation of user history 1

- [X] T021 [US1] Add debug snapshot DTO or source-section metadata for final system prompt, transcript message count and included request roles in ZZXPH0Z
- [X] T022 [US1] Integrate `ConversationMessage`, `LlmRequest`, `LlmResponse` and safe `Error` entries with provider/model/status/timestamps/token counts into streaming/finalization flow in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T023 [US1] Integrate debug logging for initial assistant question/server-authored AI run path in ZZXPH0Z
- [X] T024 [ZUS1] Add `CanViewDebugLog` and `DebugEntries` view models with helper CSS/icon properties in `Portal/Models/ChatSessions/ChatSessionDashboardViewModels.cs`
- [X] T025 [US1] Update `GetDetailAsync` so that owner + login-pattern is checked before downloading debug payload, in `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`
- [X] T026 [US1] Render read-only Debug Panel with chronological entries, expandable content/raw output/details blocks and empty state in `Portal/Views/ChatSessions/Details.cshtml`
- [X] T027 [US1] Add minimal styles for bounded scroll/code-like debug blocks without breaking existing layout in `Portal/wwwroot/css/style.css`
- [X] T028 [US1] Ensure that the existing footer Runtime Debug Panel is not used as a source of persistent session details and does not change in ZZXPH0Z

**Checkpoint: US1 is functional as an MVP and verifiable independently.

---

## Phase 4: User History 2 - Preserve the operation of deterministic components (Priority: P1)

**Purpose**: structured extraction, appointment draft and calendar coordinator write detailed entries about parse/merge/validation decisions, including skip/block/failure reasons.

**Independent verification**: Run the session with structured data extraction and calendar appointment path, then check the entries in DB/backend tests and in the Debug Panel after refresh.

### Tests / Verification for User History 2

- [X] T029 [P] [US2] Add backend tests for structured extraction entries: rules snapshot, raw output, parse status, merge result, missing fields and skipped reason in `Portal.Tests/ChatSessions/FB049_StructuredExtractionDebugLogTests.cs`
- [X] T030 [P] [US2] Add backend tests for appointment draft debug entries: prompt/raw output, schema validation, merge result, rejected fields and safe errors in `Portal.Tests/Calendars/FB049_AppointmentDraftDebugLogTests.cs`
- [X] T031 [P] [US2] Add backend tests for calendar coordinator decisions: required fields, allowed service, availability, duplicate, confirmation and booking outcome in `Portal.Tests/Calendars/FB049_CalendarCoordinatorDebugLogTests.cs`
- [X] T032 [P] [US2] Expand UI tests deterministic entries assertions in `Portal.UiTests/FB-049-dialog-debug-details.cs`

### Implementation of user history 2

- [X] T033 [US2] Implement `IChatSessionDebugLogService` and write `StructuredExtraction` entries for skip/request/raw output/parse/merge/failure paths in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`
- [X] T034 [ZUS2] Implement `IChatSessionDebugLogService` and write `AppointmentDraft` entries for extraction prompt/raw output/schema validation/merge/failure paths in `Portal/Services/Calendars/AppointmentDraftService.cs`
- [X] T035 [US2] Implement `IChatSessionDebugLogService` and write `CalendarDecision` entries for validation block/server-authoredZ reply/booking success paths in `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs`
- [X] T036 [US2] Add safe structured `DetailsJson` builders for deterministic entries to `Portal/Services/ChatSessions/ChatSessionDebugLogService.cs`
- [X] T037 [US2] Update Debug Panel rendering for pretty-print `DetailsJson` and component/stage labels in `Portal/Views/ChatSessions/Details.cshtml`

**Checkpoint**: US2 deterministic traces work and do not break US1 snapshot.

---

## Phase 5: User history 3 - Diagnose errors and incomplete data (Priority: P2)

**Purpose**: Debug-authorized owner sees safe diagnostics provider/parse/persistence failures, legacy empty state and long payloads without secrets and without reading server logs.

**Independent verification**: create failed/blocked/legacy cases and make sure that Debug Panel shows status/error/empty state safely and the main chat flow does not fall.

### Tests / Verification for User History 3

- [X] T038 [P] [US3] Add backend tests for provider failure, JSON parse failure, quota block, partial output, safe error code/message and non-blocking debug logging failure in `Portal.Tests/ChatSessions/FB049_DebugLogFailureTests.cs`
- [X] T039 [P] [US3] Add backend tests confirming no keys/tokens/passwords/auth headers API in persisted fields and Serilog messages to `Portal.Tests/ChatSessions/FB049_DebugLogSecretRedactionTests.cs`
- [X] T040 [P] [US3] Add Playwright UI tests for legacy empty state, long prompt/raw output overflow, desktop/mobile layout and keyboard access to `Portal.UiTests/FB-049-dialog-debug-details.cs`

### Implementation of user history 3

- [X] T041 [US3] Add safe failure entries and partial-output handling for provider/streaming exceptions and quota block decisions in ZZXPH0Z
- [X] T042 [US3] Add safe parse-failure and rejected-envelope details for structured extraction in ZZXPH0Z
- [X] T043 [US3] Add safe parse-failure, schema-validation failure and merge-rejected details for appointment flow in `Portal/Services/Calendars/AppointmentDraftService.cs`
- [X] T044 [US3] Ensure that debug service exceptions are logged sanitized Serilog warning/error and not thrown out, in `Portal/Services/ChatSessions/ChatSessionDebugLogService.cs`
- [X] T045 [US3] Improve empty/restricted/error states Debug Panel without stack traces in ZZXPH0Z
- [X] T046 [US3] Verify that long `ContentText`, `RawProviderOutput` and `DetailsJson` do not create overlap/overflow in `Portal/wwwroot/css/style.css`

**Checkpoint**: US3 failure/empty/security diagnostics are coated and the UI remains stable.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, schema validation, security review and closeout backlog features.

- [X] T047 [P] Update actual commands and implementation verification results in `specs/FB-049-dialog-debug-details/quickstart.md`
- [X] T048 Check the absence of EF migrations and Code First schema workflow in `Portal` and `Database`; the task does not change files
- [X] T049 Check Database schema compare/sync plan for remote target DB: diff should add only `dbo.ChatSessionDebugLogEntries`, FK, indexes and optional constraints; the task does not change files
- [X] T050 Check cascade delete/retention together with `ChatSessions` after schema sync in the test database; the task does not change files
- [X] T051 Verify that `.env.example`, `Portal/.env.example` and `ChatWebApp/.env.example` have not received new secrets or unnecessary variables; the task does not change files
- [X] T052 Perform secret scan/debug payload review for `Portal/Services/ChatSessions/ChatSessionDebugPayloadSanitizer.cs`, `Portal/Services/ChatSessions/ChatSessionDebugLogService.cs` and new tests; task does not change files
- [X] T053 Build `dotnet build Portal.sln --no-restore`; the task does not change files
- [X] T054 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB049|StructuredData|AppointmentDraft|CalendarAppointment"; the task does not change files
- [X] T055 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d`; task does not change files
- [X] T056 Perform UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB049`; if the compose was raised only for the test, stop `docker compose -f Util/docker-compose.yml down`; the task does not change files
- [X] T057 Verify that `Portal.UiTests/FB-049-dialog-debug-details.cs` uses `Portal.UiTests/UiBrowserLauncher.cs` and does not call `playwright.Chromium.LaunchAsync(...)` directly; the task does not change files
- [X] T058 Check desktop/mobile layout, one click/expand access, empty state, restricted state, error state, long prompt/raw output blocks, no overlap and keyboard access on `Portal/Views/ChatSessions/Details.cshtml`; task does not change files
- [X] T059 Verify compliance with `docs/Portal-UI-Conventions.md` and adaptation of `UILib/project_detail.html`, `UILib/tabs_panels.html`, `UILib/widgets.html`, `UILib/code_editor.html` without copying demo dependencies; task does not change files
- [X] T060 After successful checks, update exactly item FB-049 with `[ ]` on `[x]` in `docs/Feature-Backlog.md`

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: Depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: Depends on Foundational; this is MVP and the first delivered increment.
- **US2 (Phase 4)**: Depends on Foundational; backend capture can be done after T014-T016, and full UI check deterministic entries uses Debug Panel from US1.
- **US3 (Phase 5)**: depends on US1 and relevant US2 paths for complete failure diagnostics.
- **Final Phase**: after selected user stories; backlog closeout only after successful checks.

## Parallel opportunities

### Setup

```text
T003, T004, T005, T006 can be performed in parallel: this is reading different reference/code/test files.
```

### Foundational

```text
T011 can be written in parallel with T012-ZT014 after matching SQL shape.
T013 can be written in parallel with T007-ZT010 if the redaction contract does not change the schema.
T016 can be written in parallel with T015 after the appearance of service contracts.
```

### US1

```text
T018, T019, T020 can be written in parallel.
T024 can be made in parallel with T021-T023.
T026 and T027 can be done in parallel after T024-T025.
```

### US2

```text
T029, T030, T031, T032 can be written in parallel.
T033, T034, T035 can be implemented in parallel after T014-T016.
```

### US3

```text
T038, T039, T040 can be written in parallel.
T041, T042, T043 can be implemented in parallel with different runtime components.
```

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete US1: LLM snapshot + owner-gated Debug Panel.
4. Perform backend/UI US1 checks and make sure that non-owner/non-pattern payload does not load.

### Incremental delivery

1. After the MVP add US2 deterministic capture and check structured/appointment/calendar paths.
2. Then add US3 failure/empty/security hardening.
3. In the final run build, backend tests, UI tests, schema compare/sync validation, secret review and backlog closeout.

## Independent verification criteria

- **US1**: debug-authorized owner sees persisted LLM snapshot on Details page after refresh; unauthorized viewer does not receive payload; entries do not live-update without reload.
- **US2**: deterministic components write entries with component, stage, decision, reason code, raw/parsed/merge details and safe JSON; entries are available in Debug Panel after refresh.
- **US3**: provider/parse/persistence failures are displayed as safe diagnostics; legacy sessions show empty state; secrets are not stored or rendered.

## Notes

- Do not add EF migrations, Code First schema workflow or runtime create-if-not-exists.
- Do not add SignalR/polling/live updates for the Debug Panel session.
- Do not change existing footer Runtime Debug Panel FB-038 to persistent source.
- Do not add a new UI framework, icon pack, frontend build pipeline, queues, microservices or background workers.
- No new environment variables are required; existing `ServiceDebugPanel__LoginPattern` is used.
