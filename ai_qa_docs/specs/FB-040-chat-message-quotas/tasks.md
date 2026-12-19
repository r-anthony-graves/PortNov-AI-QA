# Tasks: Chat and SMS message quotas

**Input data**: Design documents from `/specs/FB-040-chat-message-quotas/`  
**Preconditions**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/quota-runtime-contract.md](contracts/quota-runtime-contract.md), [quickstart.md](quickstart.md)

**Tests**: The feature changes the backend logic with data access, quota validation, concurrency/idempotency and user-visible ChatWebApp blocked state.  
**Observability**: Serilog-tasks are required for quota allowed/blocked/consumed, configuration errors, idempotency, concurrency and check the absence of PII/secrets in the logs. Runtime service debug panel is not used.  
No new pages, navigation entries, forms, tables, modals, tabs or UILib-backed layout decisions; ChatWebApp uses the existing inline error/block state and disabled composer.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story (`US1`, `US2`, `US3`, `US4`)
- The description specifies the exact path to the file or explicitly states "no file changes"

## Phase 1: Setup

**Appointment**: Capture the starting context without changing behavior.

- [X] T001 Verify that the current branch `FB-040-chat-message-quotas` and the working tree are clean before implementing through `git status --short --branch` without changing files
- [X] T002 Verify that consistent clarification answers are saved in `specs/FB-040-chat-message-quotas/spec.md` and there are no unresolved clarification markers without changing files
- [X] T003 Verify that constitution gates and Database/UI/test constraints are reflected in `specs/FB-040-chat-message-quotas/plan.md` without changing files
- [X] T004 [P] Verify runtime contract with implementation tasks in `specs/FB-040-chat-message-quotas/contracts/quota-runtime-contract.md` without changing files

---

## Phase 2: Foundational

**Appointment**: A common quota/database/test framework that blocks all user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T005 [P] Add quota keys `MonthlyChatLinkSends`, `MonthlySmsMessages` and source type constants for FB-040 in `Portal/Services/Quotas/QuotaContracts.cs`
- [X] T006 [P] Add idempotency schema protection for non-null source ids to ZZXPH0Z
- [X] T007 Update tariff seed rows for `MonthlyChatLinkSends`, `MonthlySmsMessages` and Free `Attachments = 0` in `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T008 [P] Update quota seed/test helpers for new keys and Free attachments in ZZXPH0Z
- [X] T009 [P] Update settings seed/test helpers for new limits/capabilities in `Portal.Tests/Settings/SettingsTestData.cs`
- [X] T010 [P] Add schema tests for `UX_QuotaUsageEvents_Source` and seed keys to `Portal.Tests/Quotas/QuotaSchemaTests.cs`
- [X] T011 [P] Add quota decision/assignment tests for `MonthlyChatLinkSends` and `MonthlySmsMessages` in `Portal.Tests/Quotas/QuotaDecisionTests.cs`
- [X] T012 Add idempotent consume tests for `(UserId, QuotaKey, SourceType, SourceId)` repeat in `Portal.Tests/Quotas/QuotaConsumeTests.cs`
- [X] T013 Add mandatory overage consume tests for permitted `MonthlyMessages` AI reply and ban overage for other keys in `Portal.Tests/Quotas/QuotaConsumeTests.cs`
- [X] T014 Extend `IQuotaService` contract by method or equivalent for idempotent/overage consume in `Portal/Services/Quotas/IQuotaService.cs`
- [X] T015 Implement idempotent consume and narrowly scoped accepted-overage consume in ZZXPH0Z
- [X] T016 Add sanitized serilog logging for idempotent, overage, configuration error and concurrency paths in `Portal/Services/Quotas/QuotaService.cs`
- [X] T017 Verify that EF migrations are not added and `ApplicationDbContext` does not diverge from `Database` objects in `Portal/Data/ApplicationDbContext.cs` without changing files

**Checkpoint**: new quota keys available, seed/schema reflect limits, quota service supports idempotency/overage.

---

## Phase 3: User Story 1 - Open Chat Messages Write Off Monthly Quotas (Priority: P1)

**Purpose**: `MonthlyMessages` is debited for client/assistant/operator/system messages inside the open chat, and the exhaustion of the quota blocks further sending with a clear ChatWebApp notification.  
**Independent verification**: Assign the user a small `MonthlyMessages`, open multiple parallel chat sessions, send messages, receive an AI reply, check usage, overage boundary and disabled composer in all sessions.

### Testing/testing for US1

- [X] T018 [P] [US1] Add tests for session start/opening message consume and exhausted-before-start block to `Portal.Tests/ChatSessions/ChatSessionServiceTests.cs`
- [X] T019 [P] [US1] Add tests for client message consume, max-message validation without consume and quota block in `Portal.Tests/ChatSessions/ChatSessionServiceTests.cs`
- [X] T020 [P] [US1] Add tests for AI reply, initial question and completion message consume in `Portal.Tests/ChatAi/ChatOrchestrationStreamingTests.cs`
- [X] T021 [P] [US1] Add tests for mandatory AI reply overage, no duplicate consume on retry, exhausted follow-up block and multiple parallel `ChatSession` ids at the limit boundary in `Portal.Tests/ChatAi/ChatOrchestrationBoundaryTests.cs`
- [X] T022 [P] [US1] Add tests for operator message quota consume/block to paused bot mode in `Portal.Tests/ChatSessions/ChatSessionOperatorTests.cs`
- [X] T023 [P] [US1] Add Playwright UI tests for quota exhausted notification, disabled input/send/attachment buttons and readable transcript to `Portal.UiTests/FB-040-chat-message-quotas.cs`
- [X] T024 [P] [US1] Add Playwright UI test for multiple parallel ChatWebApp sessions with different `ChatSession` ids, where all open clients get blocked state after boundary exchange, in `Portal.UiTests/FB-040-chat-message-quotas.cs`

### Implementation of US1

- [X] T025 [US1] Add block reason `QuotaExhausted` and quota-exhausted response fields/events to `Portal/Models/ChatSessions/ChatSessionContracts.cs`
- [X] T026 [US1] Implement `IQuotaService` into `ChatWebApp/Services/ChatSessions/ChatSessionService.cs` and atomically write off `MonthlyMessages` for opening/system message when creating an active session with rollback session/message/usage for a local save error
- [X] T027 [US1] Block active session creation with exhausted `MonthlyMessages` until session/opening message is saved in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T028 [US1] Atomically write off `MonthlyMessages` for non-stream fallback client messages while saving accepted client message and do not debit invalid/empty/max-length rejects to `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T029 [US1] Implement `IQuotaService` into `Portal/Services/ChatAi/ChatOrchestrationService.cs` and atomically debit `MonthlyMessages` for accepted client message to AI orchestration together with saving message/source id
- [X] T030 [US1] Atomically write off `MonthlyMessages` for normal assistant reply, initial question reply and completion/system message together with saving the corresponding chat message in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T031 [US1] Implement mandatory AI response overage only for already accepted boundary client message in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T032 [US1] Mark session blocked after quota exhaustion and save safe message state in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T033 [US1] Add realtime notification contract for blocked client session to `Portal/Services/ChatSessions/ChatSessionDashboardContracts.cs`
- [X] T034 [US1] Send blocked notification from Portal to ChatWebApp for operator/AI quota exhaustion in `Portal/Services/ChatSessions/ChatWebAppRealtimeNotificationClient.cs`
- [X] T035 [US1] Process the blocked realtime event and send it to all client session subscribers in `ChatWebApp/Services/ChatWebAppRealtimeEventService.cs`
- [X] T036 [US1] Client SignalR handler for blocked event and disabled composer in ZZXPH0Z
- [X] T037 [US1] Stream event handling for quota exhausted message and disabled composer in `ChatWebApp/Pages/Link.cshtml`
- [X] T038 [US1] Update Razor Page handlers to exhausted stream/post response returns safe blocked state to `ChatWebApp/Pages/Link.cshtml.cs`
- [X] T039 [US1] Atomically debit `MonthlyMessages` for operator messages along with saving operator message and block operator send when exhausted quota in `Portal/Services/ChatSessions/ChatSessionOperatorService.cs`
- [X] T040 [US1] Add sanitized logs for chat message quota allowed/blocked/consumed and no transcript bodies in `Portal/Services/ChatAi/ChatOrchestrationService.cs`

**Checkpoint: US1 is functional and verifiable independently.

---

## Phase 4: User Story 2 - Attachments are counted as message expense and are not available on Free (Priority: P1)

**Purpose**: Free does not accept new attachments, and Basic/Gold attachments spend `MonthlyMessages`.  
**Independent verification**: assign Free and check the upload lock; assign Basic/Gold, download the attachment and check the use of `MonthlyMessages`.

### Testing/testing for US2

- [X] T041 [P] [US2] Add tests for Free attachment disabled, Basic/Gold consume and exhausted `MonthlyMessages` block to `Portal.Tests/Attachments/ChatSessionAttachmentQuotaTests.cs`
- [X] T042 [P] [US2] Update attachment test doubles to check quota key/source type/source id in `Portal.Tests/Attachments/AttachmentTestDoubles.cs`
- [X] T043 [P] [US2] Add Playwright UI test for Free attachment safe failure and no uploaded item in ZZXPH0Z
- [X] T044 [P] [US2] Add Playwright UI test for attachment button disabled after chat quota exhaustion in `Portal.UiTests/FB-040-chat-message-quotas.cs`

### Implementation of US2

- [X] T045 [US2] Change upload flow: check `Attachments`, then `MonthlyMessages`, then save attachment and usage with `ChatAttachment` source id in `Portal/Services/Attachments/ChatSessionAttachmentService.cs`
- [X] T046 [US2] Guarantee rollback/no metadata/no binary/no usage for rejected attachment upload in `Portal/Services/Attachments/ChatSessionAttachmentService.cs`
- [X] T047 [US2] Return safe exhausted message to attachment quota block and save existing Free-safe text to `Portal/Services/Attachments/AttachmentContracts.cs`
- [X] T048 [US2] Disable attachment button in ChatWebApp blocked/quota exhausted state in `ChatWebApp/Pages/Link.cshtml`
- [X] T049 [US2] Add sanitized logs for attachment capability block, quota block, consumed and storage failure without file contents in `Portal/Services/Attachments/ChatSessionAttachmentService.cs`

**Checkpoint: US2 is functional and verifiable independently.

---

## Phase 5: User Story 3 - Sending Chat Links Separated from Chat Messages (Priority: P2)

**Purpose**: sending a chat link consumes `MonthlyChatLinkSends` and is not mixed with `MonthlyMessages`.  
**Independent verification**: Send a chat link via Portal and make sure that the use of event/counter is created using `MonthlyChatLinkSends`, and the old `MonthlyMessages` link-send history is not portable.

### Testing/testing for US3

- [X] T050 [P] [US3] Update link delivery tests so that check/consume uses `MonthlyChatLinkSends` and `ChatLinkSend`, in `Portal.Tests/LinkMessages/FB014_LinkMessageDeliveryServiceTests.cs`
- [X] T051 [P] [US3] Update recording quota assertions for link-send source id and new key in `Portal.Tests/LinkMessages/FB014_LinkMessageTestData.cs`
- [X] T052 [P] [US3] Update Portal UI test seed for `MonthlyChatLinkSends` in `Portal.UiTests/FB-014-send-link-templates.cs`

### Implementation of US3

- [X] T053 [ZUS3] Replace `QuotaKeys.MonthlyMessages` with `QuotaKeys.MonthlyChatLinkSends` for link-send precheck/consume and atomically link local link-send record with usage event in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`
- [X] T054 [ZUS3] Rename source type `LinkSend` to `ChatLinkSend` for new events without rewriting old history in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`
- [X] T055 [US3] Update user-facing quota copy from monthly message to chat-link-send quota in ZZXPH0Z
- [X] T056 [ZUS3] Update local documentation to separate `MonthlyMessages` and `MonthlyChatLinkSends` into `specs/FB-004-tariffs-quotas/contracts/quota-service-contract.md`

**Checkpoint: US3 is functional and verifiable independently.

---

## Phase 6: User Story 4 - SMS has capability and monthly quota (Priority: P2)

**Purpose**: SMS is only available on `SmsSending` and within `MonthlySmsMessages`: Basic 50, Gold 200.  
**Independent verification**: Basic sends 50 SMS, 51 is blocked; Gold sends 200 SMS, 201 is blocked; provider-rejected-before-accepted does not debit usage.

### Testing/testing for US4

- [X] T057 [P] [US4] Add tests for Free SMS capability block and Basic 50/51 boundary to `Portal.Tests/LinkMessages/FB014_LinkMessageDeliveryServiceTests.cs`
- [X] T058 [P] [US4] Add tests for Gold 200/201 boundary and no consume on provider rejected before accepted in `Portal.Tests/LinkMessages/FB014_LinkMessageDeliveryServiceTests.cs`
- [X] T059 [P] [US4] Update link message test data to Basic/Gold have `MonthlySmsMessages`, in `Portal.Tests/LinkMessages/FB014_LinkMessageTestData.cs`

### Implementation of US4

- [X] T060 [ZUS4] Add SMS quantity precheck `MonthlySmsMessages` near `SmsSending` capability to `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`
- [X] T061 [ZUS4] Write off `MonthlySmsMessages` as 1 accepted/submitted SMS send from source type `SmsSend` and atomically save accepted local SMS state together with usage event in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`
- [X] T062 [US4] Ensure that provider/local rejected-before-accepted SMS does not create a `MonthlySmsMessages` usage event in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`
- [X] T063 [US4] Atomically save both usage facts for SMS chat-link send: `MonthlyChatLinkSends` and `MonthlySmsMessages`, rolling back both usage events in case of local error and without spending `MonthlyMessages`, in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`
- [X] T064 [US4] Update safe user-facing messages for SMS capability/quantity block in ZZXPH0Z
- [X] T065 [US4] Add sanitized logs for SMS quota allowed/blocked/consumed without recipient/provider secrets to `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`

**Checkpoint: US4 is functional and verifiable independently.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, documentation and closeout.

- [X] T066 Update `specs/FB-040-chat-message-quotas/quickstart.md` with actual commands and results of backend/UI/schema inspections
- [X] T067 [P] Check the absence of new EF migrations and Code First schema workflow in the repository via `rg-files | rg "Migrations" without changing files
- [X] T068 [P] Check no secrets, connection strings, SMS recipients, transcripts and attachment contents in the new logs/source changes via 'rg -n' Secret|Password|RecipientNormalized|RenderedBody|Transcript: Portal ChatWebApp Portal.Tests' without changing files
- [X] T069 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Quota"|FullyQualifiedName~LinkMessage|FullyQualifiedName~Attachment|FullyQualifiedName~ChatSession|FullyQualifiedName~ChatOrchestration without changing files
- [X] T070 Perform a minimum build of `dotnet build Portal.sln` or fix SSDT/Database.sqlproj blocker in `specs/FB-040-chat-message-quotas/quickstart.md`
- [X] T071 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d` without changing files
- [X] T072 Run UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB 040"|FullyQualifiedName ~FB040" without changing files
- [X] T073 If the compose was raised only for UI tests, stop `docker compose -f Util/docker-compose.yml down` without changing the files.
- [X] T074 Verify that all Playwright tests run browser via `Portal.UiTests/UiBrowserLauncher.cs`, and feature-specific tests do not call `playwright.Chromium.LaunchAsync(...)` directly through `rg -n "Chromium\\.LaunchAsync" Portal.UiTests` without changing files
- [X] T075 Check Database schema compare/sync plan for remote target database and no deletion of old ZZXPH0ZZ/attachments without changing files
- [X] T076 Check post-sync rows for `MonthlyMessages`, `MonthlyChatLinkSends`, `MonthlySmsMessages`, `Attachments`, `SmsSending` over SQL from `specs/FB-040-chat-message-quotas/quickstart.md` without changing files
- [X] T077 Check ChatWebApp desktop/mobile quota exhausted UI: disabled message input, Send button, attachment button, readable transcript, no overlap in `ChatWebApp/Pages/Link.cshtml`
- [X] T078 Check compliance with `docs/Portal-UI-Conventions.md`; there are no new Portal navigation/layout/UILib changes, so UILib examples remain not applicable without changing files
- [X] T079 After successful checks, update only the `FB-040` string from `[ ]` to `[x]` in `docs/Feature-Backlog.md`
- [X] T080 Create the final commit FB-040 with all associated changes to branch `FB-040-chat-message-quotas` without changing files

---

## Dependencies and implementation

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundational; MVP for chat runtime quota.
- **US2 (Phase 4)**: depends on Foundational; can run parallel to US1 after T005-T017, but ultimately depends on the general blocked state from US1 for disabled composer.
- **US3 (Phase 5)**: depends on Foundational; can run parallel to ZZXPH1ZZ/ZZXPH2ZZ after new quota keys.
- **US4 (Phase 6)**: Depends on Foundational and partly on US3 because SMS chat-link send must consume `MonthlyChatLinkSends` and `MonthlySmsMessages`.
- **Final phase.**: After the selected amount of user stories.

## Parallel opportunities

```text
# After Setup, you can start independent foundation tasks in parallel:
T005, T006, T008, T009, T010, T011

# After Foundation, you can write US1 tests in parallel:
T018, T019, T020, T021, T022, T023, T024

# After Foundation, you can write ZZXPH0ZZ/ZZXPH1ZZ/ZZXPH2ZZ tests in parallel:
T041, T042, T043, T044, T050, T051, T052, T057, T058, T059

# After the implementation of user stories, you can simultaneously perform part of the final checks:
T066, T067, T068, T074
```

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete US1 because it closes the main meaning of `MonthlyMessages`.
4. Test US1 independently backend and UI tests.

### Incremental delivery

1. Foundation: quota keys, seed, idempotency, overage contract.
2. P1: US1 chat messages, then US2 attachments.
3. P2: US3 chat-link sends naming/quota, then US4 SMS quantity.
4. Final build/test/UI/schema checks and then Feature Backlog closeout.

## Independent Test Criteria

- **US1**: Small `MonthlyMessages` allows client message and mandatory AI response at the border, then ChatWebAppdisplays exhausted notification and blocks new sends in all parallel client sessions with different `ChatSession` ids.
- **US2**: Free attachment upload is blocked without metadata/binary/usage; Basic/Gold upload creates attachment and one `MonthlyMessages` usage event.
- **US3**: Portal send-link creates usage on ZZXPH0ZZ/ZZXPH1ZZ, not on `MonthlyMessages`.
- **US4**: Basic 51 SMS and Gold 201 SMS are blocked before provider send; rejected-before-accepted SMS does not debit quota.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack, frontend build pipeline, microservice, queue or external workflow engine.
- Runtime service debug panel is not used; Serilog and quota ledger are sufficient for diagnosis.
- Historical `MonthlyMessages` events from the old `LinkSend` remain audit history and are not portable.
- The backlog feature is considered complete only after successful checks and updates to `docs/Feature-Backlog.md` item `FB-040` on `[x]`.
