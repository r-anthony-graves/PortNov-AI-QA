# Tasks: Sending links to customers

**Input**: design documents from `/specs/FB-014-send-link-templates/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: FB-014 contains backend logic with branching, validation, authorization, data access, providerintegration, quota integration and new UI functionality, so tasks include `Portal.Tests` and feature-specificPlaywright UI tests in `Portal.UiTests/FB-014-send-link-templates.cs`.

*Observability**: Ficha requires Serilog logging for template lifecycle, send attempts, quota blocks, provider accepted/failed,local/test adapter usage, rendering/sanitization failures, forbidden access and no-secret checks/raw recipient/full message bodyLog.

**Organization: Tasks are grouped by user story so that each story can be implemented and verified independently after a common foundation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`, `US4`).
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Shared Infrastructure)

**Purpose: Prepare a feature-specific structure without changing behavior.

- [X] T001 Check the absence of unresolved clarifications and UI/navigation consistency of the FB-014 solution in `specs/FB-014-send-link-templates/spec.md`; the task does not change files
- [X] T002 Verify Constitution Check, provider/quota/schema/env solutions and no violations in `specs/FB-014-send-link-templates/plan.md`; task does not change files
- [X] T003 [P] Create a link messages model directory in `Portal/Models/LinkMessages/`
- [X] T004 [P] Create link messages and delivery providers directories in `Portal/Services/LinkMessages/` and `Portal/Services/Delivery/`
- [X] T005 [P] Create views directory for Templates page in `Portal/Views/LinkMessageTemplates/`
- [X] T006 [P] Create backend tests directory for link messages in `Portal.Tests/LinkMessages/`
- [X] T007 Create a placeholder feature-specific Playwright test class in `Portal.UiTests/FB-014-send-link-templates.cs` using `Portal.UiTests/UiBrowserLauncher.cs`
- [X] T008 [P] Create a placeholder static asset to send modal behavior in `Portal/wwwroot/js/link-message-send.js`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose: A common framework that blocks user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T009 Add the table link message templates, constraints, indexes and system fallback seed rows in ZZXPH0Z
- [X] T010 Link send attempts, constraints, indexes and FK to quota usage event in `Database/dbo/Tables/LinkSendAttempts.sql`
- [X] T011 Update provider settings seed keys for `SmtpEmail`, `TwilioSms` and `LinkDelivery` in `Database/dbo/Tables/ProviderSettings.sql`
- [X] T012 Update plan capabilities/limits for SMS sending and monthly messages if missing in ZZXPH0Z and `Database/dbo/Tables/PlanLimits.sql`
- [X] T013 [P] Add schema alignment tests for LinkMessageTemplates/LinkSendAttempts/provider setting keys to ZZXPH0Z
- [X] T014 [P] Add delivery env placeholder validation tests to `Portal.Tests/Configuration/DeliveryConfigurationTests.cs`
- [X] T015 [P] Add EF entities/enums `LinkMessageTemplate`, `LinkSendAttempt`, `LinkMessageTransport`, `LinkSendAttemptStatus` in `Portal/Models/LinkMessages/LinkMessageTemplateModels.cs`
- [X] T016 Synchronize EF mappings, indexes and DbSet for link message entities in ZZXPH0Z
- [X] T017 [P] Add shared view models for Templates page and Send Link modal to `Portal/Models/LinkMessages/LinkMessageViewModels.cs`
- [X] T018 [P] Add link send modal references to existing chat link list item models in `Portal/Models/ChatLinks/ChatLinkViewModels.cs`
- [X] T019 [P] Add service interfaces for template, rendering, delivery, recipient normalization and HTML sanitization to `Portal/Services/LinkMessages/ILinkMessageTemplateService.cs`, `Portal/Services/LinkMessages/ILinkMessageRenderer.cs`, `Portal/Services/LinkMessages/ILinkMessageDeliveryService.cs`, `Portal/Services/LinkMessages/IRecipientNormalizer.cs` and `Portal/Services/LinkMessages/IHtmlTemplateSanitizer.cs`
- [X] T020 Add provider interface and request/result contracts to `Portal/Services/Delivery/ILinkDeliveryProvider.cs`
- [X] T021 Serilog event constants for FB-014 link message flows in ZZXPH0Z
- [X] T022 Register link message services, delivery providers and HttpClient/settings dependencies in `Portal/Program.cs` without changing the default route
- [X] T023 Update `Portal/.env.example` and `Util/.env.portal.example` with safe comments/placeholders and no real secrets for canonical FB-014 keys: `LinkDelivery__Mode`,`LinkDelivery__Smtp__Host`, `LinkDelivery__Smtp__Port`, `LinkDelivery__Smtp__UseSsl`, `LinkDelivery__Smtp__FromEmail`, `LinkDelivery__Smtp__Username`, `LinkDelivery__Smtp__Password`, `LinkDelivery__Twilio__AccountSid`, `LinkDelivery__Twilio__AuthToken` and `LinkDelivery__Twilio__FromPhoneNumber`
- [X] T024 `ChatWebApp/.env.example` and `Util/.env.chatwebapp.example` do not need FB-014 delivery variables or update them with safe placeholders if implementation introduces shared settings
- [X] T025 Add no-EF-migrations and no-hardcoded-provider-secret regression tests for FB-014 paths
- [X] T026 Add baseline observability tests or assertions for no raw recipient/full body logging policy in `Portal.Tests/LinkMessages/LinkMessageDeliveryServiceTests.cs`

**Checkpoint**: Database/EF model, DI, contracts, config placeholders and logging skeleton are ready, user stories can be implemented.

---

## Phase 3: User Story 1 (Priority: P1)

**Goal**: The user sends the selected chat link to one client from `Chats/Edit -> Links -> Actions -> Send` via email or SMS using an effective default template.

**Independent Test**: open `Chats/Edit -> Links`, call `Send`, select transport, enter recipient, see default template/preview and receive success/error notification using local/test adapter without page reload.

### Tests / Verification for User Story 1

- [X] T027 [P] [US1] Add backend/controller tests for owner-only send modal route, selected link context and Send POST missing-antiforgery/server-validation rejection in `Portal.Tests/LinkMessages/LinkMessageControllerSecurityTests.cs`
- [X] T028 [P] [US1] Add backend tests for receiver email/phone normalization and masking in ZZXPH0Z
- [X] T029 [P] [US1] Add backend tests for template rendering placeholders `{{link_url}}`, `{{chat_title}}`, `{{recipient}}` in `Portal.Tests/LinkMessages/LinkMessageRendererTests.cs`
- [X] T030 [P] [US1] Add backend tests for local/test delivery accepted, real SMTP/Twilio provider accepted/failed mapping withfaked transport clients and verification that only `LocalTest` mode skips external send to `Portal.Tests/LinkMessages/LinkMessageDeliveryServiceTests.cs`
- [X] T031 [P] [US1] Add Playwright test for `Chats/Edit -> Links -> Actions -> Send` modal open/default template/preview in `Portal.UiTests/FB-014-send-link-templates.cs`
- [X] T032 [P] [US1] Add Playwright test for successful local/test email send notification to `Portal.UiTests/FB-014-send-link-templates.cs`

### Implementation for User Story 1

- [X] T033 [US1] Implement recipient normalization and masking for email and SMS in ZZXPH0Z
- [X] T034 [US1] Template rendering and required link URL validation in `Portal/Services/LinkMessages/LinkMessageRenderer.cs`
- [X] T035 [US1] Implement local/test delivery provider in `Portal/Services/Delivery/LocalTestLinkDeliveryProvider.cs`
- [X] T036 [US1] Production-capable SMTP and Twilio providers that perform real provider sends in `External` modevalidate required settings/secrets, map accepted/failed outcomes to `LinkDeliveryResult`, and contain no hardcoded secrets in `Portal/Services/Delivery/SmtpLinkDeliveryProvider.cs` and `Portal/Services/Delivery/TwilioSmsLinkDeliveryProvider.cs`
- [X] T037 [US1] Send modal model builder and effective system fallback template lookup
- [X] T038 [US1] Implement `ILinkMessageDeliveryService.SendAsync` owner/link/template validation, render, provider call and `LinkSendAttempt` persistence in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`
- [X] T039 [ZUS1] Add GET/POST routes for `/Chats/{templateId}/Links/{linkId}/Send` with `[ValidateAntiForgeryToken]`, server-side model validation, owner/link/template checks and safe JSON/redirect result patterns in `Portal/Controllers/ChatsController.cs`
- [X] T040 [US1] Add `Send` action button and modal host to Links action grid to `Portal/Views/Chats/_LinksTab.cshtml`
- [X] T041 [US1] Modal transport/template switching, preview request/update and duplicate submit guard in `Portal/wwwroot/js/link-message-send.js`
- [X] T042 [US1] `link-message-send.js` and modal partial hooks in chat editor view/scripts
- [X] T043 [US1] Add Serilog logging for send requested/provider accepted/provider failed/local-test adapter used without raw recipient in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`

**Checkpoint**: US1 works independently: a link can be sent to one recipient from Links tab using system fallback default and local/test provider.

---

## Phase 4: User Story 2 - Set up email and SMS templates (Priority: P1)

**Goal**: The user manages HTML email templates and plain text SMS templates on the sidebar page of `Templates`.

**Independent Test**: open `Templates`, create email template and SMS template with `{{link_url}}`, see them in the list and choose them in send modal only for matching transport.

### Tests / Verification for User Story 2

- [X] T044 [P] [US2] Add backend tests for template CRUD, ownership, transport filtering and Create/Edit POST missing-antiforgery/server-validation rejection in `Portal.Tests/LinkMessages/LinkMessageTemplateServiceTests.cs` and `Portal.Tests/LinkMessages/LinkMessageTemplateControllerSecurityTests.cs`
- [X] T045 [P] [US2] Add backend tests for required `{{link_url}}`, field length and transport-specific validation in `Portal.Tests/LinkMessages/LinkMessageTemplateServiceTests.cs`
- [X] T046 [P] [US2] Backend tests for safe HTML allowlist sanitization on save in `Portal.Tests/LinkMessages/HtmlTemplateSanitizerTests.cs`
- [X] T047 [P] [US2] Add Playwright test for sidebar `Templates`, create/edit email template and sanitized preview to `Portal.UiTests/FB-014-send-link-templates.cs`
- [X] T048 [P] [US2] Add Playwright test for create/edit SMS template and transport-filtered modal dropdown to `Portal.UiTests/FB-014-send-link-templates.cs`

### Implementation for User Story 2

- [X] T049 [US2] Safe HTML allowlist sanitizer in `Portal/Services/LinkMessages/HtmlTemplateSanitizer.cs`
- [X] T050 [US2] Implement template CRUD, owner checks, transport validation and sanitized save in ZZXPH0Z
- [X] T051 [US2] Add `LinkMessageTemplatesController` GET Index/Create/Edit and POST Create/Edit actions with `[ValidateAntiForgeryToken]`, server-side validation, owner checks and safe redirect/result patterns in `Portal/Controllers/LinkMessageTemplatesController.cs`
- [X] T052 [US2] Add Templates sidebar item and selected-state logic to `Portal/Views/Shared/_Navigation.cshtml`
- [X] T053 [US2] Create Templates index table with email/SMS sections and actions in `Portal/Views/LinkMessageTemplates/Index.cshtml`
- [X] T054 [US2] Create shared template form partial with transport-specific fields in `Portal/Views/LinkMessageTemplates/_Form.cshtml`
- [X] T055 [US2] Create view using ibox/Bootstrap/Font Awesome in `Portal/Views/LinkMessageTemplates/Create.cshtml`
- [X] T056 [US2] Create edit view using ibox/Bootstrap/Font Awesome in `Portal/Views/LinkMessageTemplates/Edit.cshtml`
- [X] T057 [US2] Integrate user templates into send modal template dropdown lookup in `Portal/Services/LinkMessages/LinkMessageTemplateService.cs`
- [X] T058 [US2] Serilog logging for template created/updated/sanitized/rejected without raw HTML body in `Portal/Services/LinkMessages/LinkMessageTemplateService.cs`

**Checkpoint**: US2 works independently: the user can create/edit ZZXPH1Z templates and see them in matching send modal dropdowns.

---

## Phase 5: User Story 3 - Use the default template (Priority: P1)

**Goal: the user assigns one default email template and one default SMS template; send modal auto-selects user default and blocks delete of current default without replacement.

**Independent Test: create multiple templates, set default per transport, open send modal and verify selected defaults; attempt to delete current default and verify blocked warning.

### Tests / Verification for User Story 3

- [X] T059 [P] [US3] Backend tests for atomic default switch per owner/transport
- [X] T060 [P] [US3] Add backend tests for blocked delete of current default without replacement and system fallback behavior before user default
- [X] T061 [P] [US3] Add schema tests for filtered unique default indexes to `Portal.Tests/LinkMessages/LinkMessageSchemaTests.cs`
- [X] T062 [P] [US3] Add Playwright test for set default email/SMS and modal auto-selection in `Portal.UiTests/FB-014-send-link-templates.cs`
- [X] T063 [P] [US3] Add Playwright test for delete confirmation and blocked current-default delete notification to `Portal.UiTests/FB-014-send-link-templates.cs`

### Implementation for User Story 3

- [X] T064 [US3] Implement atomic `SetDefaultAsync` clearing previous default in the same owner/transport in `Portal/Services/LinkMessages/LinkMessageTemplateService.cs`
- [X] T065 [US3] Blocked delete of current user default unless replacement exists in ZZXPH0Z
- [X] T066 [ZUS3] Add POST `SetDefault` and `Delete` actions with antiforgery and owner checks in `Portal/Controllers/LinkMessageTemplatesController.cs`
- [X] T067 [US3] Add default badges, set-default actions and delete confirmation buttons to `Portal/Views/LinkMessageTemplates/Index.cshtml`
- [X] T068 [US3] Ensure send modal effective default selection prefers user default over system fallback in `Portal/Services/LinkMessages/LinkMessageTemplateService.cs`
- [X] T069 [US3] Add user-facing TempData notifications for default changed and blocked default delete to `Portal/Controllers/LinkMessageTemplatesController.cs`
- [X] T070 [US3] Serilog logging for default changed/delete blocked without template body in `Portal/Services/LinkMessages/LinkMessageTemplateService.cs`

**Checkpoint: US3 operates independently: default selection is deterministic and protected from accidental delete.

---

## Phase 6: User Story 4 - Consider Quota and Submission Status (Priority: P2)

**Goal: verifies transport entitlement, provider enabled state and `MonthlyMessages` quota before send, consume quota only after provider acceptance and records safe status history.

**Independent Test**: user without SMS capability sees SMS blocked; quota-reached user is blocked before provider call; provider-accepted send records attempt and quota usage; provider-failed attempt records failed status without successful-send quota consume.

### Tests / Verification for User Story 4

- [X] T071 [P] [US4] Add backend tests for SMS capability disabled and provider disabled states in `Portal.Tests/LinkMessages/LinkMessageDeliveryServiceTests.cs`
- [X] T072 [P] [US4] Add backend tests for quota blocked before provider call and no duplicate consume in `Portal.Tests/LinkMessages/LinkMessageDeliveryServiceTests.cs`
- [X] T073 [P] [US4] Add backend tests for provider accepted consumes `QuotaKeys.MonthlyMessages` with source type `LinkSend` in `Portal.Tests/LinkMessages/LinkMessageDeliveryServiceTests.cs`
- [X] T074 [P] [US4] Add backend tests for provider failed status without successful-send quota consumption
- [X] T075 [P] [US4] Add Playwright test for SMS disabled state, quota blocked notification and provider failed notification to `Portal.UiTests/FB-014-send-link-templates.cs`

### Implementation for User Story 4

- [X] T076 [US4] Integrate `IQuotaService.CheckAsync` before provider call and map quota block to `LinkSendAttempt` status in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`
- [X] T077 [US4] Integrate `IQuotaService.ConsumeAsync` after provider accepted with source type `LinkSend` and attempt id in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`
- [X] T078 [US4] Implement SMS entitlement check using current plan assignment/capability or settings reader in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`
- [X] T079 [US4] Implement provider enabled/settings checks for SMTP/Twilio/local-test mode in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`
- [X] T080 [US4] Persist provider status, failure category, provider message id and quota use id in ZZXPH0Z
- [X] T081 Add optional last-send status display without raw recipient to Links tab row in `Portal/Views/Chats/_LinksTab.cshtml`
- [X] T082 Add safe user-facing notifications for quota blocked, transport disabled, provider unavailable and provider failed in `Portal/Controllers/ChatsController.cs`
- [X] T083 Add Serilog logging for quota blocked/consumed, transport disabled and provider failure categories without secrets/PII

**Checkpoint: US4 operates independently: quota and transport/provider status are enforced and diagnosable.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final check and overall improvements.

- [X] T084 Update `specs/FB-014-send-link-templates/quickstart.md` with actual test filters, provider local/test mode notes and schema verification notes after implementation
- [X] T085 Check `.env.example` files containing the canonical FB-014 placeholders `LinkDelivery__Mode`, `LinkDelivery__Smtp__Host`, `LinkDelivery__Smtp__Port`, `LinkDelivery__Smtp__UseSsl`, `LinkDelivery__Smtp__FromEmail`,`LinkDelivery__Smtp__Username`, `LinkDelivery__Smtp__Password`, `LinkDelivery__Twilio__AccountSid`, `LinkDelivery__Twilio__AuthToken` and `LinkDelivery__Twilio__FromPhoneNumber` in `Portal/.env.example` and ZZXPH12Z, contain no real secrets, and thatZZXPH13ZZ/ZZXPH14ZZ remain unchanged unless shared delivery config was introduced
- [X] T086 Check no hardcoded SMTP/Twilio credentials, connection strings and raw secrets in `Portal/`, `Database/`, `specs/FB-014-send-link-templates/` and `Util/`; task does not change files
- [ ] T087 Execute `dotnet build Portal.sln`; the task does not change files
- [X] T088 Execute `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB014`; the task does not change files
- [X] T089 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d`; task does not change files
- [X] T090 Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB014`; if the compose stack was raised for test only, stop `docker compose -f Util/docker-compose.yml down`; task does not change files
- [X] T091 Check no direct `playwright.Chromium.LaunchAsync(...)` calls in `Portal.UiTests/FB-014-send-link-templates.cs`; the task does not change files
- [ ] T092 Check Database schema compare/sync plan for remote development/test MS SQL target and no destructive changes to existing ChatLinks/quota/provider/Identity tables; task does not change files
- [ ] T093 Check post-sync smoke insert/select for email template, SMS template, default uniqueness and send attempt quota usage link; task does not change files
- [X] T094 Check observability: template lifecycle, send requested, quota blocked, provider accepted/failed, local-test adapter andforbidden access log events exist without raw recipient/full body/secrets
- [ ] T095 Check UI desktop/mobile for `Portal/Views/LinkMessageTemplates/Index.cshtml`, `Portal/Views/LinkMessageTemplates/_Form.cshtml` and send modal in `Portal/Views/Chats/_LinksTab.cshtml`: no overlap, no horizontal overflow, empty/error states; task does not change files
- [ ] T096 Check keyboard access for Templates actions and Send Link modal primary/secondary controls
- [X] T097 Check compliance with `docs/Portal-UI-Conventions.md`: existing tabs remain stable, delete uses shared confirmation dialog, save/send results use notification stack, Font Awesome icons used; task does not change files
- [X] T098 Check that default route/topbar/profile/search changed and sidebar only adds agreed `Templates` item in `Portal/Program.cs` and `Portal/Views/Shared/_Navigation.cshtml`; task does not change files

**Execution notes (2026-05-16)**:
- T087 attempted via `dotnet build Portal.sln --no-restore`; .NET projects built, but `Database/Database.sqlproj` failed under `dotnet` CLI because local SSDT targets are unavailable.
- T092/T093 require a selected remote development/test MS SQL target and controlled schema compare/sync; not executed in this local run.
- T095/T096 remain manual visual/keyboard QA items; FB-014 Playwright coverage passed for sidebar Templates, send modal, local/test send, last-send status and mobile overflow smoke.

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks all user stories.
- **US1 Send Link (Phase 3)**: depends on Foundation; MVP slice using system fallback default and local/test provider.
- **US2 Templates CRUD (Phase 4)**: depends on Foundation; can run after US1 or in parallel after sharedtemplate service/model contracts exist, but send modal dropdown validation depends on US1 modal integration.
- **US3 Default Template (Phase 5)**: depends on US2 because it needs user templates and Templates page actions.
- **US4 Quota and Send Status (Phase 6)**: depends on US1 delivery service and existing quota foundation; can be implemented after US1, while some tests can be authored in parallel with US2/US3.
- **Final Phase**: After the selected user stories

## Parallel Execution Examples

### Foundation

```text
T013 schema tests, T015 EF models, T017 view models, T019 service interfaces, T020 provider contracts and T021 log constants can run in parallel after setup directories exist.
T023 env examples and T025 no-secret/no-migration tests can proceed in parallel with EF model work.
```

### User Story 1

```text
T027-T030 backend tests and T031-T032 Playwright tests can be authored in parallel.
T033 recipient normalization, T034 renderer and T035 local/test provider can be implemented in parallel before T038 delivery orchestration.
T040 view modal host and T041 JavaScript behavior can proceed in parallel after T039 route shape is stable.
```

### User Story 2

```text
T044-T046 backend tests and T047-T048 UI tests can be authored in parallel.
T049 sanitizer and T050 template service can proceed while T053-T056 views are scaffolded after controller route names are known.
```

### User Story 3

```text
T059-T061 backend/schema tests and T062-T063 Playwright tests can be authored in parallel.
T064 default switch service and T067 UI action rendering can proceed in parallel after US2 CRUD exists.
```

### User Story 4

```text
T071-T074 backend tests and T075 Playwright test can be authored in parallel.
T076-T080 delivery service quota/provider status work can proceed while T081-T082 UI status/notification mapping is prepared.
```

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1.
4. Validate: user can send a selected active link to one recipient using system fallback default and local/test provider.

### Incremental Delivery

1. Add US2 Templates CRUD and verify templates can be selected in send modal.
2. Add US3 default template policy and blocked default delete.
3. Add US4 quota/provider status hardening.
4. Run final build, backend tests, Playwright UI tests, Database schema compare/sync validation, env/secrets review and UI convention review.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add microservices, queues, background workers, new UI framework, icon pack or frontend build pipeline.
- Use existing `IQuotaService`, `ISettingsReader`, `ProviderSettings`, `PlanCapabilities`, `QuotaUsageEvents` and `ChatLinks` foundations where possible.
- SMTP/Twilio real providers must not hardcode credentials; local/test adapter must be explicit and logged.
- Do not log raw recipient, full rendered body, provider secrets, SMTP/Twilio credentials, link password or antiforgery token.
- New schema changes belong in the `Database` project and remote DB sync must use schema compare/sync.
- Feature-specific Playwright tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
