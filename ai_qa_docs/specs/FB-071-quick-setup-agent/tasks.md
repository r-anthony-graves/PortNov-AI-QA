# Tasks: Quick Setup Agent

**Input data**: Design documents from `specs/FB-071-quick-setup-agent/`
**Preconditions**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md)

**Tests**: the feature contains backend logic with branching, authorization, database, LLM contract parsing, transactional artifactFinalization and new UI navigation, so backend tests and Playwright UI tests are mandatory. Feature-specific PlaywrightTests should use `Portal.UiTests/UiBrowserLauncher.cs`.

**Observability**: raw Quick Setup dialogs are saved only in dedicated DB tables. Serilog/runtime logs must containsafe ids/status/failure codes/model name and artifact ids, but not raw message bodies, API keys, secrets, link passwords orexcess PII.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: The task can run in parallel after completion of the prerequisite phase because it modifies individual files or independent tests.
- **[Story]**: `US1`, `US2`, `US3`, `US4` correspond to user stories from [Zspec.md](spec.mdZ).
- Each task specifies the exact path to the file or expressly indicates `no file changes`.

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Prepare implementation without changing behavior and fix local benchmarks.

- [X] T001 Check final clarification decisions for Option C, System Templates only and raw transcript retention in specs/ZZXPH0ZZ/spec.md and specs/ZZXPH1ZZ/plan.md
- [X] T002 [P] Verify UI/navigation references before implementation to docs/Portal-UI-Conventions.md, UILib/layouts.html, UILib/chat_view.html, UILib/form_basic.html, UILib/form_wizard.html, UILib/notifications.html, ZChatWebApp/Pages/Link.cshtml and ChatWebApp/wwwroot/css/chat.css
- [X] T003 [P] Check existing artifact creation paths in Portal/Controllers/ChatsController.cs, Portal/Services/Chats/ActiveChatQuotaService.cs, Portal/Services/LinkMessages/LinkMessageTemplateService.cs, Portal/Services/ChatLinks/ChatLinkService.cs, Portal/Services/Calendars/CalendarSettingsService.cs and Portal/Services/Calendars/ChatTemplateCalendarSettingsService.cs
- [X] T004 Create a namespace/file skeleton for Quick Setup models and view DTOs in Portal/Models/QuickSetup/QuickSetupModels.cs and Portal/Models/QuickSetup/QuickSetupViewModels.cs
- [X] T005 [P] Create a service contract skeleton for Quick Setup orchestration in Portal/Services/QuickSetup/IQuickSetupServices.cs

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: Common database, EF, service base, DI, configuration and secure logging, without which user stories cannot be implemented independently.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T006 Add Quick Setup Conversations to Database/dbo/Tables/QuickSetupConversations.sql
- [X] T007 Add quick setup messages with raw body and sequence constraint to Database/dbo/Tables/QuickSetupConversationMessages.sql
- [X] T008 Enable QuickSetupConversations.sql and QuickSetupConversationMessages.sql in Database/Database.sqlproj without SQL users/logins/server ZZXPH2Z memberships
- [X] T009 Implement EF entities/enums for QuickSetupConversation and QuickSetupConversationMessage in Portal/Models/QuickSetup/QuickSetupModels.cs
- [X] T010 Sync DbSet, relationships, indexes, check constraints and rowversion mappings in Portal/Data/ApplicationDbContext.cs with Database/dbo/Tables/QuickSetupConversations.sql and Database/dbo/Tables/QuickSetupConversationMessages.sql
- [X] T011 Add schema/model consistency tests for new quick setup tables in Portal.Tests/QuickSetup/FB071_QuickSetupSchemaTests.cs
- [X] T012 Implement QuickSetupConversationService for start fresh, abandon previous non-terminal, owner-scoped load, raw message persistence and status/artifact metadata updates in Portal/Services/QuickSetup/QuickSetupConversationService.cs
- [X] T013 Add backend tests for conversation start/owner scoping/status transitions in Portal.Tests/QuickSetup/FB071_QuickSetupConversationServiceTests.cs
- [X] T014 Add QuickSetupLogEvents and safe logging helpers without raw message body logging in ZZXPH0Z
- [X] T015 Implement QuickSetupAgentSettingsResolver that reads the existing LiteLlm base URL/API key and QuickSetupAgent  Model fallback model, in Portal/Services/QuickSetup/QuickSetupAgentSettingsResolver.cs
- [X] T016 [P] Add QuickSetupAgent  Model=gpt-oss:120b-cloud to Portal/.env.example and Util/.env.portal.example without Quick Setup-specific API key/base URL variables
- [X] T017 [P] Add settings resolver tests for QuickSetupAgent  Model override/fallback and host/key reuse in Portal.Tests/QuickSetup/FB071_QuickSetupAgentSettingsTests.cs
- [X] T018 Implement shared response/request DTOs for UI contract in Portal/Models/QuickSetup/QuickSetupViewModels.cs
- [X] T019 Register Quick Setup services, settings resolver, HttpClient and orchestrator dependencies in ZZXPH0Z

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Open Quick Setup and select pre-made template (Priority: P1)

**Purpose**: the user opens `Quick Setup`, sees the required English initial message and the list of active System Templates,Select a non-calendar template, confirm the setup summary, and receive the created Chat Template plus default public link.

**Independent verification**: open `/QuickSetup`, select an active non-calendar System Template, make sure that beforeconfirmation artifacts are not created, after confirmation created template in the usual list `Chat Templates`, and the link shownOpens ChatWebApp.

### Tests / Verification for User History 1

- [X] T020 [P] [US1] Add backend tests for active System Templates only, UserPromptTemplates exclusion and template catalog unavailable state in Portal.Tests/QuickSetup/FB071_SelectedTemplateFlowTests.cs
- [X] T021 [P] [US1] Add backend tests for selected non-calendar template summary confirmation gate, no template-contentfollow-up behavior, transaction-aware finalization, no partial artifacts on link failure and exact default linkpayload: random identifier, reusable use, no open limit, no password protection, default active server/base URL andactive status in Portal.Tests/QuickSetup/FB071_SelectedTemplateFlowTests.cs
- [X] T022 [P] [US1] Add Playwright UI tests for sidebar order, initial message, template list, fixed-height panel, no attachment controls and selected template confirmation to Portal.UiTests/ZZXPH0ZZ.cs
- [X] T023 [US1] Manual desktop/mobile/empty/error state verification notes for selected-template flow in specs/ZZXPH0ZZ/quickstart.md

### Implementation of user history 1

- [X] T024 [US1] Implement GET /QuickSetup page start, active System Template loading and page view model population in Portal/Controllers/QuickSetupController.cs
- [X] T025 [ZUS1] Add `Quick Setup` navigation item immediately after `Dashboard` and before `Chat Templates` to Portal/Views/Shared/_Navigation.cshtmlZ
- [X] T026 [US1] Implement Razor page with `wrapper wrapper-content`, `ibox`, fixed-height transcript, initial assistant message and inline System Template options in Portal/Views/QuickSetup/Index.cshtml
- [X] T027 [US1] Add scoped quick setup chat panel styles based on ChatWebApp without attachment UI in Portal/wwwroot/css/style.css
- [X] T028 Implement composer/template ZZXPH2Z browser behavior with antiforgery-aware fetch in Portal/wwwroot/js/quick-setup.js
- [X] T029 [US1] Implement deterministic selected System Template draft builder and summary creation without LiteLLM call in Portal/Services/QuickSetup/QuickSetupAgentOrchestrator.cs
- [X] T030 [US1] Implement POST /QuickSetup/Template endpoint with owner scoping, active System Template validation and JSON QuickSetupTurnResponse in ZZXPH2Z
- [X] T031 Implement QuickSetupArtifactFinalizer non-calendar path using IActiveChatQuotaService.ILinkMessageTemplateService and IChatLinkService in one confirmation-gated EF transaction, making existing artifactservices transaction-aware under an ambient transaction where required in Portal/Services/QuickSetup/QuickSetupArtifactFinalizer.cs, Portal/Services/Chats/ActiveChatQuotaService.cs, Portal/Services/ChatLinks/ChatLinkService.cs, Portal/Services/Calendars/CalendarSettingsService.cs and Portal/Services/Calendars/ChatTemplateCalendarSettingsService.cs
- [X] T032 Implement QuickSetupPublicUrlBuilder for public URL snapshot from created ChatLink/server behavior in Portal/Services/QuickSetup/QuickSetupPublicUrlBuilder.cs
- [X] T033 Implement POST /QuickSetup/Confirm endpoint with confirmationToken validation, idempotent completed response and safe failure responses in Portal/Controllers/QuickSetupController.cs

**Checkpoint: US1 works independently: ready-made template flow creates a regular ChatTemplate and default link only after confirmation.

---

## Phase 4: User History 2 - Describe the desired chat and get custom template (Priority: P1)

**Purpose**: The user writes free-text requirements, the agent generates custom Chat Template using active System Templates as examples, shows a setup summary and creates artifacts only after confirmation.

**Independent verification**: Send custom description, follow-up if needed, confirm summary and check generated SystemPrompt with `### Dialog instructions ###` and `### Extraction rules ###` in the regular Chat Templates editor.

### Tests / Verification for User History 2

- [X] T034 [P] [US2] Add parser/contract tests for strict Quick Setup Agent JSON, required fields, safe invalid JSON failure and simple prompt markers in Portal.Tests/QuickSetup/FB071_QuickSetupAgentContractTests.cs
- [X] T035 [P] [US2] Add prompt builder tests for bounded active System Templates examples and no UserPromptTemplates/no secrets to Portal.Tests/QuickSetup/FB071_QuickSetupPromptBuilderTests.cs
- [X] T036 [P] [US2] Orchestra tests for custom follow-up, representative custom happy path within five usermessages plus one confirmation, ready for confirmation, no artifacts before confirmation and generated draft validationPortal.Tests/QuickSetup/FB071_CustomTemplateFlowTests.csZZZ
- [X] T037 [P] [US2] Add Playwright UI tests for custom description flow, concise follow-up, setup summary, confirmation and link rendering to Portal.UiTests/ZZXPH0ZZ.cs

### Implementation of user history 2

- [X] T038 Implement non-streaming LiteLLM-compatible QuickSetupAgentClient with JSON response format and safe timeout/failure mapping in Portal/Services/QuickSetup/QuickSetupAgentClient.cs
- [X] T039 QuickSetupPromptBuilder with active System Template examples, bounded context and English-only user-facing copy constraints in Portal/Services/QuickSetup/QuickSetupPromptBuilder.cs
- [X] T040 Implement QuickSetupAgentResponseParser with strict schema validation, dialogInitiator mapping and prompt marker validation in Portal/Services/QuickSetup/QuickSetupAgentResponseParser.cs
- [X] T041 [US2] Implement custom-description state machine in QuickSetupAgentOrchestrator for ask_followup/request_calendar_name/ready_for_confirmation/failed phases in Portal/Services/QuickSetup/QuickSetupAgentOrchestrator.cs
- [X] T042 [US2] Implement POST /QuickSetup/Message endpoint with empty-message validation, raw user message persistence, one LiteLLM call max per turn and JSON response in Portal/Controllers/QuickSetupController.cs
- [X] T043 [US2] Integrate generated custom draft fields with existing Chat Template validation defaults in Portal/Services/QuickSetup/QuickSetupArtifactFinalizer.cs
- [X] T044 [US2] Add recoverable assistant error responses for inference timeout, invalid model output and unavailable template catalog in Portal/Services/QuickSetup/QuickSetupAgentOrchestrator.cs
- [X] T045 [US2] Check existing Chat Templates editor compatibility for created custom templates and adjust only shared validation/default mapping if needed in Portal/Models/Chats/ChatTemplateViewModels.cs and Portal/Controllers/ChatsController.cs

**Checkpoint: US2 operates independently: custom flow generates a simple prompt-compatible ChatTemplate and default link only after confirmation.

---

## Phase 5: User History 3 - Create a calendar-backed template (Priority: P1)

**Purpose**: If the selected template or custom intention is explicitly calendar-backed, the agent only asks for `Calendar name`, then after confirmation creates Calendar with defaults, assignment and link.

**Independent verification**: Select/describe appointment-booking scenario, specify calendar name, confirm summary and check Calendar, ChatTemplateCalendarSetting, ChatTemplate and ChatLink.

### Tests / Verification for User History 3

- [X] T046 [P] [US3] Add backend tests for deterministic calendar intent detection and ambiguous follow-up language rejection in Portal.Tests/QuickSetup/FB071_CalendarFlowTests.cs
- [X] T047 [P] [US3] Add backend tests for calendar name validation, no artifacts before confirmation, default Calendar creation and ChatTemplate CalendarSetting assignment in Portal.Tests/QuickSetup/FB071_CalendarFlowTests.cs
- [X] T048 [P] [US3] Add Playwright UI tests for calendar-name-only flow, invalid name recovery, summary confirmation and Calendars visibility check to Portal.UiTests/ZZXPH0ZZ.cs

### Implementation of user history 3

- [X] T049 Implement QuickSetupCalendarIntentDetector for appointment/booking/scheduling/event/availability/reservation language in Portal/Services/QuickSetup/QuickSetupCalendarIntentDetector.cs
- [X] T050 [US3] Calendar intent detection for selected System Template and custom draft flows in Portal/Services/QuickSetup/QuickSetupAgentOrchestrator.cs
- [X] T051 Implement POST /QuickSetup/CalendarName endpoint with owner scoping, validation and raw calendar name message persistence in Portal/Controllers/QuickSetupController.cs
- [X] T052 [US3] Implement English assistant copy for calendar creation notice, `Calendar name` request and Calendars edit guidance in Portal/Services/QuickSetup/QuickSetupAgentOrchestrator.cs
- [X] T053 Implement calendar-backed finalization using ICalendarSettingsService.BuildCreateModel defaults and IChatTemplateCalendarSettingsService.SaveAsync in Portal/Services/QuickSetup/QuickSetupArtifactFinalizer.cs
- [X] T054 [US3] Implement default event title derived from Chat Template title for ChatTemplateCalendarSetting in ZZXPH1Z
- [X] T055 [US3] Process calendar validation/finalization failures with rollback, no partial artifacts under the shared finalization transaction and safe assistant error messages in Portal/Services/QuickSetup/QuickSetupArtifactFinalizer.cs

**Checkpoint: US3 operates independently: calendar-backed setup creates and links Calendar only after confirmation.

---

## Phase 6: User Story 4 - Save full dialog for analysis, but reset UI when leaving (Priority: P2)

**Purpose**: complete and abandoned Quick Setup dialogs are persisted raw for internal analysis, while visible UI state always resets on fresh open and is never resumed from analysis records.

**Independent verification**: Send partial dialog, leave and return, see the new initial state, then check persisted raw messages/status; repeat for completed dialog with artifact ids.

### Tests / Verification for User History 4

- [X] T056 [P] [US4] Add backend tests for raw full body persistence without PII masking/redaction/summarization in Portal.Tests/QuickSetup/FB071_QuickSetupTranscriptPersistenceTests.cs
- [X] T057 [P] [US4] Add backend tests for completed/abandoned status, artifact id metadata and no UI resume from persisted transcript in Portal.Tests/QuickSetup/FB071_QuickSetupTranscriptPersistenceTests.cs
- [X] T058 [P] [US4] Add Playwright UI tests for page-leave/reopen reset and no transcript resume behavior to Portal.UiTests/ZZXPH0ZZ.cs

### Implementation of user history 4

- [X] T059 [US4] Fresh GET behavior that abandons previous non-terminal owner conversations and starts new visible conversation in Portal/Services/QuickSetup/QuickSetupConversationService.cs
- [X] T060 Implement POST /QuickSetup/Abandon best-effort endpoint and client page lifecycle call in Portal/Controllers/QuickSetupController.cs and Portal/wwwroot/js/quick-setup.js
- [X] T061 Persist every visible user/assistant/system/action message with sequence, kind, raw body, metadata and timing in Portal/Services/QuickSetup/QuickSetupConversationService.cs
- [X] T062 Persist final completed metadata including CreatedChatTemplateId, CreatedCalendarId, CreatedChatLinkId and PublicUrlSnapshot in ZZXPH1Z
- [X] T063 Verify no ordinary Portal view exposes Quick Setup transcript analysis or resumes it in Portal/Views/QuickSetup/Index.cshtml and Portal/Controllers/QuickSetupController.cs

**Checkpoint**: US4 operates independently: raw dialogs retained in DB, UI state resets on page leave/fresh GET.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: UI conformance, schema validation, observability and closeout.

- [X] T064 Update specs/ZZXPH0ZZ/quickstart.md with actual commands, test results or documented blockers
- [X] T065 [P] Check that Portal/.env.example and Util/.env.portal.example contain QuickSetupAgent  Model=gpt-oss:120b-cloud and no QuickSetupAgent__ApiKey/QuickSetupAgent__BaseUrl
- [X] T066 Check for raw transcript bodies, secrets, API keys and link passwords in Serilog/runtime logs in Portal/Services/QuickSetup/QuickSetupLogEvents.cs, Portal/Services/QuickSetup/QuickSetupConversationService.cs, Portal/Services/QuickSetup/QuickSetupAgentClient.cs and Portal/Services/QuickSetup/QuickSetupArtifactFinalizer.cs
- [X] T067 App build `dotnet build Portal/Portal.csproj --no-restore`; do not use `dotnet build Portal.sln` as full-solution DB validation because Database.sqlproj requires Visual Studio MSBuild with SSDT; no file changes
- [X] T068 Perform focused backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter "FullyQualifiedName~FB071"|FullyQualifiedName~QuickSetup"`; no file changes
- [X] T069 Run Visual Studio MSBuild/SSDT validation `MSBuild.exe Portal.sln /restore:false` for Database.sqlproj/full solution or lock blocker in specs/ZZXPH1ZZ/quickstart.mdZ
- [X] T070 Check Database schema compare/sync plan against remote target DB: additive quick setup tables only, no data loss, no SQL users/logins/role memberships in Database/Database.sqlproj and specs/ZZXPH0ZZ/quickstart.md
- [X] T071 Check the availability of http://localhost:64921/Chats; if the Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d` and wait for /Chats; no file changes
- [X] T072 Run focused UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB 071"|FullyQualifiedName~QuickSetup"` and stop compose stack if it was started only for this run; no file changes
- [X] T073 Check no direct `playwright.Chromium.LaunchAsync(...)` outside Portal.UiTests/UiBrowserLauncher.cs in Portal.UiTests/ZZXPH1ZZ.cs
- [X] T074 Check UI manually against docs/Portal-UI-Conventions.md and UILib/layouts.html, UILib/chat_view.html, UILib/form_basic.html, UILib/form_wizard.html, UILib/notifications.html for desktop/mobile, empty state,error state, no overlap, keyboard access and no copied demo dependencies; no file changes
- [X] T075 Check navigation/layout/sidebar/topbar behavior and default route preservation in Portal/Views/Shared/_Navigation.cshtml, Portal/Views/QuickSetup/Index.cshtml and Portal/Program.cs
- [X] T076 After successful checks, update only item FB-071 from `[ ]` to `[x]` in docs/Feature-Backlog.md; if blocker remains, leave `[ ]` and document blocker in specs/ZZXPH4ZZ/quickstart.mdZ

---

## Dependencies and implementation

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundational; gives the MVP path via selected System Template, UI shell, confirmation and link.
- **US2 (Phase 4)**: depends on Foundational and reuses US1 UI/confirmation/finalizer; may run after US1 UI shell exists.
- **US3 (Phase 5)**: depends on Foundational and reuses ZZXPH1ZZ/ZZXPH2ZZ draft/summary/finalizer paths; calendar-backed flow can be implemented after base confirmation path.
- **US4 (Phase 6)**: depends on Foundational; can be completed after US1 to verify reset/persistence for both partial and completed conversations.
- **Final phase.**: After the selected amount of user stories.

## Parallel Opportunities

- **Setup**: T002, T003, T004 and T005 can run in parallel after T001.
- **Foundational**: T011, T013, T014, T015, T016 and T017 can run in parallel after T006-T010 are clear enough for test/model names.
- **US1**: T020, T021 and T022 can be authored in parallel; T026/T027/T028 can run in parallel after T024/T025 establish page/model contracts.
- **US2**: T034, T035, T036 and T037 can be authored in parallel; T038/T039/T040 can run in parallel before T041 integrates them.
- **US3**: T046, T047 and T048 can be authored in parallel; T049 can run in parallel with T051 after controller contracts exist.
- **US4**: T056, T057 and T058 can be authored in parallel; T060 client endpoint work can run after T059 service behavior is known.

## Parallel Execution Examples

```text
# US1 tests in parallel
T020 Portal.Tests/QuickSetup/FB071_SelectedTemplateFlowTests.cs
T021 Portal.Tests/QuickSetup/FB071_SelectedTemplateFlowTests.cs
T022 Portal.UiTests/FB-071-quick-setup-agent.cs

# US2 contract and UI tests in parallel
T034 Portal.Tests/QuickSetup/FB071_QuickSetupAgentContractTests.cs
T035 Portal.Tests/QuickSetup/FB071_QuickSetupPromptBuilderTests.cs
T036 Portal.Tests/QuickSetup/FB071_CustomTemplateFlowTests.cs
T037 Portal.UiTests/FB-071-quick-setup-agent.cs

# US3 calendar coverage in parallel
T046 Portal.Tests/QuickSetup/FB071_CalendarFlowTests.cs
T047 Portal.Tests/QuickSetup/FB071_CalendarFlowTests.cs
T048 Portal.UiTests/FB-071-quick-setup-agent.cs
```

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1.
4. Check US1 independently: selected non-calendar System Template -> setup summary -> confirmation -> ChatTemplate -> default public link.

### Incremental delivery

1. US2 custom-description generation without breaking US1 confirmation/finalization.
2. Add US3 calendar-backed path using the same confirmation/finalization contract.
3. US4 ZZXPH1Z behavior across partial and completed conversations.
4. Perform final build/tests/schema/UI verification and close FB-071 in docs/Feature-Backlog.md only after all required checks pass.

## Independent Test Criteria

- **US1**: `/QuickSetup` shows required English message and active System Templates only; selecting non-calendar System Template creates no artifacts before confirmation and creates editable ChatTemplate plus one link after confirmation.
- **US2**: free-text custom description produces validated simple prompt draft, shows confirmation, creates no artifacts before confirmation and creates editable ChatTemplate plus one link after confirmation.
- **US3**: clear calendar intent asks only for `Calendar name`, validates it, shows confirmation, then creates Calendar/default assignment/template/link after confirmation.
- **US4**: raw transcript messages persist indefinitely without redaction, but fresh open never resumes prior visible dialog and marks previous non-terminal conversation abandoned.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not introduce Quick Setup-specific LiteLLM host/key settings.
- Do not list or prompt with `UserPromptTemplates`.
- Do not create artifacts before in-chat setup summary confirmation in any flow.
- Do not render attachment buttons, file inputs or drag/drop upload controls in Quick Setup.
- Do not expose Quick Setup transcript analysis in ordinary Portal user-facing UI for FB-071.
- Do not log raw message bodies even though they are stored raw in dedicated DB transcript tables.
