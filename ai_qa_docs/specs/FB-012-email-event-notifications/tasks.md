# Tasks: Email notifications on chat template events

**Input data**: Design documents from `specs/FB-012-email-event-notifications/`  
**Preconditions**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md)

**Tests**: The feature changes the UI, adds ZZXPH0Z access, authorization, validation, event dispatch, provider integration and security-sensitive confirmation code flow.

**Organization**: The tasks are grouped by user story so that each story can be implemented and verified independently after the foundational phase.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`,...)
- Setup/foundational/polish does not have a story label

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Prepare the structure of FB-012 and check that the planned context is agreed before changing the production code.

- [X] T001 Check active feature pointer and branch for FB-012 in `.specify/feature.json` and `specs/FB-012-email-event-notifications/plan.md`
- [X] T002 Check that `AGENTS.md` points to `specs/FB-012-email-event-notifications/plan.md`
- [X] T003 [P] Create an event notifications model directory in `Portal/Models/EventNotifications/`
- [X] T004 [P] Create an event notifications service directory in `Portal/Services/EventNotifications/`
- [X] T005 [P] Create backend tests directory for FB-012 in `Portal.Tests/EventNotifications/`
- [X] T006 Prepare feature-specific UI test file placeholder in `Portal.UiTests/FB-012-email-event-notifications.cs`
- [X] T007 Check the current chat editor tab pattern in `Portal/Views/Chats/_EditorTabs.cshtml`
- [X] T008 Check reuse boundaries FB-014 email/local-test delivery in `Portal/Services/Delivery/ILinkDeliveryProvider.cs`

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: A common DB/EF/service foundation without which user stories cannot be implemented securely.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T009 Add event catalog table `NotificationEventTypes` to `Database/dbo/Tables/NotificationEventTypes.sql`
- [X] T010 Add the table per-event settings `ChatTemplateEventNotificationSettings` in `Database/dbo/Tables/ChatTemplateEventNotificationSettings.sql`
- [X] T011 Add the template-level recipients table `EventNotificationRecipients` in `Database/dbo/Tables/EventNotificationRecipients.sql`
- [X] T012 Add hashed confirmation codes `EventNotificationConfirmationCodes` to `Database/dbo/Tables/EventNotificationConfirmationCodes.sql`
- [X] T013 Add delivery table attempts/idempotency `EventNotificationDeliveryAttempts` to `Database/dbo/Tables/EventNotificationDeliveryAttempts.sql`
- [X] T014 Update Database project includes new SQL objects in ZZXPH0Z
- [X] T015 Update seed data for six event rows, `EventEmailNotifications` capability and `ChatEvents.AbandonedTimeoutHours = 1` in `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T016 [P] Add schema tests for new tables/catalog/capability/runtime setting in `Portal.Tests/EventNotifications/FB012_EventNotificationSchemaTests.cs`
- [X] T017 [P] Create EF models/enums for event notifications in `Portal/Models/EventNotifications/EventNotificationModels.cs`
- [X] T018 Synchronize EF mappings/DbSets for event notifications in `Portal/Data/ApplicationDbContext.cs`
- [X] T019 [P] Create view models for `Events` tab in `Portal/Models/EventNotifications/EventNotificationViewModels.cs`
- [X] T020 [P] Create service interfaces for settings, confirmation, payload, rendering and dispatch in `Portal/Services/EventNotifications/IEventNotificationServices.cs`
- [X] T021 Add DI registrations for event notification services to `Portal/Program.cs`
- [X] T022 Add log event constants/categories for FB-012 in `Portal/Services/EventNotifications/EventNotificationLogEvents.cs`
- [X] T023 [P] Add schema/data quick checks for FB-012 in `specs/FB-012-email-event-notifications/quickstart.md`

**Checkpoint: Database/EF/service skeleton is ready, user stories can be implemented.

---

## Phase 3: User History 1 - Enable email notifications for chat events (Priority: P1)

**Purpose**: The chat template owner includes email delivery for one or more events and configures per-event subject/body templates.

**Independent verification**: open the saved chat template, enable all catalog events, save valid subject/body templates, call runtime trigger and verify delivery attempts for confirmed recipients.

### Tests / Verification for User History 1

- [X] T024 [P] [US1] Add settings validation tests for enabled events, subject/body and owner scope in `Portal.Tests/EventNotifications/FB012_EventNotificationSettingsTests.cs`
- [X] T025 [P] [US1] Add dispatcher tests for all six event triggers and duplicate guard in `Portal.Tests/EventNotifications/FB012_EventNotificationDispatcherTests.cs`
- [X] T026 [P] [US1] Add Playwright tests for `Events` tab, unsaved disabled state and save event settings in `Portal.UiTests/FB-012-email-event-notifications.cs`

### Implementation of user history 1

- [X] T027 [US1] Implement event settings service in `Portal/Services/EventNotifications/EventNotificationSettingsService.cs`
- [X] T028 [US1] Implement event dispatcher core and idempotency checks in ZZXPH0Z
- [X] T029 [US1] Implement chat event source/trigger integration for `ChatStarted`, `ChatCompleted`, `ChatFailed`, `OperatorAttentionNeeded` in `Portal/Services/EventNotifications/ChatEventSource.cs`
- [X] T030 [US1] Implement attachment uploaded event source integration in ZZXPH0Z
- [X] T031 [US1] Implement abandoned inactivity scanner using `ChatEvents.AbandonedTimeoutHours` in `Portal/Services/EventNotifications/AbandonedSessionEventScanner.cs`
- [X] T032 [US1] Add event notification methods/actions to `Portal/Controllers/ChatsController.cs`
- [X] T033 [US1] Add `Events` tab header/pane to `Portal/Views/Chats/_EditorTabs.cshtml`
- [X] T034 [US1] Create Razor partial for event settings form in `Portal/Views/Chats/_EventsTab.cshtml`
- [X] T035 [US1] Integrate Events view model loading into chat editor in `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T036 [US1] Add server-side antiforgery/validation/redirect patterns for Events settings in ZZXPH0Z
- [X] T037 [US1] Add Serilog logs for settings saved, event received, skipped, provider accepted/failed and duplicate suppressed in `Portal/Services/EventNotifications/EventNotificationDispatcher.cs`

**Checkpoint: US1 works with pre-confirmed recipients and can be tested independently with seeded/fixture recipient data.

---

## Phase 4: User History 2 - Confirm Subscription Address (Priority: P1)

**Purpose**: The owner adds email recipients to the chat template level, and each address becomes active only after a one-time code.

**Independent verification**: Add recipient, see pending state, check invalid/expired code handling, confirm valid code and verify only confirmed recipients receive attempts.

### Tests / Verification for User History 2

- [X] T038 [P] [US2] Add confirmation code lifecycle tests to `Portal.Tests/EventNotifications/FB012_EventRecipientConfirmationTests.cs`
- [X] T039 [P] [US2] Add recipient authorization/status tests to `Portal.Tests/EventNotifications/FB012_EventRecipientConfirmationTests.cs`
- [X] T040 [P] [US2] Extend Playwright tests to add recipient, pending state, invalid code, valid code and resend in `Portal.UiTests/FB-012-email-event-notifications.cs`

### Implementation of user history 2

- [X] T041 [US2] Implement recipient confirmation service with hashed codes in `Portal/Services/EventNotifications/EventRecipientConfirmationService.cs`
- [X] T042 [US2] Implement recipient add/resend/confirm POST actions in `Portal/Controllers/ChatsController.cs`
- [X] T043 [US2] Add recipient list/add/confirm UI to `Portal/Views/Chats/_EventsTab.cshtml`
- [X] T044 [US2] Create optional recipient rows partial in `Portal/Views/Chats/_EventRecipientRows.cshtml`
- [X] T045 [US2] Connect confirmation email send through email/local-test adapter to `Portal/Services/EventNotifications/EventRecipientConfirmationService.cs`
- [X] T046 [US2] Add recipient masking/normalization helpers to `Portal/Services/EventNotifications/EventRecipientConfirmationService.cs`
- [X] T047 [US2] Add PII-safe logs for code sent, confirmation success/failure/expired to `Portal/Services/EventNotifications/EventRecipientConfirmationService.cs`

**Checkpoint**: US2 provides confirmed template-level recipients that US1 may use.

---

## Phase 5: User Story 3 - Manage shared event list and placeholder data (Priority: P1)

**Purpose**: e-mail body supports fixed and dynamic `{{data.fieldName}}` placeholders shared with future FB-013 webhook body.

**Independent verification**: open placeholder help, save templates with fixed/dynamic placeholders, render payload from structured data JSON and verify missing values are safe.

### Tests / Verification for User History 3

- [X] T048 [P] [US3] Add payload builder tests for fixed placeholders and owner portal URL to `Portal.Tests/EventNotifications/FB012_EventTemplateRendererTests.cs`
- [X] T049 [P] [US3] Add dynamic `{{data.fieldName}}`, missing value and nested JSON tests in `Portal.Tests/EventNotifications/FB012_EventTemplateRendererTests.cs`
- [X] T050 [P] [US3] Add HTML sanitization/unsupported placeholder tests to `Portal.Tests/EventNotifications/FB012_EventTemplateRendererTests.cs`
- [X] T051 Expand Playwright tests for placeholder help and validation errors in ZZXPH0Z

### Implementation of user history 3

- [X] T052 [US3] Implement event payload builder in `Portal/Services/EventNotifications/EventPayloadBuilder.cs`
- [X] T053 [US3] Implement event template renderer and placeholder parser in ZZXPH0Z
- [X] T054 [US3] Add safe HTML sanitization integration for event email body to `Portal/Services/EventNotifications/EventTemplateRenderer.cs`
- [X] T055 [US3] Add placeholder help model/content to `Portal/Models/EventNotifications/EventNotificationViewModels.cs`
- [X] T056 [US3] Placeholder help and validation messages in ZZXPH0Z
- [X] T057 [US3] Check shared payload compatibility with future webhook contract in `specs/FB-012-email-event-notifications/contracts/event-payload-contract.md`

**Checkpoint**: US3 provides a general event payload/placeholder contract for FB-012 and future FB-013.

---

## Phase 6: User History 4 - Securely disable or delete recipient (Priority: P2)

**Purpose**: Disable or delete recipient, future notifications stop, historical delivery attempts remain.

**Independent verification**: confirmed recipient disabled/removed through confirmation dialog; new event does not create provider delivery attempt for that recipient; old attempts remain queryable.

### Tests / Verification for User History 4

- [X] T058 [P] [US4] Add backend tests for disable/remove recipient and history preservation in `Portal.Tests/EventNotifications/FB012_EventRecipientConfirmationTests.cs`
- [X] T059 [P] [US4] Add Playwright tests for disable/remove confirmation dialog and future delivery suppression in `Portal.UiTests/FB-012-email-event-notifications.cs`

### Implementation of user history 4

- [X] T060 [US4] Implement disable/remove recipient service methods in `Portal/Services/EventNotifications/EventRecipientConfirmationService.cs`
- [X] T061 [US4] Implement disable/remove recipient POST actions in `Portal/Controllers/ChatsController.cs`
- [X] T062 [US4] Connect shared confirmation dialog attributes to receiver disable/remove in `Portal/Views/Chats/_EventRecipientRows.cshtml`
- [X] T063 [US4] Update dispatcher recipient filtering to exclude disabled/deleted recipients in ZZXPH0Z
- [X] T064 [US4] Add logs for receiver disabled/removed without raw email to `Portal/Services/EventNotifications/EventRecipientConfirmationService.cs`

**Checkpoint: US4 operates independently of event settings and preserves audit history.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: observability/security review and documented verification.

- [X] T065 Update `specs/FB-012-email-event-notifications/quickstart.md` with actual commands and test filters after implementation
- [X] T066 Check that `.env.example` does not require new variables; if a separate event email config is added, update `Portal/.env.example` and `Util/.env.portal.example`
- [X] T067 Check for raw recipient emails, confirmation codes, provider secrets and full collected JSON in logs/source
- [X] T068 Perform a minimum build of `dotnet build Portal.sln` or record a blocker in `specs/FB-012-email-event-notifications/quickstart.md`
- [X] T069 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB012` or write blocker to `specs/FB-012-email-event-notifications/quickstart.md`
- [X] T070 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack
- [X] T071 Run UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB012` or write blocker to `specs/FB-012-email-event-notifications/quickstart.md`
- [X] T072 If the compose stack was raised only for UI tests, stop it with the command `docker compose -f Util/docker-compose.yml down`.
- [X] T073 Check that `Portal.UiTests/FB-012-email-event-notifications.cs` uses `Portal.UiTests/UiBrowserLauncher.cs` and no direct `playwright.Chromium.LaunchAsync(...)`
- [X] T074 Database schema compare/sync plan against development/test target DB and document no destructive changes in `specs/FB-012-email-event-notifications/quickstart.md`
- [X] T075 Perform UI review for desktop/mobile, empty state, pending/confirmed/disabled recipients, validation errors, no overlap and keyboard access in `Portal/Views/Chats/_EventsTab.cshtml`
- [X] T076 Check compliance with `docs/Portal-UI-Conventions.md` for tabs, confirmation dialog and notification stack in `Portal/Views/Chats/_EditorTabs.cshtml`
- [X] T077 Check that sidebar/topbar/default route is not changed outside agreed Events tab in `Portal/Views/Shared/_Navigation.cshtml`
- [X] T078 Check final git diff for unrelated changes and update task completion notes in `specs/FB-012-email-event-notifications/tasks.md`

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: depends on Setup and blocks all user stories.
- **US1**: depends on Foundational; can be tested with seeded confirmed recipients before US2 UI is complete.
- **US2**: depends on Foundational; integrates with US1 by producing confirmed recipients.
- **US3**: depends on Foundational; can run in parallel with ZZXPH1ZZ/ZZXPH2ZZ service work after shared interfaces exist, but renderer integration is required before final delivery tests.
- **US4**: depends on US2 recipient lifecycle and dispatcher filtering from US1.
- **Polish**: after selected user-story scope.

## Parallel opportunities

- After T009-T015 schema decisions, T016 tests, T017 EF models and T019 view models can proceed in parallel.
- US1 tests T024/T025/T026 can be created before implementation once foundational interfaces are present.
- US2 tests T038/T039/T040 can run in parallel with US1 dispatcher implementation.
- US3 renderer tests T048/T049/T050 can run in parallel with UI work T051/T056.
- US4 backend/UI tests T058/T059 can run in parallel once US2 service contracts exist.

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Complete US3 renderer/payload basics needed by US1.
3. Complete US1 for all six event types with seeded confirmed recipients.
4. Complete the US2 confirmation flow.
5. Check end-to-end `Chat Completed` and one additional event before broadening full regression.

### Incremental delivery

1. Foundation: schema, EF, DI, interfaces, seed settings.
2. Event settings and dispatcher with local-test provider.
3. Recipient confirmation lifecycle.
4. Shared payload renderer and placeholder help.
5. Disable/remove lifecycle.
6. Full backend/UI/schema verification.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not reuse ZZXPH0ZZ/ZZXPH1ZZ for event notification domain.
- Do not add webhook endpoint fields, SMS notifications, export, campaigns, queue, microservice or external scheduler in FB-012.
- All state-changing POST actions use antiforgery and server-side owner validation.
- Logs must be PII-safe and must not contain raw emails, raw codes, full bodies, full collected JSON or provider secrets.
- UI tests must live in `Portal.UiTests/FB-012-email-event-notifications.cs` and use `UiBrowserLauncher`.
