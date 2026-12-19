# Tasks: Webhooks on chat template events

**Input data**: Design documents from `specs/FB-013-webhook-event-visualization/`  
**Preconditions**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/](contracts/), [quickstart.md](quickstart.md)

**Tests**: schema/data access, authorization, validation, outbound HTTP integration, protected secrets, HMAC signing, retries and delivery visualization.

**Organization**: The tasks are grouped by user story so that each story can be implemented and verified independently after the foundational phase.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`,...)
- Setup/foundational/polish does not have a story label

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Prepare the structure of FB-013 and check that the planned context is agreed before changing the production code.

- [X] T001 Check active feature pointer and branch for FB-013 in `.specify/feature.json` and `specs/FB-013-webhook-event-visualization/plan.md`
- [X] T002 Check that `AGENTS.md` points to `specs/FB-013-webhook-event-visualization/plan.md`
- [X] T003 Check that spec/plan does not contain `NEEDS CLARIFICATION` and UI solution `Webhooks` tab is fixed in `specs/FB-013-webhook-event-visualization/spec.md`
- [X] T004 [P] Create a backend test file placeholder for webhook settings in `Portal.Tests/EventNotifications/FB013_EventWebhookSettingsTests.cs`
- [X] T005 [P] Create a backend test file placeholder for webhook delivery in `Portal.Tests/EventNotifications/FB013_EventWebhookDeliveryTests.cs`
- [X] T006 [P] Create a backend test file placeholder for webhook security in `Portal.Tests/EventNotifications/FB013_EventWebhookSecurityTests.cs`
- [X] T007 [P] Create a backend test file placeholder for webhook retry/schema in ZZXPH0Z
- [X] T008 Prepare feature-specific UI test file placeholder in `Portal.UiTests/FB-013-webhook-event-visualization.cs`
- [X] T009 Check the reuse boundaries of the existing FB-012 event stack in `Portal/Services/EventNotifications/IEventNotificationServices.cs`
- [X] T010 Check the current chat editor tab pattern in `Portal/Views/Chats/_EditorTabs.cshtml` and tab script behavior in `Portal/Views/Chats/_EditorScripts.cshtml`

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: A common DB/EF/security/service foundation without which user stories cannot be implemented securely.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T011 Add template-level webhook endpoints to `Database/dbo/Tables/EventWebhookEndpoints.sql`
- [X] T012 Add protected custom headers to `Database/dbo/Tables/EventWebhookEndpointHeaders.sql`
- [X] T013 Update channel constraint and conditional subject/body checks for `Webhook = 2` in `Database/dbo/Tables/ChatTemplateEventNotificationSettings.sql`
- [X] T014 Update delivery attempts schema for `WebhookEndpointId`, nullable `RecipientId`, retry/test fields, response preview and channel 2 constraints in `Database/dbo/Tables/EventNotificationDeliveryAttempts.sql`
- [X] T015 Update Database project includes webhook SQL objects in ZZXPH0Z
- [X] T016 Update seed data for `EventWebhooks` capability and exact `WebhookEvents.*` runtime settings (`MaxRetryAttempts = 3`, `RetryDelaySeconds = 60,300,900`) in `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T017 [P] Add schema tests for webhook tables, constraints, indexes, capability and runtime settings in `Portal.Tests/EventNotifications/FB013_EventWebhookSchemaTests.cs`
- [X] T018 Expand `EventNotificationChannel`, delivery statuses and add webhook EF models to `Portal/Models/EventNotifications/EventNotificationModels.cs`
- [X] T019 EF mappings/DbSets for webhook endpoints, headers and delivery attempt extensions
- [X] T020 Add Webhooks tab view/input models to `Portal/Models/EventNotifications/EventNotificationViewModels.cs`
- [X] T021 [P] Expand service interfaces for webhook settings, URL validation, signing, delivery and retry in ZZXPH0Z
- [X] T022 Add DI registrations for webhook services, `HttpClientFactory` and Data Protection use to `Portal/Program.cs`
- [X] T023 Add webhook log event constants/categories to `Portal/Services/EventNotifications/EventNotificationLogEvents.cs`
- [X] T024 Implement protected value helper for HMAC/custom headers in ZZXPH0Z
- [X] T025 Implement HMAC signature service in ZZXPH0Z
- [X] T026 Implement SSRF-aware endpoint URL validator including unsafe redirect target validation
- [X] T027 [P] Add shared webhook test data/fakes for controlled receiver and protected secrets to ZZXPH0Z
- [X] T028 EF migrations tasks and document Database source-of-truth in ZZXPH0Z

**Checkpoint**: Database/EF/security/service foundation is ready, user stories can be implemented.

---

## Phase 3: User History 1 - Set up webhook endpoint and payload (Priority: P1)

**Purpose**: Chat template owner opens `Webhooks`, adds endpoint, includes general catalog events and saves JSON POST body templates.

**Independent verification**: Open saved template, add endpoint with HMAC/custom header, enable all six events, save valid JSON body and verify configuration persists with masked secrets.

### Tests / Verification for User History 1

- [X] T029 [P] [US1] Add endpoint owner/duplicate/status validation tests to `Portal.Tests/EventNotifications/FB013_EventWebhookSettingsTests.cs`
- [X] T030 [P] [US1] Add protected HMAC/custom header storage, masking and replacement/rotation tests to `Portal.Tests/EventNotifications/FB013_EventWebhookSecurityTests.cs`
- [X] T031 [P] [US1] Add JSON body placeholder validation/rendering tests, including authenticated `session.ownerPortalUrl` behavior and default exclusion of public client links/passwords, in `Portal.Tests/EventNotifications/FB013_EventWebhookSettingsTests.cs`
- [X] T032 [P] [US1] Add Playwright test for `Webhooks` tab disabled/read-only state on Create, edit empty state, add endpoint, masked secret/header and save event settings in `Portal.UiTests/FB-013-webhook-event-visualization.cs`

### Implementation of user history 1

- [X] T033 [US1] Add `WebhooksTab` hydration property to chat template editor model in `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T034 [US1] Webhook settings service for tab hydration, endpoint CRUD, HMAC/custom header replacement and event body settings
- [X] T035 [US1] Expand JSON/template validation for webhook body in renderer in `Portal/Services/EventNotifications/EventTemplateRenderer.cs`
- [X] T036 [US1] Webhooks tab GET hydration into edit flow in `Portal/Controllers/ChatsController.cs`
- [X] T037 [US1] Add POST actions for endpoint save and webhook event settings in `Portal/Controllers/ChatsController.cs`
- [X] T038 [US1] Add `Webhooks` tab header/pane with Create disabled/read-only gating and Edit active controls in `Portal/Views/Chats/_EditorTabs.cshtml`
- [X] T039 [US1] Create Razor partial with endpoint form, event matrix and placeholder help in `Portal/Views/Chats/_WebhooksTab.cshtml`
- [X] T040 [US1] Add receiver-facing HMAC signature/header help for `X-Product.Name-Event`, `X-Product.Name-Timestamp`, `X-Product.Name-Signature` and static custom headers in `Portal/Views/Chats/_WebhooksTab.cshtml`
- [X] T041 [US1] Update tab activation script for `tab=webhooks` without breaking existing tabs in `Portal/Views/Chats/_EditorScripts.cshtml`
- [X] T042 [US1] Add server-side antiforgery/owner validation/redirect patterns for Webhooks actions in `Portal/Controllers/ChatsController.cs`
- [X] T043 [US1] Add PII/secret-safe Serilog logs for endpoint/settings changes to `Portal/Services/EventNotifications/EventWebhookSettingsService.cs`

**Checkpoint: US1 allows you to configure endpoint and event payload independently; raw secrets are masked after save.

---

## Phase 4: User Story 2 - Send webhook events and perform retries (Priority: P1)

**Purpose**: runtime event dispatch sends signed JSON POST to every active endpoint for all six shared events and records retry/final status.

**Independent verification**: Configure endpoint on controlled receiver, initiate each shared event, verify JSON POST, HMAC/custom headers, duplicate suppression and retry schedule.

### Tests / Verification for User History 2

- [X] T044 [P] [US2] Add delivery tests for all six shared events and endpoint fan-out to `Portal.Tests/EventNotifications/FB013_EventWebhookDeliveryTests.cs`
- [X] T045 [P] [US2] Add HMAC signature/custom header HTTP request tests to `Portal.Tests/EventNotifications/FB013_EventWebhookSecurityTests.cs`
- [X] T046 [P] [US2] Add duplicate guard tests for webhook endpoint/event occurrence in `Portal.Tests/EventNotifications/FB013_EventWebhookDeliveryTests.cs`
- [X] T047 [P] [US2] retryable/non-retryable failure and unsafe redirect rejection tests

### Implementation of user history 2

- [X] T048 [US2] Outbound JSON HTTP adapter with `HttpClientFactory` and disabled auto-redirect or redirect revalidation in `Portal/Services/EventNotifications/EventWebhookDeliveryAdapter.cs`
- [X] T049 [US2] Integrate webhook channel dispatch with existing event dispatcher in `Portal/Services/EventNotifications/EventNotificationDispatcher.cs`
- [X] T050 [US2] Add webhook attempt creation/update logic including endpoint FK, HTTP status, response preview and safe failure categories in `Portal/Services/EventNotifications/EventNotificationDispatcher.cs`
- [X] T051 [US2] Retry policy reader and retry scheduler with exact default policy (3 retries after initial send; delays 60/300/900 seconds)
- [X] T052 [US2] Add bounded retry processing registration or hosted job wiring to `Portal/Program.cs`
- [X] T053 [US2] Check all six shared event sources route to webhook channel without changing event keys in `Portal/Services/EventNotifications/ChatEventSource.cs`
- [X] T054 [US2] Add capacity enforcement for `EventWebhooks` to `Portal/Services/EventNotifications/EventNotificationCapabilityService.cs`
- [X] T055 [US2] Add PII/secret-safe logs for delivery succeeded/failed/retry/duplicate/unsafe URL/unsafe redirect to `Portal/Services/EventNotifications/EventNotificationDispatcher.cs`

**Checkpoint**: US2 delivers signed webhook POSTs for all six shared events and safely retries transient failures.

---

## Phase 5: User Story 3 - See webhook status visualization in editor (Priority: P2)

**Purpose**: Endpoint states, enabled event states, latest delivery status, retry count and recent attempts in ZZXPH0Z.

**Independent verification**: seed or create successful and failed attempts, open `Chats/Edit/{id}` -> `Webhooks`, verify status badges, timestamps, retry indicators and safe failure previews.

### Tests / Verification for User History 3

- [X] T056 [P] [US3] Backend tests for recent attempt query, status mapping and safe response previews
- [X] T057 [P] [US3] Add Playwright test for endpoint rows, recent attempts, status badges and retry-pending/final-failed states to `Portal.UiTests/FB-013-webhook-event-visualization.cs`

### Implementation of user history 3

- [X] T058 [US3] Add delivery visualization rows to Webhooks tab view models in `Portal/Models/EventNotifications/EventNotificationViewModels.cs`
- [X] T059 [US3] Implement endpoint/latest attempt/recent attempts query in `Portal/Services/EventNotifications/EventWebhookSettingsService.cs`
- [X] T060 [US3] Endpoint status badges, event matrix summaries and recent attempts
- [X] T061 [US3] Add safe truncation/masking for response previews and endpoint hosts to ZZXPH0Z
- [X] T062 [US3] Check Webhooks tab desktop/mobile layout, wrapping and no-overlap states in UI test assertions in `Portal.UiTests/FB-013-webhook-event-visualization.cs`

**Checkpoint**: US3 makes webhook status visible without exposing secrets or full payload/response content.

---

## Phase 6: User Story 4 - Securely disable endpoint or check delivery (Priority: P2)

**Purpose**: Endpoint from future deliveries and can test send a safe sample payload.

**Independent verification**: disable/remove endpoint through confirmation dialog, verify future events skip it; run test send and verify a marked test attempt appears.

### Tests / Verification for User History 4

- [X] T063 [P] [US4] Add backend tests for disable/remove endpoint, history preservation and future delivery suppression in `Portal.Tests/EventNotifications/FB013_EventWebhookSettingsTests.cs`
- [X] T064 [P] [US4] Backend tests for test send sample attempt and non-suppression of real events
- [X] T065 [P] [US4] Add Playwright test for disable/remove confirmation dialog and test send result to `Portal.UiTests/FB-013-webhook-event-visualization.cs`

### Implementation of user history 4

- [X] T066 [US4] Implement disable/remove endpoint service methods in `Portal/Services/EventNotifications/EventWebhookSettingsService.cs`
- [X] T067 [US4] Test send service method using safe sample payload
- [X] T068 [US4] Add disable/remove/test send POST actions to `Portal/Controllers/ChatsController.cs`
- [X] T069 [US4] Connect shared confirmation dialog attributes for disable/remove/test send to `Portal/Views/Chats/_WebhooksTab.cshtml`
- [X] T070 [US4] Update dispatcher endpoint filtering to exclude disabled/deleted endpoints in ZZXPH0Z
- [X] T071 [US4] Add logs for endpoint disabled/removed/test send without raw URL/header/secret values to `Portal/Services/EventNotifications/EventWebhookSettingsService.cs`

**Checkpoint**: US4 allows owners to stop future webhook delivery and verify endpoint reachability safely.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: observability/security review and documented verification.

- [X] T072 Update `specs/FB-013-webhook-event-visualization/quickstart.md` with actual commands, test filters and verification notes after implementation
- [X] T073 Check that `.env.example` does not require new variables; if egress/proxy config is added, update `Portal/.env.example` and `Util/.env.portal.example`
- [X] T074 Check for raw endpoint URLs with secrets, HMAC secrets, custom header values, public client links/passwords, full payloads, full responses and collected JSON in `Portal/Services/EventNotifications/`
- [X] T075 Perform a minimum build of `dotnet build Portal.sln` or write SSDT/Database.sqlproj blocker to `specs/FB-013-webhook-event-visualization/quickstart.md`
- [X] T076 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB013` or write blocker to `specs/FB-013-webhook-event-visualization/quickstart.md`
- [X] T077 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack
- [X] T078 Run UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB013` or write blocker to `specs/FB-013-webhook-event-visualization/quickstart.md`
- [X] T079 If the compose stack was raised only for UI tests, stop it with the command `docker compose -f Util/docker-compose.yml down`.
- [X] T080 `Portal.UiTests/FB-013-webhook-event-visualization.cs` uses `Portal.UiTests/UiBrowserLauncher.cs` and has no direct `playwright.Chromium.LaunchAsync(...)`
- [X] T081 Check Database schema compare/sync plan against development/test target DB and document no destructive changes to existing FB-012 email rows in `specs/FB-013-webhook-event-visualization/quickstart.md`
- [X] T082 Perform UI review for desktop/mobile, Create disabled/read-only state, empty state, configured state, validation errors, retry/final failure state, masked secret/header state, no overlap and keyboard access in `Portal/Views/Chats/_WebhooksTab.cshtml`
- [X] T083 Check compliance with `docs/Portal-UI-Conventions.md` for tabs, confirmation dialog and notification stack in `Portal/Views/Chats/_EditorTabs.cshtml`
- [X] T084 Check that sidebar/topbar/default route is not changed outside agreed Webhooks tab in `Portal/Views/Shared/_Navigation.cshtml`
- [X] T085 Check final git diff for unrelated changes and update task completion notes in `specs/FB-013-webhook-event-visualization/tasks.md`

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: depends on Setup and blocks all user stories.
- **US1**: depends on Foundational; gives endpoint/settings UI and can be verified without real runtime delivery through persistent configuration.
- **US2**: depends on Foundational and US1 settings model; delivers real webhook attempts for all six events.
- **US3*: depends on US2 delivery attempt data and can be developed after US1 view models exist.
- **US4*: depends on US1 endpoint lifecycle and US2 delivery/test-send adapter.
- **Polish**: after selected user-story scope.

## Parallel opportunities

- Setup placeholders T004-T008 can run in parallel.
- Foundational schema tasks T011-T016 can proceed in parallel with test placeholders T017 and model/interface tasks T018-T021 once channel decisions are understood.
- Security services T024-T026 can run in parallel because they write different files.
- US1 tests T029-T032 can be written before implementation once foundational models exist.
- US2 tests T044-T047 can run in parallel with adapter/dispatcher implementation T048-T055.
- US3 backend/UI tests T056-T057 can run in parallel with visualization implementation T058-T062.
- US4 backend/UI tests T063-T065 can run in parallel with service/controller implementation T066-T071.

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. US1: configure endpoint and payload for all six events.
3. US2: deliver signed JSON POST and retries for all six events.
4. Stop and verify MVP independently with controlled webhook receiver.

### Incremental delivery

1. Foundation: schema, EF, protected secret handling, URL validator, signature service, DI.
2. Endpoint/settings UI.
3. Webhook dispatcher/delivery/retry.
4. Delivery visualization.
5. Disable/remove/test send lifecycle.
6. Full backend/UI/schema verification.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add inbound webhook receiver, export UI, SMS notifications, campaign notifications, per-event endpoint routing, queue, microservice or external scheduler in FB-013.
- Do not reuse `EventNotificationRecipients` as webhook endpoints; webhook endpoints get their own table and FK.
- Existing FB-012 email rows/history must remain valid after shared table/schema extensions.
- All state-changing POST actions use antiforgery and server-side owner validation.
- Logs must be PII/secret-safe and must not contain raw endpoint URLs with secrets, HMAC secrets, custom header values, full payloads, full responses or full collected JSON.
- UI tests must live in `Portal.UiTests/FB-013-webhook-event-visualization.cs` and use `UiBrowserLauncher`.
