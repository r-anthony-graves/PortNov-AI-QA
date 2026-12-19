# Tasks: Hybrid mode of the operator

**Input**: design documents from `/specs/FB-011-hybrid-operator-mode/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: FB-011 contains backend logic with branching, authorization, state transitions, data access and newUI functionality, so tasks include `Portal.Tests` and feature-specific Playwright UI tests in `Portal.UiTests/FB-011-hybrid-operator-mode.cs`.

**Organization: Tasks are grouped by user story so that each story can be implemented and verified independently after a common foundation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`,...)
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose: Prepare a feature-specific structure without changing behavior.

- [X] T001 Check active feature metadata and no unresolved clarifications in `specs/FB-011-hybrid-operator-mode/spec.md`
- [X] T002 Check Constitution Check and SignalR/Database solutions in `specs/FB-011-hybrid-operator-mode/plan.md`
- [X] T003 [P] Create placeholder test class for backend operator tests in `Portal.Tests/ChatSessions/ChatSessionOperatorTests.cs`
- [X] T004 [P] Create a placeholder feature-specific Playwright test class in `Portal.UiTests/FB-011-hybrid-operator-mode.cs` with browser launch via `Portal.UiTests/UiBrowserLauncher.cs`
- [X] T005 [P] Create an empty SignalR client asset for FB-011 in `Portal/wwwroot/js/chat-session-realtime.js`
- [X] T006 [P] Create files for SignalR hub and internal event endpoint in `Portal/Hubs/ChatSessionHub.cs` and `Portal/Controllers/ChatSessionRealtimeEventsController.cs`
- [X] T007 [P] Create files for ChatWebApp client SignalR hub, internal event service and client script in `ChatWebApp/Hubs/ChatClientSessionHub.cs`, `ChatWebApp/Services/ChatWebAppRealtimeEventService.cs` and `ChatWebApp/wwwroot/js/chat-client-session-realtime.js`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose: A common framework that blocks user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T008 Update `Database/dbo/Tables/ChatMessages.sql` by adding sender role `Operator = 4` to `CK_ChatMessages_SenderRole`
- [X] T009 Update `Database/dbo/Tables/ChatSessions.sql` by adding `BotControlState`, `BotPausedUtc`, `BotPausedByUserId`, `BotResumedUtc`, `BotResumedByUserId`, default/check constraints and backfill-safe defaults
- [X] T010 Synchronize `ChatMessageSenderRole`, new `ChatSessionBotControlState` and pause/resume properties in `Portal/Models/ChatSessions/ChatSessionModels.cs`
- [X] T011 Sync EF Core mapping for operator sender role and bot control fields in ZZXPH0Z
- [X] T012 Add/update schema alignment tests for `ChatMessages.sql` and `ChatSessions.sql` in `Portal.Tests/ChatSessions/ChatSessionOperatorTests.cs`
- [X] T013 SignalR services, HttpClient dependencies and map hub route `/hubs/chat-sessions` in `Portal/Program.cs` without changing the default MVC route
- [X] T014 SignalR services, internal event service, protected minimal API `POST /internal/operator-message-events` and map hub route `/hubs/client-chat-sessions` in `ChatWebApp/Program.cs` without changing existing public chat routes
- [X] T015 Implement authenticated owner/session group skeleton in `Portal/Hubs/ChatSessionHub.cs`
- [X] T016 Create realtime payload/view model types for online rows, transcript messages and operator state in `Portal/Models/ChatSessions/ChatSessionDashboardViewModels.cs`
- [X] T017 Create interfaces for operator service, internal event service and realtime notifier in `Portal/Services/ChatSessions/ChatSessionOperatorService.cs`
- [X] T018 Create owner-scoped realtime notifier skeleton on SignalR in `Portal/Services/ChatSessions/ChatSessionRealtimeNotifier.cs`
- [X] T019 Register `IChatSessionOperatorService`, internal event service, `IChatSessionRealtimeNotifier`, `ChatWebAppRealtimeNotificationClient` and `PortalRealtimeNotificationClient` dependencies in `Portal/Program.cs` and `ChatWebApp/Program.cs`
- [X] T020 Add Serilog event constants for FB-011 online/operator/internal notification events in `Portal/Services/ChatSessions/ChatSessionOperatorLogEvents.cs`
- [X] T021 Add shared UI hooks for confirmation/notifications consumption without native confirm/alert to `Portal/Views/ChatSessions/Details.cshtml`
- [X] T022 Update `Portal/.env.example`, `ChatWebApp/.env.example`, `Util/.env.portal.example` and `Util/.env.chatwebapp.example` with `PortalRealtime__*` and `ChatWebAppRealtime__*` variables with secure placeholders without real secrets

**Checkpoint**: Database/EF model, DI, hub route, payload types and logging skeleton ready, user stories can be implemented.

---

## Phase 3: User Story 1 - See new sessions online (Priority: P1)

**Goal**: The user keeps the `Sessions` list open and sees new sessions/activity updates without reload.

**Independent Test**: Open `Sessions` by the owner, create a session via ChatWebApp link, make sure the row appears and updates without reload; no other session appears.

### Tests / Verification for User Story 1

- [X] T023 [P] [US1] Add backend tests for owner-scoped list row payloads and foreign-session exclusion in ZZXPH0Z
- [X] T024 [P] [US1] Add Playwright test for online appearance of new sessions in list in `Portal.UiTests/FB-011-hybrid-operator-mode.cs`
- [X] T025 [P] [US1] Add Playwright test for row activity/status/message count update without reload to ZZXPH0Z

### Implementation for User Story 1

- [X] T026 [US1] Add online row snapshot query method to `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`
- [X] T027 [US1] Implement owner group connection and list subscription behavior in ZZXPH0Z
- [X] T028 [US1] Implement `sessionUpserted` and `sessionActivityChanged` notifications in `Portal/Services/ChatSessions/ChatSessionRealtimeNotifier.cs`
- [X] T029 [US1] Call the protected Portal internal notification client after session creation in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T030 [US1] Add data attributes and compact bot/operator state placeholder to `Portal/Views/ChatSessions/Index.cshtml`
- [X] T031 [US1] Implement client-side list row upsert/activity update/reconnect warning in `Portal/wwwroot/js/chat-session-realtime.js`
- [X] T032 [US1] Connect `chat-session-realtime.js` and SignalR browser client to `Portal/Views/ChatSessions/Index.cshtml`
- [X] T033 [US1] Add Serilog logging to list realtime connect/update/reconnect events in `Portal/Hubs/ChatSessionHub.cs`

**Checkpoint**: US1 operates independently: the `Sessions` list receives new owned sessions and activity updates online without reload.

---

## Phase 4: User Story 2 - Watch an active session in real time (Priority: P1)

**Goal**: The owner watches session detail and sees new client/AI/operator messages without reload.

**Independent Test**: Open session detail in Portal and ChatWebApp as a client, send a client message, make sureMessage appears in detail transcript without reload and without data leak for someone else's user.

### Tests / Verification for User Story 2

- [X] T034 [P] [US2] Add backend tests for session subscription ownership and transcript payload mapping
- [X] T035 [P] [US2] Playwright test for realtime transcript update after client message
- [X] T036 [P] [US2] Add Playwright test for forbidden direct session subscription/detail URL without disclosure in `Portal.UiTests/FB-011-hybrid-operator-mode.cs`

### Implementation for User Story 2

- [X] T037 [US2] Add transcript message DTO mapping for client/assistant/system/operator messages in `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`
- [X] T038 Implement ZZXPH0ZZ/ZZXPH1ZZ ownership checks in `Portal/Hubs/ChatSessionHub.cs`
- [X] T039 [US2] Implement ZZXPH0Z notifications for session groups in `Portal/Services/ChatSessions/ChatSessionRealtimeNotifier.cs`
- [X] T040 [US2] Call the protected Portal internal notification client after client message append in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T041 [US2] Call realtime notifier after assistant/completion messages in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T042 [US2] Add details transcript data hooks and realtime state indicator to `Portal/Views/ChatSessions/Details.cshtml`
- [X] T043 [US2] Implement client-side detail transcript append/idempotency/reconnect behavior in `Portal/wwwroot/js/chat-session-realtime.js`
- [X] T044 [US2] Connect realtime script and session subscription metadata to `Portal/Views/ChatSessions/Details.cshtml`
- [X] T045 [US2] Protected internal event endpoint validation and DB-backed SignalR publish in ZZXPH0Z
- [X] T046 [US2] Implement `PortalRealtimeNotificationClient` with shared secret/signature and safe retry/logging in `ChatWebApp/Services/PortalRealtimeNotificationClient.cs`
- [ ] T047 [US2] Add backend tests for internal notification auth, invalid signature and DB-backed snapshot publish in `Portal.Tests/ChatSessions/ChatSessionOperatorTests.cs`

**Checkpoint**: US2 operates independently: owned session detail receives transcript updates online without reload.

---

## Phase 5: User Story 3 - Pause the bot and write manually (Priority: P1)

**Goal: The owner pauses the bot, after which client messages are saved, the AI does not respond, and the operator can write manually.

**Independent Test**: pause active session, send client message, verify no new AI run/reply, send operator message and see it in Portal and ChatWebApp transcript.

### Tests / Verification for User Story 3

- [X] T048 [P] [US3] Add backend tests for pause state transition, audit fields and already-streaming behavior in `Portal.Tests/ChatSessions/ChatSessionOperatorTests.cs`
- [X] T049 [P] [US3] Backend tests for AI skipped while paused in `Portal.Tests/ChatAi/ChatOrchestrationOperatorPauseTests.cs`
- [X] T050 [P] [US3] Add backend tests for operator message validation, max length and sequence allocation in `Portal.Tests/ChatSessions/ChatSessionOperatorTests.cs`
- [X] T051 [P] [US3] Playwright test for pause bot and enable operator form flow
- [X] T052 [P] [US3] Playwright test for operator message appears in Portal detail and already-open ChatWebApp transcript without reload
- [ ] T053 [P] [US3] Add backend tests for Portal-to-ChatWebApp internal notification auth, invalid signature and DB-backed client transcript publish in `Portal.Tests/ChatSessions/ChatSessionOperatorTests.cs`

### Implementation for User Story 3

- [X] T054 Implement `PauseBotAsync` and paused-state validation in `Portal/Services/ChatSessions/ChatSessionOperatorService.cs`
- [X] T055 [US3] Implement `SendOperatorMessageAsync` with ownership, paused-state, max length and sequence handling in `Portal/Services/ChatSessions/ChatSessionOperatorService.cs`
- [X] T056 [ZUS3] Add POST actions `PauseBot` and `OperatorMessages` to `Portal/Controllers/ChatSessionsController.cs`
- [X] T057 [US3] Integrate shared confirmation dialog for `Pause bot` into `Portal/Views/ChatSessions/Details.cshtml`
- [X] T058 [US3] Add embedded operator message form disabled until paused to `Portal/Views/ChatSessions/Details.cshtml`
- [X] T059 [US3] Add client-side operator send handling, inline validation and notifications to `Portal/wwwroot/js/chat-session-realtime.js`
- [X] T060 [US3] Change AI orchestration so client messages while paused do not start new AI replies in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T061 [US3] Update ChatWebApp transcript label/style for `Operator` messages in `ChatWebApp/Pages/Link.cshtml`
- [X] T062 [US3] Update transcript mapping for `Operator` sender role in ZZXPH1Z
- [X] T063 [US3] Implement `ChatWebAppRealtimeNotificationClient` with ZZXPH1ZZ/shared secret/signature and safe retry/logging in `Portal/Services/ChatSessions/ChatWebAppRealtimeNotificationClient.cs`
- [X] T064 Implement protected Portal-to-ChatWebApp minimal API endpoint validation and DB-backed client SignalR publish in `ChatWebApp/Program.cs` and `ChatWebApp/Services/ChatWebAppRealtimeEventService.cs`
- [X] T065 [US3] Implement client-session subscription/token validation in `ChatWebApp/Hubs/ChatClientSessionHub.cs`
- [X] T066 [US3] Connect ChatWebApp SignalR browser client and session metadata in `ChatWebApp/Pages/Link.cshtml`
- [X] T067 [US3] Implement client-side append/idempotency/reconnect behavior for operator messages in `ChatWebApp/wwwroot/js/chat-client-session-realtime.js`
- [X] T068 [US3] Send realtime state/message notifications after pause and operator message to `Portal/Services/ChatSessions/ChatSessionOperatorService.cs`
- [X] T069 [US3] Add Serilog logging for pause/operator message accepted/rejected without message body in `Portal/Services/ChatSessions/ChatSessionOperatorService.cs`

**Checkpoint: US3 operates independently: pause stops future AI responses and enables manual operator conversation.

---

## Phase 6: User Story 4 - Renew AI after Intervention (Priority: P1)

**Goal: The owner returns the bot to the active state, and subsequent client messages receive AI behavior again.

**Independent Test**: pause session, send operator message, resume, send client message, verify AI behavior resumes and transcript remains immutable.

### Tests / Verification for User Story 4

- [X] T070 [P] [US4] Add backend tests for resume transition, audit fields and invalid resume states in `Portal.Tests/ChatSessions/ChatSessionOperatorTests.cs`
- [X] T071 [P] [US4] Add backend tests for AI eligibility after resume to `Portal.Tests/ChatAi/ChatOrchestrationOperatorPauseTests.cs`
- [ ] T072 [P] [US4] Add Playwright test for resume bot flow and subsequent AI reply to `Portal.UiTests/FB-011-hybrid-operator-mode.cs`

### Implementation for User Story 4

- [X] T073 [US4] Implement `ResumeBotAsync` in `Portal/Services/ChatSessions/ChatSessionOperatorService.cs`
- [X] T074 [US4] Add POST action `ResumeBot` to `Portal/Controllers/ChatSessionsController.cs`
- [X] T075 [US4] Integrate shared confirmation dialog for `Resume bot` into `Portal/Views/ChatSessions/Details.cshtml`
- [X] T076 [US4] Customer-side operator state switching after resume in ZZXPH0Z
- [X] T077 [US4] Send realtime state notifications after resume to ZZXPH0Z
- [X] T078 [US4] Serilog logging for resume accepted/rejected without transcript body in `Portal/Services/ChatSessions/ChatSessionOperatorService.cs`

**Checkpoint: US4 operates independently: resume restores future AI responses and updates all open owner surfaces online.

---

## Phase 7: User Story 5 - Delay Parallel Mode Without Losing History (Priority: P2)

**Goal: In the first MVP-slice manual operator messages, no pause is possible, but the data/contract remains ready for the future parallel slice.

**Independent Test**: direct POST operator message while bot active is rejected without transcript mutation; after pause same action is accepted.

### Tests / Verification for User Story 5

- [X] T079 [P] [US5] Add backend tests for direct POST operator message rejection while bot active
- [X] T080 [P] [US5] Playwright test for operator form disabled while bot active
- [X] T081 [P] [US5] Add schema/model regression test proving operator sender role remains immutable transcript data in `Portal.Tests/ChatSessions/ChatSessionOperatorTests.cs`

### Implementation for User Story 5

- [X] T082 [US5] Harden server-side guard preventing operator messages before pause in ZZXPH0Z
- [X] T083 [US5] Ensure UI never exposes enabled operator message form while bot active in `Portal/Views/ChatSessions/Details.cshtml`
- [X] T084 [US5] Ensure client-side script treats active bot state as read-only operator form state in ZZXPH0Z
- [X] T085 [US5] Document deferred parallel AI/operator behavior in `specs/FB-011-hybrid-operator-mode/contracts/hybrid-operator-mode.md`

**Checkpoint: US5 operates independently: first slice blocks parallel operator send without pause and preserves transcript model for future slice.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final check and overall improvements.

- [X] T086 [P] Update `specs/FB-011-hybrid-operator-mode/quickstart.md` with actual test filters/classes after implementation
- [X] T087 Check the absence of real secrets/connection strings/tokens and validate `PortalRealtime__*` and `ChatWebAppRealtime__*` placeholders in `Portal/.env.example`, `ChatWebApp/.env.example`, `Util/.env.portal.example` and `Util/.env.chatwebapp.example`; task does not change files
- [ ] T088 Execute `dotnet build Portal.sln`; the task does not change files
- [X] T089 Execute `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB011`; the task does not change files
- [X] T090 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d`; task does not change files
- [X] T091 Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB011`; if the compose stack was raised for test only, stop `docker compose -f Util/docker-compose.yml down`; task does not change files
- [X] T092 Check no direct calls to `playwright.Chromium.LaunchAsync(...)` in `Portal.UiTests/FB-011-hybrid-operator-mode.cs`
- [ ] T093 Check Database schema compare/sync plan for remote development/test MS SQL target and no destructive changes; task does not change files
- [ ] T094 Check post-sync smoke insert/select for operator sender role and pause/resume state
- [ ] T095 Check observability: Portal hub connect/disconnect, ChatWebApp client hub connect/disconnect, both internal notification directionsaccepted/rejected, online updates, pause/resume, operator send/reject, AI skipped while paused log in without body/PII/secrets; task notfile-changer
- [ ] T096 Check UI desktop/mobile for `Portal/Views/ChatSessions/Index.cshtml` and `Portal/Views/ChatSessions/Details.cshtml`: no overlap, no horizontal overflow, empty/error/reconnect states; task does not change files
- [ ] T097 Check keyboard access for pause/resume/operator message controls in `Portal/Views/ChatSessions/Details.cshtml`
- [X] T098 Check compliance with `docs/Portal-UI-Conventions.md`: no tabs, shared confirmation dialog, standard notification stack, Font Awesome icons; task does not change files
- [ ] T099 Verify that the default route, sidebar/topbar/profile/search are not changed beyond the agreed solution in `Portal/Program.cs` and `Portal/Views/Shared/_Navigation.cshtml`

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundational; provides online list updates.
- **US2 (Phase 4)**: depends on Foundational; can be performed after US1 or in parallel with US1 aftershared hub/payload foundation but internal ChatWebApp-to-Portal notification tasks T045-ZZXPH1Z must be complete beforevalidating no-reload ChatWebApp-originated transcript updates.
- **US3 (Phase 5)**: depends on US2 for Portal transcript realtime and shared hub; implements pause/manual operator flow and ChatWebApp live operator-message delivery.
- **US4 (Phase 6)**: depends on US3 because resume requires paused state and operator controls.
- **US5 (Phase 7)**: depends on US3 because it is hardens first-slice no-parallel behavior.
- **Final Phase**: After the selected user stories

## Parallel Execution Examples

### User Story 1

```text
T023 backend payload tests, T024/T025 Playwright scenarios, and T026 query mapping can start after Phase 2.
T027 hub subscription and T030 view hooks can proceed in parallel after payload DTOs exist.
```

### User Story 2

```text
T034 backend subscription tests, T035/T036 Playwright tests, and T037 transcript mapping can start after Phase 2.
T038 hub methods and T042 detail hooks can proceed in parallel after DTOs exist.
T045 Portal internal endpoint and T046 ChatWebApp notification client can proceed in parallel after `PortalRealtime__*` configuration is defined.
```

### User Story 3

```text
T048/T049/T050/T053 backend tests and T051/T052 UI tests can be authored in parallel.
T054/T055 service pause/send logic, T061/T062 ChatWebApp transcript rendering and T064/T065 ChatWebApp realtime endpoint/hub can proceed in parallel after foundation.
```

### User Story 4

```text
T070/T071 backend tests and T072 Playwright test can be authored in parallel.
T073 service logic and T075 view confirmation can proceed in parallel after US3 controls exist.
```

### User Story 5

```text
T079/T080/T081 tests can be authored in parallel.
T082 server guard and T083/T084 UI guard can proceed in parallel after US3 baseline.
```

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1 and validate online list updates.
4. Complete Phase 4 / US2 and validate realtime detail transcript.
5. Complete Phase 5 / US3 and validate pause/manual operator flow.
6. Complete Phase 6 / US4 and validate resume.
7. Complete Phase 7 / US5 and validate no manual send before pause.

### Incremental Delivery

1. Keep Database/EF changes additive and synced before service/UI work.
2. Deliver online read updates before state-changing operator controls.
3. Add pause/manual/resume as independent vertical slices with backend and UI tests.
4. Finish with full build, backend tests, Playwright UI tests, Database sync validation and UI convention review.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add microservices, queues, new UI framework, icon pack or frontend build pipeline.
- Use SignalR only within existing Portal and ChatWebApp processes; cross-process communication happens only through protected internal notification endpoints.
- All owner/session realtime payloads must undergo server-side ownership filtering.
- Do not log body messages, raw transcript, attachment content, secrets or redundant personal data.
- UI controls use existing layout, `ibox`, Bootstrap, Font Awesome, shared confirmation dialog and standard notification stack.
