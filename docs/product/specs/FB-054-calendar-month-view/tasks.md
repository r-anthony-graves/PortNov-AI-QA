# Tasks: FB-054 Month view for appointments in Calendars

**Input data**: Design documents from `specs/FB-054-calendar-month-view/`
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/calendar-month-view.md`, `quickstart.md`

**Tests**: The feature changes owner-scoped data access, query validation, Razor UI, JavaScript calendar interaction and responsive behavior.

**Observability**: Requires secure handling of invalid query/data-load failures without appointment notes/PII in logs.

**Organization**: The tasks are grouped by user story so that each story can be implemented and verified independently.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story from `spec.md` (`US1`, `US2`, `US3`)
- The description specifies the exact path to the file or explicitly states that the task does not change files.

---

## Phase 1: Setup (General Training)

**Appointment**: confirm input artifacts and existing Portal/UILib patterns prior to behavior change.

- [X] T001 Verify that `specs/FB-054-calendar-month-view/spec.md`, `specs/FB-054-calendar-month-view/plan.md` and `specs/FB-054-calendar-month-view/contracts/calendar-month-view.md` are agreed on `Month` tab, read-only modal and `+N more` -> `Day` view; no file changes
- [X] T002 [P] Check UI references `UILib/calendar.html`, `UILib/tabs.html`, `UILib/table_basic.html`, `UILib/modal_window.html` and `docs/Portal-UI-Conventions.md`; no file changes
- [X] T003 [P] View existing Calendars Details paths `Portal/Views/Calendars/Details.cshtml`, `Portal/Views/Calendars/_CalendarViewTab.cshtml`, `Portal/Services/Calendars/CalendarSettingsService.cs`, `Portal/Controllers/CalendarsController.cs`, `Portal/Models/Calendars/CalendarViewModels.cs`; no file changes

---

## Phase 2: Foundational (Blocking Base)

**Appointment**: Prepare shared model/assets/contracts that all user stories need.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T004 Add only the necessary local FullCalendar static assets `UILib/js/plugins/fullcalendar/fullcalendar.min.js`, `UILib/css/plugins/fullcalendar/fullcalendar.css` and, if necessary, `UILib/css/plugins/fullcalendar/fullcalendar.print.css` to `Portal/wwwroot/lib/fullcalendar/`; do not copy `UILib/js/plugins/fullcalendar/moment.min.js` if the existing `Portal/wwwroot/lib/moment/min/moment.min.js`Z is compatible
- [X] T005 Add `CalendarMonthViewModel`, `CalendarMonthEventViewModel` and month/day request fields in `Portal/Models/Calendars/CalendarViewModels.cs`
- [X] T006 Expand `ICalendarSettingsService.BuildDetailsAsync` and `CalendarsController.Details` with `month`, `calendarView`, `date` in `Portal/Services/Calendars/CalendarSettingsService.cs` and `Portal/Controllers/CalendarsController.cs`
- [X] T007 Add secure handling of invalid month/date/calendarView and safe logging without notes/PII to `Portal/Services/Calendars/CalendarSettingsService.cs`
- [X] T008 [P] Create test scaffold/helper coverage for FB054 in `Portal.Tests/Calendars/FB054_CalendarMonthViewTests.cs`

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - View appointments for the month (Priority: P1)

**Purpose**: The user opens `Calendars -> Details`, selects `Month` and sees appointments of the selected calendar in the correct calendar-local day cells, including empty state, canceled marker and read-only details modal.

**Independent verification**: Create a calendar with manual and AI-created appointments on different days of the month, open `?tab=month`, check the display by day, and open read-only modal by appointment click.

### Testing and testing for User Story 1

- [X] T009 [P] [US1] Add backend tests for owner scope, selected calendar filtering, calendar-local grouping, empty month and canceled projection in `Portal.Tests/Calendars/FB054_CalendarMonthViewTests.cs`
- [X] T010 [P] [US1] Add Playwright tests for `Month` tab, appointments in day cells, read-only modal, privacy notes, canceled marker and empty month in `Portal.UiTests/FB-054-calendar-month-view.cs`

### Implementation of User Story 1

- [X] T011 [US1] Implement owner-scoped month event projection from existing `CalendarEvent` records in `Portal/Services/Calendars/CalendarSettingsService.cs`
- [X] T012 [US1] Form safe FullCalendar v2 event JSON payload with title/time/source/status and direct custom fields `rawTitle`, `displayTime`, `source`, `status`, `isCanceled`, `notes` for modal in `Portal/Services/Calendars/CalendarSettingsService.cs`
- [X] T013 [US1] Add `Month` tab header, active state and pane hook without breakdown `View`, `Settings`, `Add event` in `Portal/Views/Calendars/Details.cshtml`
- [X] T014 [ZUS1] Create `_CalendarMonthTab.cshtml` with `data-testid` hooks, empty state, calendar container and read-only details modal in `Portal/Views/Calendars/_CalendarMonthTab.cshtml`
- [X] T015 [US1] FullCalendar v2 read-only initialization and appointment click modal binding from direct event custom fields without adapter layer
- [X] T016 [US1] Add month appointment, canceled marker, modal and empty-state styles in `Portal/wwwroot/css/style.css`
- [X] T017 [US1] Connect FullCalendar CSS/JS and `calendar-month.js` only to the Details page in `Portal/Views/Calendars/Details.cshtml`

**Checkpoint: US1 is functional and verifiable independently.

---

## Phase 4: User Story 2 (Priority: P1)

**Purpose**: The user switches previous/next/today, sees correct month label/events and reload restores selected tab/month/view from the URL.

**Independent verification**: open `Month`, go next month, press `Today`, reload page with query params and verify the same Month tab/month/view is restored.

### Testing and testing for User Story 2

- [X] T018 [P] [US2] Add backend tests for `month=YYYY-MM`, invalid month fallback, `calendarView=month|day` normalization and selected date defaults in `ZPortal.Tests/Calendars/FB054_CalendarMonthViewTests.cs`
- [X] T019 [P] [US2] Add Playwright tests for Previous/Next/Today controls, URL query restore and existing tab preservation in `Portal.UiTests/FB-054-calendar-month-view.cs`

### Implementation of User Story 2

- [X] T020 Implement month/date/calendarView parsing defaults in calendar timezone context in `Portal/Services/Calendars/CalendarSettingsService.cs`
- [X] T021 [US2] Transmit `month`, `calendarView`, `date` from request into details model build to `Portal/Controllers/CalendarsController.cs`
- [X] T022 [US2] Implement FullCalendar previous/next/today handling with `history.replaceState` for `tab=month`, `month`, `calendarView`, `date` in `Portal/wwwroot/js/calendar-month.js`Z
- [X] T023 [US2] Update existing tab URL sync so `Month` state params survive tab activation without extra history entries in `Portal/Views/Calendars/Details.cshtml`

**Checkpoint**: US1 and US2 operate independently and retain reload/share behavior.

---

## Phase 5: User Story 3 (Priority: P2)

**Purpose**: First 3 appointments plus `+N more`, click switches same calendar control to `Day` view and shows all appointments for selected date.

**Independent verification**: Create 5+ appointments in one day, open Month on desktop and mobile width, verify no overlap, click `+N more`, verify Day view with all appointments.

### Testing and testing for User Story 3

- [X] T024 [P] [US3] Add backend tests for dense-day event count/order and long title projection in `Portal.Tests/Calendars/FB054_CalendarMonthViewTests.cs`
- [X] T025 [P] [US3] Add Playwright tests for first 3 appointments, `+N more`, same-control Day view, all day appointments, long titles and mobile no-overlap in ZZXPH1Z

### Implementation of User Story 3

- [X] T026 [US3] Set up FullCalendar `eventLimit: 3`, read-only day view and custom more-link handler `gotoDate` + `changeView('agendaDay')` in `Portal/wwwroot/js/calendar-month.js`
- [X] T027 [US3] Support initial `calendarView=day` and selected date rendering with shared appointment modal in `Portal/Views/Calendars/_CalendarMonthTab.cshtml`
- [X] T028 [US3] Strengthening stable dimensions, truncation/wrapping, responsive behavior and canceled marker styling in `Portal/wwwroot/css/style.css`

**Checkpoint**: all user stories are running without violating existing `View`, `Settings`, `Add event` tabs.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, documentation of results and backlog closeout.

- [X] T029 [P] Check for direct browser launch outside `Portal.UiTests/UiBrowserLauncher.cs` with `rg "Chromium\\\\\\.LaunchAsync|LaunchAsync\("Portal.UiTests"); no file changes
- [X] T030 [P] Check for no unexpected changes to `Database/`, `Portal/Data/`, `.env.example` and `ChatWebApp/`; no changes to files
T031 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB054"|CalendarMonth"; no file changes
- [X] T032 Check readiness `http://localhost:64921/Chats` and start `docker compose -f Util/docker-compose.yml up --build -d` only if Portal is not running;
- [X] T033 Perform UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB054`; no file changes
- [X] T034 Minimum build of `dotnet build Portal.sln --no-restore`; no file changes
- [X] T035 [P] Update actual verification results or blockers in `specs/FB-054-calendar-month-view/quickstart.md`
- [X] T036 Check desktop/mobile UI, empty state, error state, no overlap, keyboard/modal behavior and UILib conformance against `docs/Portal-UI-Conventions.md`, `UILib/calendar.html`, `UILib/tabs.html`, `UILib/table_basic.html`, `UILib/modal_window.html`; no file changes
- [X] T037 After successful checks, update only the row `FB-054` from `[ ]` to `[x]`

Note to T034: `Portal.sln` build was executed, but in the current dotnet CLI environment ended on `Database/Database.sqlproj` due to the missing SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets`; `Portal/Portal.csproj`, `Portal.Tests` and `Portal.UiTests` collect.

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: Depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundation; gives MVP month appointments view and modal.
- **US2 (Phase 4)**: depends on Foundation and should be integrated after US1 for URL/month navigation.
- **US3 (Phase 5)**: depends on Foundation and benefits from US1 calendar/modal integration; can be implemented after US1, before or after US2 if JS state changes are coordinated.
- **Final Phase**: After the selected user stories

## Parallel Execution Examples

### Setup/Foundation

```text
T002 and T003 can run in parallel.
T005 and T008 can run in parallel after T001-T003.
```

### User Story 1

```text
T009 and T010 can run in parallel.
T014 and T016 can run in parallel after T013.
```

### User Story 2

```text
T018 and T019 can run in parallel.
T020 and T021 should complete before T022-T023.
```

### User Story 3

```text
T024 and T025 can run in parallel.
T026, T027 and T028 touch different files but should be reviewed together for the Day view interaction.
```

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1.
4. Check US1 independently through backend and UI tests for Month tab, appointments, modal and privacy notes.

### Incremental delivery

1. Add US2 navigation/URL restore and rerun US1+ZUS2 checks.
2. Add US3 dense-day behavior/day view and rerun full FB054 UI checks.
3. Perform final phase, then update `docs/Feature-Backlog.md` only after successful validation.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not change ChatWebApp appointment booking, prompt orchestration or runtime booking validation.
- Do not add npm/CDN/new frontend framework/icon package/build pipeline.
- FullCalendar assets must come from local `UILib` static files only; reuse existing Portal `moment` when compatible.
- Appointment notes may be serialized only for the owner-scoped read-only modal and must not appear in month/day cells or logs.
- Existing `View`, `Settings` and `Add event` tab behavior must remain unchanged.
