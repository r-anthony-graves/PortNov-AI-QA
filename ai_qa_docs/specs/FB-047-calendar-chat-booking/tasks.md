# Tasks: FB-047 Calendars and recording for reception through AI chat

**Input data**: Design documents from `specs/FB-047-calendar-chat-booking/`
**Preconditions**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/), [quickstart.md](./quickstart.md)
**Tests**: Database/EF schema, owner scoping, validation/capacity rules, controller/service flows, chat orchestration and UI flows. UI tests live in `Portal.UiTests/FB-047-calendar-chat-booking.cs` and must launch browsers only through `Portal.UiTests/UiBrowserLauncher.cs`.

## Phase 1: Setup

**Appointment**: confirm the input context and prepare the feature structure without changing behavior.

- [X] T001 Check the agreed UI/navigation solution and no new clarification gaps in `specs/FB-047-calendar-chat-booking/spec.md` without changing files
- [X] T002 Check constitution gates, Database-project workflow and no-new-pipeline constraints in `specs/FB-047-calendar-chat-booking/plan.md` without changing files
- [X] T003 [P] Check UI references `UILib/calendar.html`, `UILib/tabs.html`, `UILib/form_basic.html`, `UILib/table_basic.html` and `docs/Portal-UI-Conventions.md` without copying demo dependencies
- [X] T004 [P] Explore existing patterns for navigation/tabs/notifications in `Portal/Views/Shared/_Navigation.cshtml`, `Portal/Views/Chats/_EditorTabs.cshtml`, `Portal/Views/Chats/_EditorScripts.cshtml`
- [X] T005 [P] Explore existing chat runtime flow in `Portal/Services/ChatAi/ChatOrchestrationService.cs`, `Portal/Services/ChatAi/ChatPromptBuilder.cs`, `Portal/Services/ChatAi/StructuredDataCollectionService.cs`
- [X] T006 [P] Prepare feature directories for calendars in `Portal/Models/Calendars/`, `Portal/Services/Calendars/`, `Portal/Views/Calendars/`, `Portal.Tests/Calendars/`

---

## Phase 2: Foundational

**Appointment**: General scheme, models and service contracts that block all user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T007 Create SQL table definition for calendars in `Database/dbo/Tables/Calendars.sql`
- [X] T008 Create SQL table definition for excluded dates in `Database/dbo/Tables/CalendarExcludedDates.sql`
- [X] T009 Create a SQL table definition for calendar events in `Database/dbo/Tables/CalendarEvents.sql`
- [X] T010 Create SQL table definition for chat template assignment in `Database/dbo/Tables/ChatTemplateCalendarSettings.sql`
- [X] T011 Update Database project includes new SQL files in ZZXPH0Z
- [X] T012 Add EF/domain models and enums for calendars to ZZXPH0Z
- [X] T013 Add calendar view models and runtime DTOs to ZZXPH0Z
- [X] T014 Update DbSet mappings, constraints, relationships, indexes and rowversion mappings in ZZXPH0Z
- [X] T015 Add shared calendar log event constants without PII-bearing names in `Portal/Services/Calendars/CalendarLogEvents.cs`
- [X] T016 Add schema/EF mapping tests for the four new tables in ZZXPH0Z
- [X] T017 [P] Add reusable calendar test data builders for owners/templates/sessions to `Portal.Tests/Calendars/FB047_CalendarTestData.cs`
- [X] T018 Register calendar services placeholders in DI in `Portal/Program.cs`

**Checkpoint**: Database project, EF model surface and DI extension points ready for story work.

---

## Phase 3: User Story 1 - Calendar Management (Priority: P1)

**Purpose**: The owner creates a calendar, manages settings, manually adds/edit/cancels events and archives the calendar.

**Independent verification**: open `Calendars`, create a calendar, see it in the list, open details tabs, changesettings, add a valid event, check conflict validation, edit the event, cancel the event andarchive calendar through confirmation dialog.

### Testing/testing for US1

- [X] T019 [P] [US1] Add validation tests for calendar settings, weekdays, excluded dates and horizon in `Portal.Tests/Calendars/FB047_CalendarAvailabilityTests.cs`
- [X] T020 [P] [US1] Add service tests for manual add/edit/cancel/archive, capacity and minimum interval in `Portal.Tests/Calendars/FB047_CalendarBookingTests.cs`
- [X] T021 [P] [US1] Add controller authorization/validation tests for Calendars routes to `Portal.Tests/Calendars/FB047_CalendarsControllerTests.cs`
- [X] T022 [US1] Add Playwright flow for menu, list, create, detail tabs, manual event, edit, cancel and archive in `Portal.UiTests/FB-047-calendar-chat-booking.cs`
- [X] T023 [US1] Prepare manual UI checklist for desktop/mobile/empty/error/overflow states in `specs/FB-047-calendar-chat-booking/quickstart.md`

### Implementation of US1

- [X] T024 Implement calendar settings validation and excluded-date normalization in ZZXPH0Z
- [X] T025 [P] [US1] Implement availability calculation, capacity checks, minimum interval checks and alternatives in ZZXPH0Z
- [X] T026 [US1] Manual event create/edit/cancel/archive operations with transactions and owner scoping
- [X] T027 [US1] Implement list/create/detail/settings actions in `Portal/Controllers/CalendarsController.cs`
- [X] T028 [US1] Implement event add/edit/cancel/archive POST actions with antiforgery-friendly redirects
- [X] T029 [P] [US1] Implement list page with `ibox` and `table table-striped` in `Portal/Views/Calendars/Index.cshtml`
- [X] T030 [P] [US1] Create form with Bootstrap fields and validation summary in `Portal/Views/Calendars/Create.cshtml`
- [X] T031 [P] [US1] Implement detailed page tab shell for View/Settings/Add Event in `Portal/Views/Calendars/Details.cshtml`
- [X] T032 [US1] Implement breadcrumbs `Calendars / <Calendar name>` for calendar detail pages in `Portal/Views/Calendars/Details.cshtml`
- [X] T033 [P] [US1] Implement striped calendar/event view partial in ZZXPH0Z
- [X] T034 [P] [US1] Settings and archive partial with confirmation dialog hooks
- [X] T035 Implement manual add/edit event partials with validation display in `Portal/Views/Calendars/_AddEventTab.cshtml`
- [X] T036 [US1] Add sidebar item `Calendars` with Font Awesome calendar icon to `Portal/Views/Shared/_Navigation.cshtml`
- [X] T037 [US1] Add safe Serilog events and user notifications for calendar/event create/update/cancel/archive to `Portal/Services/Calendars/CalendarSettingsService.cs` and `Portal/Services/Calendars/CalendarBookingService.cs`

**Checkpoint: US1 is functional and verifiable regardless of chat template assignment and AI booking.

---

## Phase 4: User Story 2 - Calendar binding to chat template (Priority: P1)

**Purpose**: The chat template owner selects a maximum of one active calendar and sets the title for AI-created events.

**Independent verification**: open `Chat Templates -> Edit Chat`, go to tab `Calendars`, select active owner calendar, enter event title, save, reload and see persisted values; verify foreign/archived calendars are unavailable.

### Testing/testing for US2

- [X] T038 [P] [US2] Add assignment service tests for one-calendar rule, event title validation, owner scoping and archived rejection in `Portal.Tests/Calendars/FB047_ChatTemplateCalendarSettingsTests.cs`
- [X] T039 [P] [US2] Add ChatsController tests for calendar tab save/remove validation to `Portal.Tests/Calendars/FB047_ChatTemplateCalendarControllerTests.cs`
- [X] T040 [US2] Expand Playwright test for `Chat Templates -> Edit Chat?tab=calendars` select/save/reload/error states in `Portal.UiTests/FB-047-calendar-chat-booking.cs`

### Implementation of US2

- [X] T041 [P] [US2] Add ChatTemplateCalendarSetting navigation/model updates to `Portal/Models/Chats/ChatTemplateModels.cs`
- [X] T042 [P] [US2] Add Calendars tab view models to `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T043 [US2] Implement assignment query/upsert/remove service in `Portal/Services/Calendars/ChatTemplateCalendarSettingsService.cs`
- [X] T044 [ZUS2] Update `ChatsController` hydration, validation and POST route `Chats/{id}/Calendars` in `Portal/Controllers/ChatsController.cs`
- [X] T045 [P] [US2] Add tab markup and owner active-calendar select to `Portal/Views/Chats/_CalendarsTab.cshtml`
- [X] T046 [US2] Connect Calendars tab into existing editor tabs in `Portal/Views/Chats/_EditorTabs.cshtml`
- [X] T047 [US2] Tab query-string activation and validation focus handling in `Portal/Views/Chats/_EditorScripts.cshtml`
- [X] T048 [US2] Add safe logging for assignment/unassignment/rejection without event notes in `Portal/Services/Calendars/ChatTemplateCalendarSettingsService.cs`

**Checkpoint: US2 is functional with existing calendars and independently testable from AI runtime.

---

## Phase 5: User Story 3 - Record through AI chat (Priority: P1)

**Purpose**: server-side logic validates requested slot and creates an event or returns confirmation/alternatives/horizon refusal.

**Independent verification**: chat template with selected active calendar handles appointment intent, books available slot, requests confirmation when configured, suggests alternatives for unavailable slots, refuses out-of-horizon requests with the configured N days, and prevents duplicate booking.

### Testing/testing for US3

- [X] T049 [P] [US3] Add booking coordinator tests for Booked, NeedsConfirmation, Unavailable with at least twoalternatives when available, OutsideBookingHorizon, InvalidCalendar and DuplicateBooking in ZZXPH0Z
- [X] T050 [P] [US3] Orchestration tests for server-authored booking guidance and no duplicate event on retry
- [X] T051 [P] [US3] Concurrency test for two simultaneous AI booking attempts on the last capacity-1 slot creating at most one event in `Portal.Tests/ChatAi/FB047_ChatAppointmentBookingTests.cs`
- [X] T052 Playwright/chat UI test for successful booking, confirmation-required booking, conflict alternatives with at least two suggestions when available, and horizon message in `Portal.UiTests/FB-047-calendar-chat-booking.cs`

### Implementation of US3

- [X] T053 [P] [US3] Add appointment intent/request parser using structured business JSON and transcript hints in `Portal/Services/Calendars/AppointmentRequestParser.cs`
- [X] T054 [P] [US3] Add appointment summary and notes builder that avoids log-bound PII exposure
- [X] T055 [US3] Implement AI booking coordinator statuses and state transitions in ZZXPH0Z
- [X] T056 [US3] Expand `CalendarBookingService` for AI-created events, duplicate prevention per session/calendar and transactional capacity recheck in `Portal/Services/Calendars/CalendarBookingService.cs`
- [X] T057 [US3] Integrate appointment coordinator after structured data update and before assistant response persistence in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T058 [US3] Add appointment-specific safe prompt guidance for missing info, confirmation summary, alternatives and horizon refusal in `Portal/Services/ChatAi/ChatPromptBuilder.cs`
- [X] T059 [ZUS3] DTO handling and extend ZZXPH0ZZ/ZZXPH1ZZ when a server-authored booking response must bypass provider tokens in `Portal/Models/ChatSessions/ChatSessionContracts.cs`
- [X] T060 [US3] Register parser, summary builder and coordinator services in DI in `Portal/Program.cs`
- [X] T061 [US3] Add safe logging for booking requested/created/rejected/duplicate without transcript or notes in ZZXPH0Z
- [X] T062 [US3] Check ChatWebApp boundary so clients never submit arbitrary calendar ids in `ChatWebApp/Services/ChatAi/ChatOrchestrationClient.cs` without adding calendar id parameters

**Checkpoint: US3 creates events from chat safely after US2 assignment, even before full P2 context hardening.

---

## Phase 6: User Story 4 - Calendar Context for Model (Priority: P2)

**Purpose**: AI request receives bounded, owner-scoped calendar availability context only for the selected active calendar.

**Independent verification**: template with active calendar includes rules and relevant active busy slots; template without calendar or with archived/foreign calendar includes no calendar context; canceled/out-of-horizon/foreign events are excluded.

### Testing/testing for US4

- [X] T063 [P] [US4] Add context builder tests for owner scoping, horizon bounds, archived/canceled exclusion and no raw ids/notes in `Portal.Tests/ChatAi/FB047_ChatCalendarContextTests.cs`
- [X] T064 [P] [US4] Add prompt builder tests for calendar context inclusion/absence in `Portal.Tests/ChatAi/ChatPromptBuilderTests.cs`
- [X] T065 [US4] Add sanitized UI/runtime diagnostics assertions that calendar context diagnostics expose no raw ids, notes or business JSON in `Portal.UiTests/FB-047-calendar-chat-booking.cs`

### Implementation of US4

- [X] T066 [US4] Implement bounded owner-scoped calendar context builder in `Portal/Services/Calendars/CalendarContextBuilder.cs`
- [X] T067 [US4] Connect `CalendarContextBuilder` to prompt request construction without exposing database ids in `Portal/Services/ChatAi/ChatPromptBuilder.cs`
- [X] T068 [US4] Update `ChatOrchestrationService` loading strategy to include assignment/calendar/events required for bounded context in `Portal/Services/ChatAi/ChatOrchestrationService.cs`
- [X] T069 [US4] Register context builder service in DI in `Portal/Program.cs`
- [X] T070 [US4] Check sanitized diagnostics/logging for context preparation without raw notes/business JSON

**Checkpoint**: US4 completes bounded LLM context requirements without changing direct booking invariants.

---

## Main article: Polish & Cross-Cutting Concerns

**Appointment**: UI verification, schema sync readiness and backlog closeout.

- [X] T071 [P] Update actual verification notes and commands in `specs/FB-047-calendar-chat-booking/quickstart.md`
- [X] T072 Check no new external integrations/env vars and keep `.env.example` unchanged unless implementation unexpectedly adds a connector in `.env.example`
- [X] T073 Check no secrets, connection strings, raw transcript, notes or excessive PII in logs/source in `Portal/Services/Calendars/` and `Portal/Services/ChatAi/`
- [X] T074 Minimum build of `dotnet build Portal.sln` without changing files
- [X] T075 Perform focused backend tests without changing files
- [X] T076 Check the availability of `http://localhost:64921/Chats`, if necessary, to raise `docker compose -f Util/docker-compose.yml up --build -d`, without changing the source files.
- [X] T077 Perform UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB047` without changing source files
- [X] T078 If the compose stack was raised for verification only, stop `docker compose -f Util/docker-compose.yml down` without changing the source files.
- [X] T079 `Portal.UiTests/FB-047-calendar-chat-booking.cs` uses `Portal.UiTests/UiBrowserLauncher.cs` and has no direct `playwright.Chromium.LaunchAsync(...)`
- [X] T080 Database schema compare/sync plan for remote target DB and absence of unexpected destructive changes in ZZXPH0Z
- [X] T081 Check UI conformance to `docs/Portal-UI-Conventions.md` and `UILib/calendar.html`, `UILib/tabs.html`, `UILib/form_basic.html`, `UILib/table_basic.html` without demo dependency imports
- [X] T082 Check desktop/mobile layout, empty states, validation error states, breadcrumbs, confirmation dialogs, notifications, keyboard access and no horizontal overflow in `Portal.UiTests/FB-047-calendar-chat-booking.cs`
- [X] T083 After successful checks, update only the `FB-047` string from `[ ]` to `[x]` in `docs/Feature-Backlog.md`

---

## Dependencies and implementation

Setup (Phase 1) has no dependencies. Foundational (Phase 2) depends on Setup and blocks all user stories.

P1 story order:

1. US1 Calendar management depends on Foundation.
2. US2 Chat template assignment depends on Foundation and benefits from US1 calendars, but can be tested with seeded calendars.
3. US3 AI booking depends on Foundation and US2 assignment; it reuses US1 availability/booking services.

P2 story order:

4. US4 Calendar context depends on Foundation and US2 assignment; it can be added after US3 because booking remains server-authoritative.

Final polish runs after the selected implementation scope.

## Parallel implementation

Setup parallel examples:

```text
T003, T004, T005 can run in parallel because they inspect different docs/source areas.
```

US1 parallel examples:

```text
T019, T020, T021 can be written in parallel.
T029, T030, T033, T034, T035 can be implemented in parallel after T027/T028 route/view model decisions are known.
T032 follows T031 because breadcrumbs live in the detail page shell.
```

US2 parallel examples:

```text
T038 and T039 can be written in parallel.
T041, T042 and T045 can be implemented in parallel before T044 integrates the controller flow.
```

US3 parallel examples:

```text
T049, T050 and T051 can be written in parallel.
T053 and T054 can be implemented in parallel before T055 composes coordinator behavior.
```

US4 parallel examples:

```text
T063 and T064 can be written in parallel.
T066 and T069 can be prepared in parallel, then T067/T068 integrate prompt/orchestration.
```

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Complete US1 to create and manage calendars manually.
3. Complete US2 to assign one calendar to a chat template.
4. Complete US3 to book appointments through chat.
5. Run build, focused Portal.Tests and Portal.UiTests for the P1 scope.

### Incremental delivery

1. Deliver US1 with database/schema/service/UI tests.
2. Add US2 without regressing US1 calendar UI.
3. Add US3 booking coordinator and chat runtime tests.
4. Add US4 bounded prompt context hardening.
5. Finish cross-cutting verification and `FB-047` backlog closeout only after all required checks pass.

## Independent Test Criteria

US1: owner can create a calendar, manage settings, add/edit/cancel an event, and archive the calendar; invalid slots are blocked and canceled events no longer consume capacity.

US2: owner can select exactly one active own calendar on `Chat Templates -> Edit Chat -> Calendars`, event title is required only when selected, and archived/foreign calendars are rejected.

US3: chat appointment intent creates an event only after server-side validation, handles confirmation-required calendars, suggests alternatives for conflicts, rejects out-of-horizon requests with the configured day limit, and prevents duplicate booking.

US4: AI request includes bounded calendar rules/availability only for the selected active owner calendar and excludes archived/canceled/foreign/out-of-horizon data and raw internal ids/notes.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack, npm package or frontend build pipeline.
- Use existing Portal MVC/Razor, Bootstrap/INSPINIA, Font Awesome, confirmation dialog and notification patterns.
- Keep ChatWebApp free of direct calendar id inputs; calendar resolution stays server-side from chat template assignment.
- Do not log appointment notes, raw transcript or raw structured business JSON.
