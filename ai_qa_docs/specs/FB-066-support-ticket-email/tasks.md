# Tasks: FB-066 Email Ticket Technical Support

**Input data**: Design documents from `specs/FB-066-support-ticket-email/`
**Preconditions**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/support-ticket-contract.md](contracts/support-ticket-contract.md), [quickstart.md](quickstart.md)

**Tests**: mandatory because the feature changes backend orchestration, validation, Identity context, DB schema/EF access,Email delivery integration, rate limit, observability and support-widget behavior. Backend tests go to `Portal.Tests`.Playwright UI tests run in `Portal.UiTests/FB-066-support-ticket-email.cs` and must use `Portal.UiTests/UiBrowserLauncher.cs`.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: You can run in parallel if the files are different and there is no dependency.
- **[Story]**: user story label (`US1`, `US2`, `US3`, `US4`) is indicated only in user stories phases.
- Each task contains an exact path to the file or explicitly states that the files do not change.

## Phase 1: Setup (General Training)

**Appointment**: Confirm context, local reference points and existing integration seams without changing behavior.

- [x] T001 Verify the feature/spec/planZ context for `FB-066-support-ticket-email` in `specs/FB-066-support-ticket-email/spec.md`, `specs/FB-066-support-ticket-email/plan.md` and `AGENTS.md` without changing files
- [x] T002 [P] Verify support-widget UI reference in `docs/Portal-UI-Conventions.md`, `UILib/chat_view.html`, `UILib/notifications.html`, `Portal/Views/Shared/_SupportChatWidget.cshtml`, `Portal/wwwroot/js/script.js` and `Portal/wwwroot/css/style.css` without copying demo dependencies
- [x] T003 [P] Confirm existing support-chat stream/RAG flow in `Portal/Controllers/SupportChatController.cs`, `Portal/Services/SupportChat/SupportChatStreamingService.cs`, `Portal/Services/SupportChat/SupportChatPromptBuilder.cs` and `Portal/Models/SupportChat/SupportChatStreamEventViewModel.cs` without changing files
- [x] T004 [P] Convert current email gateway and provider settings seam to `Portal/Services/Delivery/ILinkDeliveryProvider.cs`, `Portal/Services/Delivery/SmtpLinkDeliveryProvider.cs`, `Portal/Services/Delivery/LocalTestLinkDeliveryProvider.cs`, `Portal/Services/EventNotifications/EventEmailDeliveryAdapter.cs`, `Portal/Services/Settings/SettingsReader.cs` and `Database/dbo/PostDeployment/SeedSettings.sql` without changing files
- [x] T005 [P] Confirm existing support-chat backend/UI test patterns in `Portal.Tests/SupportChat/FB045_SupportChatControllerTests.cs`, `Portal.Tests/SupportChat/FB046_SupportChatRagTests.cs`, `Portal.UiTests/FB-045-support-chat-widget.cs` and `Portal.UiTests/FB-046-support-chat-rag.cs` without changing files

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: add a common schema/EF/contracts/DI framework that all user stories need.

**Critical: You cannot start a user story work until this phase is complete.

- [x] T006 Create SQL table object `dbo.SupportTickets` with FK/check constraints/indexes in `Database/dbo/Tables/SupportTickets.sql`
- [x] T007 `dbo/Tables/SupportTickets.sql` as Build Include in `Database/Database.sqlproj` without SQL users/logins/server principals/role memberships
- [x] T008 Add active baseline recipient setting `SupportTicket.RecipientEmail = artem.oganesyan@gmail.com` in `Database/dbo/PostDeployment/SeedSettings.sql` without changing existing `SmtpEmail` secret references
- [x] T009 Add schema/sqlproj tests for `SupportTickets` constraints/indexes and receiver seed in `Portal.Tests/SupportChat/FB066_SupportTicketSchemaTests.cs`
- [x] T010 [P] Create EF entity/enums `SupportTicket`, `SupportTicketStatus`, `SupportTicketCriticality` and `SupportTicketContactMethod` in `Portal/Models/SupportChat/SupportTicket.cs`
- [x] T011 Sync EF `DbSet<SupportTicket>` and table mapping for `dbo.SupportTickets` in `Portal/Data/ApplicationDbContext.cs`
- [x] T012 [P] Create runtime draft and user-context models in `Portal/Models/SupportChat/SupportTicketDraft.cs` and `Portal/Models/SupportChat/SupportChatUserContext.cs`
- [x] T013 Add optional `TicketDraftId` stream request/event fields in `Portal/Models/SupportChat/SupportChatStreamRequestViewModel.cs` and `Portal/Models/SupportChat/SupportChatStreamEventViewModel.cs`
- [x] T014 [P] Create support-ticket service contracts/results in `Portal/Services/SupportChat/ISupportTicketServices.cs`
- [x] T015 [P] Create in-memory page-session draft store using server-owned draft ids in `Portal/Services/SupportChat/SupportTicketDraftStore.cs`
- [x] T016 [P] Create support-ticket log event constants and safe metric labels in `Portal/Services/SupportChat/SupportTicketLogEvents.cs`
- [x] T017 `ISupportChatStreamingService.StartStream` to accept `SupportChatUserContext` in `Portal/Services/SupportChat/ISupportChatStreamingService.cs`
- [x] T018 Update authenticated Identity user/login extraction and stream service call in `Portal/Controllers/SupportChatController.cs`
- [x] T019 Support-ticket services and draft store dependencies in `Portal/Program.cs`
- [x] T020 Add reusable FB066 backend test doubles/helpers for Identity context, draft store, fake delivery and fake bot client in `Portal.Tests/SupportChat/FB066_SupportTicketTestDoubles.cs`
- [x] T021 Add reusable FB066 UI route/stream helpers in `Portal.UiTests/FB-066-support-ticket-email.cs`

**Checkpoint**: DB/EF/contracts/DI foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Start creating a ticket in support chat (Priority: P1)

**Purpose**: The authorized user with an explicit ticket intent is included in the ticket collection flow, and the usual support questions continue the existing FB-046 RAG path.

**Independent verification**: send `Please create a support ticket` in support-widget and verify next support response asks for missing ticket data; send a normal product question and verify existing RAG response path is used without ticket draft.

### Tests / Verification for User History 1

- [x] T022 [P] [US1] Add backend tests for explicit ticket intent, all-fields-in-first-message detection and non-ticket RAG fallback in `Portal.Tests/SupportChat/FB066_SupportTicketIntentTests.cs`
- [x] T023 [P] [US1] Add controller tests for authenticated `SupportChatUserContext`, antiforgery-preserving POST stream and no ticket flow for anonymous challenge in `Portal.Tests/SupportChat/FB066_SupportChatControllerTests.cs`
- [x] T024 [US1] Playwright explicit ticket intent and non-ticket regression scenarios in `Portal.UiTests/FB-066-support-ticket-email.cs`

### Implementation of user history 1

- [x] T025 Implement deterministic support-ticket intent detector with safe keyword/synonym handling in `Portal/Services/SupportChat/SupportTicketIntentDetector.cs`
- [x] T026 [US1] Integrate ticket intent branching before provider RAG request in `Portal/Services/SupportChat/SupportChatStreamingService.cs`
- [x] T027 [US1] Emit ticket collection stream messages with server draft id when ticket flow starts in `Portal/Services/SupportChat/SupportChatStreamingService.cs`
- [x] T028 [US1] Persist current page-session `TicketDraftId` only in memory, not localStorage, in `Portal/wwwroot/js/script.js`
- [x] T029 [US1] Add hidden/request wiring for `TicketDraftId` inside existing support chat form in `Portal/Views/Shared/_SupportChatWidget.cshtml` and `Portal/wwwroot/js/script.js`
- [x] T030 [US1] Update support prompt guardrails so the model does not claim ticket delivery unless server confirms it in `Portal/Services/SupportChat/SupportChatPromptBuilder.cs`
- [x] T031 [US1] Add sanitized Serilog/debug events for intent detected, draft started and non-ticket fallback in `Portal/Services/SupportChat/SupportChatStreamingService.cs`
- [x] T032 [US1] Keep existing stream event parsing compatible with `accepted`, `token`, `completed`, `error` and `interrupted` in `Portal/wwwroot/js/script.js`
- [x] T033 [US1] Verify US1 manual smoke notes for `/Chats` support-widget intent/non-ticket paths in `specs/FB-066-support-ticket-email/quickstart.md`

**Checkpoint: US1 is functional and verifiable independently: ticket intent starts collection flow; non-ticket chat still uses RAG.

---

## Phase 4: User History 2 - Collect mandatory ticket data (Priority: P1)

**Purpose**: The server collects description, Identity login, criticality, contact method and contact value, specifies only missing/invalid questions and does not submit before all fields are valid.

**Independent verification**: pass ticket flow step-by-step and verify identity login comes from ASP.NET Core Identity, criticality/contact are normalized/validated, and no delivery happens while required fields are missing.

### Tests / Verification for User History 2

- [x] T034 [P] [US2] Add backend draft merge/extraction tests for problem description, Identity login authority and reuse of history-provided values in `Portal.Tests/SupportChat/FB066_SupportTicketDraftTests.cs`
- [x] T035 [P] [US2] Add backend validation tests for criticality synonyms, ambiguous criticality, email contact, phone contact and invalid contact correction in `Portal.Tests/SupportChat/FB066_SupportTicketValidationTests.cs`
- [x] T036 [P] [US2] Backend tests proving no delivery is attempted before all required fields are valid in `Portal.Tests/SupportChat/FB066_SupportTicketDraftTests.cs`
- [x] T037 [US2] Playwright missing-field prompts and invalid-contact correction flow in `Portal.UiTests/FB-066-support-ticket-email.cs`

### Implementation of user history 2

- [x] T038 [P] [US2] Implement ticket field extractor/normalizer for problem, criticality, contact method and contact value in `Portal/Services/SupportChat/SupportTicketFieldExtractor.cs`
- [x] T039 Implement deterministic criticality/contact validators in `Portal/Services/SupportChat/SupportTicketFieldValidator.cs`
- [x] T040 [US2] Draft merge policy and one-question-next prompt selection in ZZXPH0Z
- [x] T041 [US2] Use authenticated `SupportChatUserContext.Login` as non-overridable `IdentityLogin` in `Portal/Services/SupportChat/SupportTicketDraftService.cs`
- [x] T042 [US2] Integrate draft update and missing-field response generation into `Portal/Services/SupportChat/SupportChatStreamingService.cs`
- [x] T043 [US2] Ensure draft state survives support-widget turns but is cleared on page reload/navigation by keeping client draft id out of localStorage in `Portal/wwwroot/js/script.js`
- [x] T044 [US2] Add safe degraded-state response when Identity login is missing in `Portal/Services/SupportChat/SupportChatStreamingService.cs`
- [x] T045 [US2] Add sanitized Serilog/debug events for field accepted, missing, invalid and draft degraded outcomes in `Portal/Services/SupportChat/SupportTicketDraftService.cs`

**Checkpoint**: US2 independently proves complete server-owned field collection without premature delivery.

---

## Phase 5: User Story 3 - Send a ticket and show the result (Priority: P1)

**Purpose**: after a complete valid draft, Portal persists a `SupportTicket`, enforces 3-per-24-hours limit, sends one plain-text email through the current email gateway and shows success/error copy in the widget.

**Independent verification**: use fake/current email gateway success, failure, duplicate and rate-limit cases; verify persisted status, plain-text body/recipient, one-email guarantee and visible widget result.

### Tests / Verification for User History 3

- [x] T046 [P] [US3] Add backend persistence/status transition tests for `PendingDelivery`, `Sent`, `DeliveryFailed` and `RateLimitedRejected` in `Portal.Tests/SupportChat/FB066_SupportTicketPersistenceTests.cs`
- [x] T047 [P] [US3] Add backend delivery adapter tests for recipient setting, subject, plain-text body and current page summary without raw HTML in `Portal.Tests/SupportChat/FB066_SupportTicketDeliveryTests.cs`
- [x] T048 [P] [US3] Add backend provider success/failure/disabled/missing mapping tests in `Portal.Tests/SupportChat/FB066_SupportTicketDeliveryTests.cs`
- [x] T049 [P] [US3] Add backend rolling 24-hour rate-limit and duplicate submit suppression tests in `Portal.Tests/SupportChat/FB066_SupportTicketRateLimitTests.cs`
- [x] T050 [P] [US3] Add backend tests for success/error stream copy and no success on provider failure in `Portal.Tests/SupportChat/FB066_SupportTicketStreamingTests.cs`
- [x] T051 [US3] Add Playwright all-fields-in-one-message success, provider failure/rate-limit error and no direct browser email call checks in `Portal.UiTests/FB-066-support-ticket-email.cs`

### Implementation of user history 3

- [x] T052 Implement support-ticket plain-text subject/body builder in `Portal/Services/SupportChat/SupportTicketMessageBuilder.cs`
- [x] T053 Implement support ticket recipient reader over `ProviderSettings` in `Portal/Services/SupportChat/SupportTicketRecipientSettingsReader.cs`
- [x] T054 Implement MVP email delivery adapter over current `ILinkDeliveryProvider` in `Portal/Services/SupportChat/SupportTicketEmailDeliveryAdapter.cs`
- [x] T055 [US3] Implement submission service for creating pending record, delivery attempt and status update in ZZXPH0Z
- [x] T056 [US3] Implement rolling 24-hour rate limit query counting `PendingDelivery`, `Sent` and `DeliveryFailed` in `Portal/Services/SupportChat/SupportTicketSubmissionService.cs`
- [x] T057 [US3] Implement owner/idempotency-key duplicate suppression and reuse of existing accepted/pending outcome in `Portal/Services/SupportChat/SupportTicketSubmissionService.cs`
- [x] T058 [US3] Integrate automatic submit after final valid field and post-delivery stream result in `Portal/Services/SupportChat/SupportChatStreamingService.cs`
- [x] T059 [US3] Ensure provider failure, missing recipient and rate-limit cases show recoverable later-try copy in `Portal/Services/SupportChat/SupportChatStreamingService.cs`
- [x] T060 [US3] Ensure widget marks final support message as received/interrupted consistently for success/error delivery results in `Portal/wwwroot/js/script.js`
- [x] T061 [US3] Add sanitized delivery attempted/accepted/failed/rate-limited/duplicate logging and metrics without raw problem/contact/body in `Portal/Services/SupportChat/SupportTicketSubmissionService.cs`

**Checkpoint**: US3 independently proves email delivery, persistence, rate limit, duplicate suppression and user-visible result.

---

## Phase 6: User Story 4 - Save the Way for the Future of Transport (Priority: P2)

**Purpose**: support-ticket payload/status/delivery boundary does not depend on SMTP-specific UI or orchestration and can accept future transports without changing required user fields or widget placement.

**Independent verification**: review/test service dependencies and persisted records: orchestration depends on support-ticket delivery contract, transport metadata is isolated, and UI does not expose email-specific fields beyond the MVP success/failure copy.

### Tests / Verification for User History 4

- [x] T062 Add architecture/unit tests proving orchestration depending on support-ticket delivery boundary, not `SmtpLinkDeliveryProvider`, in `Portal.Tests/SupportChat/FB066_SupportTicketTransportBoundaryTests.cs`
- [x] T063 [P] [US4] Add tests proving `SupportTicket` business fields remain transport-agnostic while MVP stores `TransportKey = Email` metadata in `Portal.Tests/SupportChat/FB066_SupportTicketTransportBoundaryTests.cs`
- [x] T064 [US4] Add review checklist for future non-email transport boundary in `specs/FB-066-support-ticket-email/quickstart.md`

### Implementation of user history 4

- [x] T065 [US4] Extract transport-agnostic delivery request/result interfaces from email adapter into `Portal/Services/SupportChat/ISupportTicketDeliveryTransport.cs`
- [x] T066 [US4] Update `SupportTicketSubmissionService` to call only `ISupportTicketDeliveryTransport` and store safe `TransportKey` metadata in `Portal/Services/SupportChat/SupportTicketSubmissionService.cs`
- [x] T067 [US4] Keep MVP email adapter as the only registered transport while preserving future registration path in `Portal/Program.cs`
- [x] T068 [US4] Verify no new UI fields, navigation items or ChatWebApp changes were introduced for transport routing in `Portal/Views/Shared/_SupportChatWidget.cshtml`, `Portal/wwwroot/js/script.js` and `ChatWebApp/` without changing files

**Checkpoint**: US4 independently proves the future-transport seam without expanding MVP scope.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, documentation of results and closeout.

- [x] T069 [P] Check the absence of direct Playwright browser launch outside `Portal.UiTests/UiBrowserLauncher.cs` using `rg "Chromium.LaunchAsync" Portal.UiTests` without changing files
- [x] T070 [P] Check absence of raw ticket PII, contact values, plain-text email body, provider secrets and raw current pagein logs/debug details by reviewing `Portal/Services/SupportChat/SupportTicket*.cs` and `Portal/Services/SupportChat/SupportChatStreamingService.cs` without changing files
- [x] T071 `.env.example`, `Portal/.env.example` and `Util/.env.portal.example` remain unchanged unless a new non-secret setting placeholder was actually introduced in those files
- [x] T072 Perform targeted backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB066` and record result in `specs/FB-066-support-ticket-email/quickstart.md`
- [x] T073 App-only build `dotnet build Portal/Portal.csproj --no-restore`; do not use `dotnet build Portal.sln` as full validation because `Database.sqlproj` requires SSDT, and record result in `specs/FB-066-support-ticket-email/quickstart.md`
- [x] T074 Perform Database/full-solution validation through Visual Studio MSBuild with SSDT, for example `MSBuild.exe Portal.sln /restore:false`, and record result in `specs/FB-066-support-ticket-email/quickstart.md`
- [x] T075 Check Database schema compare/sync plan for target DB, expected `dbo.SupportTickets`, `ProviderSettings` seed, no destructive changes and no environment-specific SQL security bindings in `Database/Database.sqlproj`, `Database/dbo/Tables/SupportTickets.sql` and `Database/dbo/PostDeployment/SeedSettings.sql`Z
- [x] T076 Check readiness `http://localhost:64921/Chats`; if needed start `docker compose -f Util/docker-compose.yml up --build -d` and record whether compose was started in `specs/FB-066-support-ticket-email/quickstart.md`
- [x] T077 UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_066_support_ticket_email` and record result in `specs/FB-066-support-ticket-email/quickstart.md`
- [x] T078 If compose stack was raised only for UI tests, stop `docker compose -f Util/docker-compose.yml down` and record cleanup result in `specs/FB-066-support-ticket-email/quickstart.md`
- [x] T079 Manual UI verification for support-widget desktop/mobile, missing-field state, success state, provider-failure/rate-limit state, no text/control overlap and keyboard access in `specs/FB-066-support-ticket-email/quickstart.md`
- [x] T080 Check Portal UI conventions and UILib conformance for compact chat and notification/error patterns in `docs/Portal-UI-Conventions.md`, `UILib/chat_view.html`, `UILib/notifications.html`, `Portal/Views/Shared/_SupportChatWidget.cshtml`, `Portal/wwwroot/js/script.js`Z and `Portal/wwwroot/css/style.css`Z
- [x] T081 Check non-ticket support-chat regression with existing ZZXPH2ZZ/ZZXPH3ZZ backend/UI tests or targeted smoke in `Portal.Tests/SupportChat/FB046_SupportChatRagTests.cs` and `Portal.UiTests/FB-046-support-chat-rag.cs`
- [x] T082 After successful checks update exactly `FB-066` from `[ ]` to `[x]` in `docs/Feature-Backlog.md`; if blocked, leave `[ ]` and record blocker in `specs/FB-066-support-ticket-email/quickstart.md`
- [x] T083 Check final git diff/status includes only feature-related files in `.specify/feature.json`, `AGENTS.md`, `docs/Feature-Backlog.md`, `specs/FB-066-support-ticket-email/`, `Database/`, `Portal/`, `Portal.Tests/`Z and `Portal.UiTests/` without changing files

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: depends on Phase 1 and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundation; delivers ticket-intent entry and non-ticket RAG regression.
- **US2 (Phase 4)**: depends on Foundation and US1 draft entry; delivers complete server-owned field collection without delivery side effects.
- **US3 (Phase 5)**: depends on Foundation, US1 and ZZXPH2Z; delivers persistence, email delivery, rate limit, duplicate suppression and visible result.
- **US4 (Phase 6)**: depends on Foundation and US3 delivery path; hardens future transport seam without expanding MVP.
- **Final Phase**: after selected user story scope and before final commit/closeout.

## Parallel Execution Examples

### Foundation

```text
T009 schema/sqlproj tests
T010 EF entity/enums
T012 runtime draft/user-context models
T014 service contracts/results
T015 draft store
T016 log event constants
T020 backend test doubles
T021 UI route/stream helpers
```

### US1

```text
T022 [US1] backend intent tests
T023 [US1] controller tests
T025 [US1] intent detector
```

### US2

```text
T034 [US2] draft merge/extraction tests
T035 [US2] validation tests
T038 [US2] field extractor
T039 [US2] validators
```

### US3

```text
T046 [US3] persistence/status tests
T047 [US3] delivery body tests
T048 [US3] provider mapping tests
T049 [US3] rate-limit/duplicate tests
T050 [US3] streaming copy tests
T052 [US3] message builder
T053 [US3] recipient reader
```

### US4

```text
T062 [US4] architecture boundary tests
T063 [US4] transport metadata tests
```

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete US1, US2 and US3 together, because all three are P1 and define the usable support-ticket MVP.
4. Run backend/UI checks for P1 scope before moving to US4.

### Incremental delivery

1. Foundation ready: schema/EF/contracts/DI compile.
2. US1: ticket intent starts draft while non-ticket RAG still works.
3. US2: server-owned field collection and validation.
4. US3: persistence, delivery, rate limit, duplicate suppression and user-visible result.
5. US4: future transport seam with no UI scope expansion.
6. Final phase: full checks, schema sync review, UI verification, Feature Backlog closeout.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add SQL Server users/logins/server principals/role memberships to `Database.sqlproj` Build/DACPAC/schema sync.
- Do not add a new UI framework, icon pack, frontend build pipeline, operator inbox, ticket status UI, ChatWebApp changes or second transport.
- Do not create a second SMTP/provider configuration; MVPs use current Portal email gateway through existing provider infrastructure.
- Not hardcode support recipient in C# or static JSON; use DB-backed `ProviderSettings` baseline `SupportTicket.RecipientEmail`.
- Do not store draft in browser ZZXPH0Z; unfinished MVP draft lives only for current page-session and server draft id.
- Not show success confirmation unless the provider accepted the message.
- Do not log raw problem description, full contact value, raw email body, provider credentials, raw provider payload or raw current page HTML.
- The `FB-066` backlog feature is considered complete only after successful checks, updating exactly the `FB-066` string to `docs/Feature-Backlog.md` on `[x]` and inclusion in final commit.
