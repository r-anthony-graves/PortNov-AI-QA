# Tasks: Local display timestamps and timezone-safe booking

**Input data**: Design documents from `specs/FB-064-client-timezone-timestamps/`
**Preconditions**: [spec.md](./spec.md), [plan.md](./plan.md), [research.md](./research.md), [data-model.md](./data-model.md), [quickstart.md](./quickstart.md), [contracts/](./contracts/)

**Tests**: The feature changes backend conversion/validation/data access and UI rendering, so backend tests and Playwright UI tests are mandatory.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story label from ZZXPH0Z
- All tasks contain a specific file path or `no file changes`

## Phase 1: Setup (General Training)

**Appointment**: Confirm the context of features, scope and UI references without changing behavior.

- [X] T001 Check that the current `FB-064-client-timezone-timestamps` branch and active feature dir `specs/FB-064-client-timezone-timestamps` are the same as `.specify/feature.json` (no file changes; commands: `git branch --show-current`, `Get-Content .specify/feature.json`)
- [X] T002 Check that `specs/FB-064-client-timezone-timestamps/spec.md` and `specs/FB-064-client-timezone-timestamps/plan.md` do not contain unresolved clarification markers, old non-business domain terminology, or wording without conditional visitor time display (no file changes)
- [X] T003 [P] Check UI reference pages `UILib/table_basic.html`, `UILib/form_basic.html`, `UILib/calendar.html`, `UILib/notifications.html` and save the selected approach without copying demo dependencies (no file changes)
- [X] T004 [P] Verify that the planned scope does not require changes to `Database/` and `Database.sqlproj`, and fix the expected no-schema-change in `specs/FB-064-client-timezone-timestamps/quickstart.md`
- [X] T005 [P] Inventory of current UTC-only render paths in `Portal/Views/ChatSessions/Index.cshtml`, `Portal/Views/ChatSessions/Details.cshtml`, `Portal/Views/DialogExport/Index.cshtml`, `Portal/Views/Chats/Index.cshtml`, `Portal/Views/Chats/_ClientNotificationTemplateSection.cshtml`, `Portal/Views/Chats/_WebhooksTab.cshtml`, Z`Portal/wwwroot/js/chat-session-realtime.js`Z, ZZXPH8Z, ZZZZXPH9Z (no changes)

---

## Phase 2: Foundational (Blocking time/context Base)

**Appointment**: Add general time contracts without which user stories cannot be safely implemented.
**Critical: User story work begins only after this phase is completed.

- [X] T006 Create runtime model `BrowserTimeContext` and related result records in `Portal/Services/Time/BrowserTimeContext.cs`
- [X] T007 Create a UTC normalizer for `DateTimeKind.Unspecified` in `Portal/Services/Time/UtcDateTimeNormalizer.cs`
- [X] T008 [P] Create browser timezone resolver with sanitized failure reasons in `Portal/Services/Time/BrowserTimeContextResolver.cs`
- [X] T009 Create a local date to UTC range converter in ZZXPH0Z
- [X] T010 [P] Create server-side local timestamp formatter for exports and business/visitor appointment displays in `Portal/Services/Time/LocalTimeFormatter.cs`
- [X] T011 Add time/log event constants for invalid timezone, fallback and malformed range in ZZXPH0Z
- [X] T012 Add backend tests for UTC normalization, timezone resolve, local range conversion, DST invalid/ambiguous behavior in `Portal.Tests/Time/FB064_TimeContextTests.cs`
- [X] T013 Create Portal local-time JS renderer per `client-timezone-ui-contract.md` in `Portal/wwwroot/js/portal-local-time.js`
- [X] T014 Connect `Portal/wwwroot/js/portal-local-time.js` to shared Portal layout `Portal/Views/Shared/_Layout.cshtml`
- [X] T015 Create ChatWebApp local-time JS renderer per `client-timezone-ui-contract.md` in `ChatWebApp/wwwroot/js/chat-client-local-time.js`
- [X] T016 Connect `ChatWebApp/wwwroot/js/chat-client-local-time.js` to public chat page `ChatWebApp/Pages/Link.cshtml`
- [X] T017 Create feature UI test scaffold with `UiBrowserLauncher` only in `Portal.UiTests/FB-064-client-timezone-timestamps.cs`
- [X] T018 Check absence of direct `playwright.Chromium.LaunchAsync(...)` outside `Portal.UiTests/UiBrowserLauncher.cs` after test scaffold changes (no file changes)

**Checkpoint**: time helpers, JS renderers and UI test scaffold are ready.

---

## Phase 3: User History 1 - Portal timestamps in local operator time (Priority: P1)

**Purpose**: Portal operator sees user-facing timestamps in browser timezone with short timezone name and numeric UTC offset.
**Independent verification**: One UTC instant is displayed differently in `America/Los_Angeles` and `America/New_York` on Sessions list/detail and Dialog Export preview.

### Testing/testing for US1

- [X] T019 [P] [US1] Add backend serialization/normalization tests for Portal dashboard rows and Portal realtime payload timestamp contracts in `Portal.Tests/ChatSessions/FB064_PortalTimestampDisplayTests.cs`
- [X] T020 [P] [US1] Add Playwright tests for Sessions list/detail local timestamp rendering, including Debug Panel entries when available, in `Portal.UiTests/FB-064-client-timezone-timestamps.cs`
- [X] T021 [P] [US1] Add Playwright assertions for Portal realtime appended message/attachment timestamps to `Portal.UiTests/FB-064-client-timezone-timestamps.cs`

### Implementation of US1

- [X] T022 [US1] Normalize UTC instants and ensure ISO UTC payloads in `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`, `Portal/Services/ChatSessions/ChatSessionRealtimeEventService.cs`, `Portal/Services/ChatSessions/ChatSessionRealtimeNotifier.cs`, `Portal/Controllers/ChatSessionRealtimeEventsController.cs`
- [X] T023 [US1] Replace UTC-only labels/markup with `<time class="js-local-time">` contract in `Portal/Views/ChatSessions/Index.cshtml`
- [X] T024 [US1] Replace transcript, summary, state and Debug Panel entry timestamps with local-time DOM contract in `Portal/Views/ChatSessions/Details.cshtml`
- [X] T025 [P] [US1] Replace attachment uploaded timestamp markup with local-time DOM contract in `Portal/Views/ChatSessionAttachments/Index.cshtml`
- [X] T026 [P] [US1] Replace local-display timestamp labels, or explicitly preserve UTC/audit labels where required, in templates, contacts, usage and event notification settings views in `Portal/Views/LinkMessageTemplates/Index.cshtml`, `Portal/Views/Chats/Index.cshtml`, `Portal/Views/Chats/_ClientNotificationTemplateSection.cshtml`, `Portal/Views/Chats/_EventRecipientRows.cshtml`, `Portal/Views/Chats/_WebhooksTab.cshtml`, `Portal/Views/Contacts/Index.cshtml`, `Portal/Views/Usage/Index.cshtml`
- [X] T027 [P] [US1] Replace calendar list/detail UTC-only display where user-facing in `Portal/Views/Calendars/Index.cshtml`, `Portal/Views/Calendars/Details.cshtml`, `Portal/Views/Calendars/_CalendarSettingsTab.cshtml`
- [X] T028 [P] [US1] Replace Dashboard timestamp displays with local-time DOM contract in `Portal/Views/Home/Main.cshtml`
- [X] T029 [US1] Update Portal realtime formatting to use `portal-local-time.js` instead of `toISOString().slice(...)` and time-only values in `Portal/wwwroot/js/chat-session-realtime.js`
- [X] T030 [US1] Log local-time fallback or malformed timestamp cases without raw PII in `Portal/wwwroot/js/portal-local-time.js` and `Portal/Services/Time/TimeContextLogEvents.cs`
- [X] T031 [US1] Manually verify Portal desktop/mobile timestamp columns for no overlap and readable suffix/offset in `Portal/Views/ChatSessions/Index.cshtml`, `Portal/Views/ChatSessions/Details.cshtml`, `Portal/Views/Chats/Index.cshtml`, `Portal/Views/Chats/_EventRecipientRows.cshtml`, `Portal/Views/Chats/_WebhooksTab.cshtml` (no file changes)

**Checkpoint**: US1 independently passes backend and UI verification for Portal local timestamps.

---

## Phase 4: User History 2 - ChatWebApp timestamps in local visitor time (Priority: P1)

**Purpose**: ChatWebApp visitor sees transcript/realtime timestamps in the timezone of their browser.
**Independent verification**: The same `CreatedUtc` displays differently in the two browser timezones, while the `datetime` remains UTC.

### Testing/testing for US2

- [X] T032 [P] [US2] Add backend tests for ChatWebApp UTC message payloads in `Portal.Tests/ChatSessions/FB064_ChatWebAppTimestampTests.cs`
- [X] T033 [P] [US2] Playwright tests for ChatWebApp initial transcript and realtime appended local timestamps

### Implementation of US2

- [X] T034 [US2] Ensure ChatWebApp transcript view models expose explicit UTC ISO values in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T035 [US2] Update initial transcript markup to use local-time DOM contract in `ChatWebApp/Pages/Link.cshtml`
- [X] T036 [US2] Update realtime event payload created timestamp normalization in `ChatWebApp/Services/ChatWebAppRealtimeEventService.cs`
- [X] T037 [US2] Update realtime append formatting to use `chat-client-local-time.js` in `ChatWebApp/wwwroot/js/chat-client-session-realtime.js`
- [X] T038 [US2] Add hidden visitor browser timezone context fields for chat/appointment forms in `ChatWebApp/Pages/Link.cshtml`
- [X] T039 [US2] Manually verify ChatWebApp mobile/desktop transcript layout and timestamp suffix readability in `ChatWebApp/Pages/Link.cshtml` (no file changes)

**Checkpoint**: US2 independently passes ChatWebApp local timestamp verification.

---

## Phase 5: User History 3 - Date filters work on local browser days (Priority: P1)

**Purpose**: Dashboard, Sessions and Dialog Export filters query browser-local calendar days, not UTC days.
**Independent verification**: sessions around UTC midnight are included/excluded correctly for `America/Los_Angeles` and `America/New_York`, including DST boundary.

### Testing/testing for US3

- [X] T040 [P] [US3] Add backend tests for Dashboard local date ranges in `Portal.Tests/Dashboard/FB064_DashboardLocalDateFilterTests.cs`
- [X] T041 [P] [US3] Add backend tests for sessions local date ranges in `Portal.Tests/ChatSessions/FB064_SessionLocalDateFilterTests.cs`
- [X] T042 [P] [US3] Backend tests for Dialog Export local date ranges and DST day length
- [X] T043 [P] [US3] Add Playwright tests for filter hidden timezone fields and local-day behavior in `Portal.UiTests/FB-064-client-timezone-timestamps.cs`

### Implementation of US3

- [X] T044 [US3] Add `BrowserTimeZoneId` and `BrowserOffsetMinutes` fields to Dashboard filter model in `Portal/Models/Dashboard/DashboardAnalyticsViewModels.cs`
- [X] T045 [US3] Add browser timezone context fields to session dashboard filters in `Portal/Models/ChatSessions/ChatSessionDashboardViewModels.cs`
- [X] T046 [US3] Add browser timezone context fields to dialog export filters in `Portal/Models/DialogExport/DialogExportViewModels.cs`
- [X] T047 [US3] Use `LocalDateRangeConverter` in Dashboard query flow in `Portal/Controllers/HomeController.cs` and `Portal/Services/Dashboard/DashboardAnalyticsQueryService.cs`
- [X] T048 [US3] Use `LocalDateRangeConverter` in Sessions query flow in `Portal/Controllers/ChatSessionsController.cs` and `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`
- [X] T049 [US3] Use `LocalDateRangeConverter` and local date validation in Dialog Export query flow in `Portal/Controllers/DialogExportController.cs`, `Portal/Services/DialogExport/DialogExportFilterValidator.cs`, `Portal/Services/DialogExport/DialogExportQueryService.cs`
- [X] T050 [US3] Add hidden browser timezone fields and client filling behavior to filter forms in `Portal/Views/Home/Main.cshtml`, `Portal/Views/ChatSessions/Index.cshtml`, `Portal/Views/DialogExport/Index.cshtml`
- [X] T051 [US3] Add recoverable validation/notification handling for invalid browser timezone in `Portal/Controllers/HomeController.cs`, `Portal/Controllers/ChatSessionsController.cs`, `Portal/Controllers/DialogExportController.cs`

**Checkpoint**: US3 independently passes local date filter tests for at least LA and NY.

---

## Phase 6: User Story 5 - Appointment booking without timezone conflicts (Priority: P1)

**Purpose**: business calendar timezone remains authoritative for slots/conflicts, while visitor ambiguous phrases use visitor browser timezone and confirmation shows visitor time only when different.
**Independent verification**: business calendar `America/Los_Angeles`, visitor `America/New_York`, slot 10:00 PDT shows 1:00 PM EDT, stores UTC instant and blocks duplicate business slot.

### Testing/testing for US5

- [X] T052 [P] [US5] Backend tests for visitor-to-business timezone conversion and same-timezone visitor display suppression
- [X] T053 [P] [US5] Backend tests for duplicate business slot conflict across visitor timezones
- [X] T054 [P] [US5] Add Chat AI/runtime confirmation text tests for business/visitor display labels in `Portal.Tests/Calendars/FB064_AppointmentTimezoneTests.cs`
- [X] T055 [P] [US5] Add Playwright tests for ChatWebApp appointment confirmation with different and same visitor/business timezone to `Portal.UiTests/FB-064-client-timezone-timestamps.cs`

### Implementation of US5

- [X] T056 [US5] Add appointment visitor timezone fields to runtime/server action models in `Portal/Services/ChatAi/ChatRuntimeModels.cs` and `Portal/Services/Calendars/CalendarServerActionModels.cs`
- [X] T057 [US5] Pass visitor browser timezone from ChatWebApp request into runtime flow in `ChatWebApp/Pages/Link.cshtml`, `ChatWebApp/Pages/Link.cshtml.cs`, `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [X] T058 [US5] Add appointment time display builder for business primary and optional visitor secondary display in `Portal/Services/Calendars/AppointmentTimeDisplayService.cs`
- [X] T059 [US5] Interpret ambiguous preferred date/time in visitor timezone before business conversion in `Portal/Services/Calendars/AppointmentDateTimeParser.cs` and `Portal/Services/Calendars/AppointmentRequestParser.cs`
- [X] T060 [US5] Revalidate server-offered `slotId` or UTC instant and reject invalid/expired slot selections in `Portal/Services/Calendars/CalendarServerActionExecutor.cs`
- [X] T061 [US5] Preserve business calendar availability/conflict rules and improve DST invalid/ambiguous handling in `Portal/Services/Calendars/CalendarAvailabilityService.cs`
- [X] T062 [US5] Update appointment confirmation summaries to use `Business time` and conditional `Your time` in `Portal/Services/Calendars/AppointmentSummaryBuilder.cs` and `Portal/Services/Calendars/CalendarConfirmationText.cs`
- [X] T063 [US5] Update runtime AI messages that build booked/confirmation summaries in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T064 [US5] Log sanitized appointment timezone interpretation, invalid timezone and slot mismatch events in `Portal/Services/Calendars/CalendarLogEvents.cs`, `Portal/Services/Calendars/CalendarServerActionExecutor.cs`

**Checkpoint**: US5 independently passes appointment conversion/conflict/display tests.

---

## Phase 7: User History 4 - Export contains UTC and local columns (Priority: P2)

**Purpose**: Dialog Export downloads contain audit-friendly UTC columns plus local columns in exporting browser timezone; webhooks remain UTC-only.
**Independent verification**: CSV/XLSX/JSON/PDF export from `America/New_York` contains UTC and matching local timestamp values; webhook payload tests show no local/browser fields.

### Testing/testing for US4

- [X] T065 [P] [US4] Add package model tests for UTC plus local metadata and fallback behavior in `Portal.Tests/DialogExport/FB064_DialogExportLocalColumnsTests.cs`
- [X] T066 [P] [US4] Add CSV/XLSX/JSON/PDF writer tests for local timestamp columns in `Portal.Tests/DialogExport/FB064_DialogExportWriterLocalTimeTests.cs`
- [X] T067 [P] [US4] Add UTC-only and email/event notification `Utc` placeholder regression tests in `Portal.Tests/ChatSessions/FB064_WebhookUtcOnlyRegressionTests.cs`
- [X] T068 [P] [US4] Add Playwright test for Dialog Export download form browser timezone context in `Portal.UiTests/FB-064-client-timezone-timestamps.cs`

### Implementation of US4

- [X] T069 [US4] Add export local timezone metadata and local timestamp properties to `Portal/Models/DialogExport/DialogExportModels.cs`
- [X] T070 [US4] Build `DialogExportLocalTimeContext` from request-scoped browser timezone in `Portal/Services/DialogExport/DialogExportQueryService.cs` and `Portal/Services/DialogExport/DialogExportFileService.cs`
- [X] T071 [US4] Add local timestamp headers/rows while preserving formula neutralization in `Portal/Services/DialogExport/DialogExportCsvPackageWriter.cs`
- [X] T072 [US4] Add local timestamp cells and metadata to XLSX output in `Portal/Services/DialogExport/DialogExportXlsxWriter.cs`
- [X] T073 [US4] Add local timestamp properties/metadata to JSON output in `Portal/Services/DialogExport/DialogExportJsonWriter.cs`
- [X] T074 [US4] Add UTC plus local readable timestamp layout to PDF output in `Portal/Services/DialogExport/DialogExportPdfWriter.cs`
- [X] T075 [US4] Show export preview timestamps with browser-local renderer while preserving explicit UTC download labels in `Portal/Views/DialogExport/Index.cshtml`
- [X] T076 [US4] Verify webhook payload code remains UTC-only and email/event notification `Utc` placeholders preserve UTC semantics in `Portal/Services/EventNotifications/EventPayloadBuilder.cs`, `Portal/Services/EventNotifications/EventTemplateRenderer.cs`, `Portal/Services/EventNotifications/EventWebhookDeliveryAdapter.cs` (no file changes unless tests reveal a regression)

**Checkpoint**: US4 independently passes export and webhook UTC-only tests.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, observability, UI conformance, builds/tests and backlog closeout.

- [X] T077 [P] Update `specs/FB-064-client-timezone-timestamps/quickstart.md` with actual commands/results or blockers discovered during implementation
- [X] T078 `docs/Portal-UI-Conventions.md` conformance for notifications, no new tabs/navigation, no native confirm/alert in affected UI files (no file changes)
- [X] T079 [P] Check UILib conformance against `UILib/table_basic.html`, `UILib/form_basic.html`, `UILib/calendar.html`, `UILib/notifications.html` and confirm no demo dependencies copied (no file changes)
- [X] T080 [P] Check absence of secrets, tokens, connection strings and excessive PII in changed files and timezone logs (no file changes)
- [X] T081 Check observability: invalid timezone, fallback, malformed bounds, DST invalid/ambiguous, appointment timezoneinterpretation and slot mismatch are logged without raw message bodies in `Portal/Services/Time`, `Portal/Services/Calendars`
- [X] T082 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB064"|TimeZone|DialogExport|Calendar|Dashboard"` and record result in `specs/FB-064-client-timezone-timestamps/quickstart.md`
- [X] T083 App-only builds `dotnet build Portal/Portal.csproj --no-restore` and `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`, and record result in `specs/FB-064-client-timezone-timestamps/quickstart.md`
- [X] T084 Check that `Database/` and `Database.sqlproj` are unchanged; if changed, stop and update `specs/FB-064-client-timezone-timestamps/spec.md` and `specs/FB-064-client-timezone-timestamps/plan.md` for SSDT/MSBuild/schema sync
- [X] T085 If DB/full solution validation becomes necessary, run Visual Studio MSBuild with SSDT `MSBuild.exe Portal.sln /restore:false`; otherwise record app-only rationale in `specs/FB-064-client-timezone-timestamps/quickstart.md`;
- [X] T086 If unavailable, start stack with `docker compose -f Util/docker-compose.yml up --build -d` before UI tests (no file changes)
- [X] T087 UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FB064"` and record result in `specs/FB-064-client-timezone-timestamps/quickstart.md`
- [X] T088 If compose stack was started only for UI tests, stop it with `docker compose -f Util/docker-compose.yml down` (no file changes)
- [X] T089 Check UI manually: desktop/mobile, empty states, error states, no overlapping timestamp text, keyboard access where applicable in Portal and ChatWebApp (no file changes)
- [X] T090 After all checks pass, update exactly `FB-064` from `[ ]` to `[x]` in `docs/Feature-Backlog.md`
- [X] T091 Prepare final commit with only FB-064 related files on branch `FB-064-client-timezone-timestamps` (no file changes beyond staging/commit)

---

## Dependencies and implementation

- **Phase 1 Setup**: no dependencies.
- **Phase 2 Foundation**: depends on Phase 1 and blocks all user stories.
- **US1 Portal timestamps**: depends on Phase 2; MVP display foundation for Portal.
- **US2 ChatWebApp timestamps**: depends on Phase 2; can run after or parallel with US1 once shared JS contracts exist.
- **US3 Local date filters**: depends on Phase 2; can run after US1/US2 or parallel with them after backend time helpers exist.
- **US5 Appointment timezone-safe booking**: depends on Phase 2 and benefits from US2 timezone context; can be tested independently with backend calendar tests.
- **US4 Export UTC + local columns**: depends on Phase 2 and US3 filter context; P2 after P1 stories.
- **Final phase**: after selected user stories and required checks.

## Parallel execution examples

### Foundation

- T007, T008, T009, T010, T011 can be implemented in parallel because they target separate `Portal/Services/Time/*.cs` files.
- T012 and T017 can be prepared in parallel with JS scaffolding T013/T015 after service contracts are agreed.

### US1

- T025, T026, T027, T028 can be done in parallel after T013/T014 because they update separate Portal views.
- T019 and T020 can be authored in parallel before implementation to drive expected behavior.

### US2

- T034/T036 service payload work and T035/T037 UI formatting work can proceed in parallel after ChatWebApp renderer T015/T016.

### US3

- T040, T041, T042, T043 can be authored in parallel.
- T044, T045, T046 can be implemented in parallel because they target separate filter view model files.

### US5

- T052, T053, T054, T055 can be authored in parallel.
- T058 and T062 can proceed in parallel with T060/T061 once the `AppointmentTimeDisplayService` contract is set.

### US4

- T071, T072, T073, T074 can proceed in parallel after T069/T070 because each writer targets a separate file.

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2 shared time/context foundation.
3. Complete US1 Portal timestamps.
4. Run US1 backend/UI checks before moving to other stories.

### Incremental delivery

1. Add US2 for ChatWebApp timestamp parity.
2. Add US3 for local-day filters.
3. Add US5 for timezone-safe booking.
4. Add US4 export local columns.
5. Run final build/tests/UI checks and close FB-064 only after all selected scope passes.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not persist browser timezone in DB, session, user profile or tenant settings.
- Do not change webhook payloads to include browser/local timestamp fields.
- Do not change email/event notification placeholders with `Utc` semantics into browser-local values.
- Do not use server `ToLocalTime()` for browser-local display.
- Do not add a new frontend framework, icon package or build pipeline.
- If implementation discovers a real Database schema need, stop and update spec/plan before touching `Database/`.
- All Playwright tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
