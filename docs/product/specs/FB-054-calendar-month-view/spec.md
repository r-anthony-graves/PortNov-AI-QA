# Feature specification: Month view for appointments in Calendars

**Feature Branch**: `FB-054-calendar-month-view`  
**Created.**: 2026-06-24  
**Status**: Draft  
**Input description**: In the Calendars section of Portal, you must add a Tab with a striped representation of the calendar.table from UILib of the App Views project -> Calendar (presentation of the calendar for the month) displaying assigned appointmentsin this presentation”

## Purpose and boundaries

- **Purpose of the user script**: Portal user sees appointments of the chosen calendar in the usual monthly calendarA viewer quickly understands day-to-day busyness and can move on to existing event management without viewinga long list.
- **Outside the region**: create/edit/drag-and-drop appointments right in the monthly calendar, change AIappointment booking runtime, new calendar integrations including GoogleCalendar, reminders, payments, recurring events, multi-staff/resource scheduling, new frontend framework or frontend buildpipeline.
- **User roles affected**: Authorized Portal user as calendar and appointments owner; admin/operator roles do not receive a separate UI; ChatWebApp end client is not affected.
- **BRD compliance**: supports `docs/Product.Name-BRD.md` sections 3.2 "Recording for Services", 4 "Review of Decision", 5.4 "AI Dialogue Engine"Through transparency appointments, ZZXPH1ZZ/ZZXPH2ZZ to view chat details and Section 7 Non-functional requirementsObservability/safety. Considers Section 10: Google Calendar remains post-MVP and is not included in scope.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-054: Month view for appointments at Calendars'.
- **Backlog closeout**: After successful implementation of item `FB-054` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: The current feature branch of `FB-054-calendar-month-view`, created via Spec Kit git extension to spec/code changes.
- **ZMVP/US market/out-of-scope check**: The feature improves the MVP vertical record for services for the US market because the owner seesReal appointments in the calendar month. It doesn't add post-MVP external calendar sync, Google Calendar,reminders, payments or compliance-heavy medical workflow.

## Clarifications

### Session 2026-06-24

- Q: How to display cancelled appointments in `Month` tab? → A: Show cancelled appointments muted/struck-through with a `Canceled` marker.
- Q: What happens when you click on appointment in `Month` tab? A: Open read-only details modal; edit/cancel remain in existing tabs.
- Q: How to handle dense day overflow on a monthly calendar? A: Show the first 3 appointments and `+N more`; click switches the same calendar control to `Day` view for the selected date.
- Q: Where to show appointment notes in calendar month/day UI? A: Show notes only in read-only details modal; never in month/day cells.

## UI, navigation and coordination

- **Pages affected**: An existing `Calendars -> Details` page for a specific calendar.
- **Shapes affected**: No new forms. Existing `Settings` and `Add event` forms are saved without changing the contract.
- **Affected tables/lists**: New read-only monthly calendar view with appointments; existing `View` tab with event list and upcoming available slots is saved.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope. Sidebar item `Calendars`, breadcrumbs and topbar remain unchanged.
- **UI alternatives that require harmonization**: resolved. The owner directly requested tab in the `Calendars` section and specified reference `UILib/calendar.html` / `App Views -> Calendar`; appointment click behavior is specified as read-only details modal without edit/cancel actions.
- *Selected and agreed decision**: add tab `Month` to existing `Calendars -> Details` tab set near `View`, `Settings`,`Add event`. `Month` shows a calendar for one month by default, appointments are placed on the corresponding days.The month is switched via compact controls `Previous`, `Today`, `Next` and current month label. The calendar control`Day` view switching for a selected date. Appointment click open a read-only details modal with noedit/cancel actions; notes are shown only in this modal, never in month/day cells. Dense day overflow shows the first 3appointments plus `+N more`; clicking `+N more` switches the same calendar control to `Day` view for that date.Existing `View` list remains available for detailed list/actions.
- **UILib reference examples**: verified by `UILib/calendar.html` (Z`App Views -> Calendar`, `Striped Table` block and month calendar pattern), `UILib/tabs.html` for tabmarkup, `UILib/table_basic.html` for `table table-striped` styling, `UILib/modal_window.html` for read-only appointment details modal, and `docs/Portal-UI-Conventions.md` tabs section.The `UILib` is used as a reference catalog; the new dependency/framework/pipeline is not added without separate planning.
- **Component style**: use existing `_Layout.cshtml`, `_Navigation.cshtml`, `_TopNavbar.cshtml`, `wrapper wrapper-content`, `ibox`, Bootstrap grid, `table table-striped`, `table-responsive`, Font Awesome icons for navigation/actions, and the current Calendars Razor pattern partial.
- **Portal UI Conventions**: tab headers stay in one `ul.nav.nav-tabs`, panes stay in one `.tab-content`, active tab sync uses stable pane ids and query string `tab=month` without extra history entries. No new destructive actions; notifications/confirmation dialog are not changed.

## User scenarios and verification

### User history 1 - Viewing appointments per month (Priority: P1)

As an authorized Portal user, I want to open the calendar and see appointments in the monthly grid to quickly understand which days are already busy.

**Why is this a priority?**: The current list view requires lines to be scanned; a monthly review gives the calendar owner an operational picture of the schedule.

**Independent verification**: Create a calendar with manual appointment and AI-created appointment on different daysSelect tab `Month` and verify that both appointments appear under the correct dates.

**Acceptance scenarios**:

1. **Dano.** The owner has a calendar with an active appointment at 2026-07-14 09:00, ** when ** he opens tab `Month` for July 2026, ** then ** appointment ** is displayed in the July 14 cell with visible time and title.
2. **Dano.** The owner has manual and AI-created appointments in one month, ** when** he opens `Month`, ** then** both types of appointments are displayed without mixing with appointments of other calendars.
3. **Dano.** The calendar does not have appointments in the selected month, ** when** the user opens `Month`, ** then** he sees an empty monthly view and a clear empty state without broken layout.
4. **Dano.** the appointment is displayed in `Month`, ** when** the user clicks on it, **then** opens read-only modal with appointment date, time, title, source and status, without edit/cancel actions.

---

### User Story 2 - Navigation between months (Priority: P1)

As a calendar owner, I want to switch between months and return to the current month to check future appointments inside the booking horizon and historical appointments when needed.

**Why is this a priority?**: appointments can not only be in the current month; without navigation, monthly view quickly becomes a disposable screen.

**Independent verification**: open `Month`, go to next month, verify month label and appointments; press `Today`, verify current month is shown.

**Acceptance scenarios**:

1. **Dano.** when you click `Next`, then month label changes and the appointment appears in the correct day cell.
2. **Dano.** The user is not in the current month, ** when** he presses `Today`, **then** shows the current month in the calendar's timezone context.
3. **Dano.** The user updates the page after month navigation, ** when** URL contains selected tab/month parameters, **then** the same `Month` tab and month are restored.

---

### User history 3 - Readability of dense days (Priority: P2)

As a Portal user, I want the day with multiple appointments to remain readable so as not to lose important entries and break layout on desktop/mobile..

**Why is this a priority?**: appointment calendars naturally have dense days; UI must degrade gracefully rather than overflow or overlap.

**Independent verification**: Create 5+ appointments in one day, open month view on desktop and mobile-width viewport, verify no overlap/horizontal overflow and visible overflow indicator or compact list behavior.

**Acceptance scenarios**:

1. **Dano.** There are more than three appointments in one day, ** when** the user watches `Month`, **then** first 3appointments are shown in the day cell and a `+N more` control indicates the remaining appointments without overlappingneighboring cells.
2. **Dano.** appointment title is long, it is rendered in a day cell, then title is truncated/wrapped safely and does not resize the calendar grid unpredictably.
3. **Dano.** viewport is mobile width, ** when the user opens `Month`, ** then ** calendar remains usable through responsive layout without incoherent text overlap.
4. **Dano.** the day cell shows `+N more`, ** when** the user clicks on it, **then** the same calendar control switches to `Day` view for that date and shows all appointments for the selected day.

### Border cases

- Appointment crosses midnight or has unusual duration: it appears on the start date with visible start/end time; multi-day rendering is out of scope unless existing event model already supports it safely.
- Cancelled appointment exists in the month: it remains visible in the month cell with muted/struck-through styling and a `Canceled` marker, so it does not look like an active booking.
- Archived calendar is opened through a historical direct link: month view remains read-only and does not offer new booking actions.
- Calendar timezone differs from server/browser timezone: month/day placement uses the calendar's local date/time, not browser local conversion.
- More appointments exist in a day than can fit visually: the UI shows first 3 appointments plus `+N more`; clicking `+N more` switches the same calendar control to `Day` view for that date.
- Owner A and Owner B have appointments on the same date/time: each owner sees only appointments for their own calendar.
- Query string contains invalid month/year: system falls back to the current month and does not crash.
- Existing `View`, `Settings` and `Add event` tabs keep their current behavior and URLs.

## Requirements

### Functional requirements

- **FR-001**: The system MUST add tab `Month` to the existing `Calendars -> Details` page for a selected calendar.
- **FR-002**: `Month` tab MUST display a monthly calendar view by reference `UILib/calendar.html` / `App Views -> Calendar`, adapted to Portal conventions and current Calendars layout.
- **FR-003**: `Month` tab MUST show appointments from existing calendar events for the selected calendar, grouped by the calendar-local date.
- **FR-004**: Each visible appointment MUST show at minimum local start time and title; if space allows, end time/source/status may be shown in compact form without breaking the grid.
- **FR-005**: System MUST show cancelled appointments in `Month` with muted/struck-through styling and a `Canceled` marker so cancelled events do not look like active bookings.
- **FR-006**: Month navigation MUST support previous month, next month and current month controls with a visible current month/year label.
- **FR-007**: Selected tab and selected month MUST be restorable via URL/query string, including after page reload.
- **FR-008**: The existing `View`, `Settings` and `Add event` tabs MUST remain available and keep their current routes, forms, validation and actions.
- **FR-009**: The month grid MUST have stable dimensions for day cells, appointment chips/rows and overflow states so dynamic titles and hover/focus states do not shift the layout unexpectedly.
- **FR-010**: The month grid MUST be responsive: no horizontal page overflow or incoherent text overlap at supported desktop and mobile viewport widths.
- **FR-011**: Empty month state MUST be explicit and professional while preserving the visible month grid.
- **FR-012**: If a day contains more than 3 appointments, system MUST show first 3 appointments plus a `+N more` control that switches the same calendar control to `Day` view for that date.
- **FR-013**: Month view MUST be read-only in this feature; creation/edit/cancel actions remain in existing `View` and `Add event` flows unless explicitly planning reuses existing links without changing behavior.
- **FR-014**: The feature MUST NOT add a new frontend framework, icon package or build pipeline.
- **FR-015**: The feature MUST NOT change ChatWebApp appointment booking behavior, prompt orchestration, booking validation rules or Database schema.
- **FR-016**: Appointment click in `Month` MUST open a read-only details modal showing appointment date, start/end time, title, source and status; modal MUST NOT include edit/cancel/state-changing actions.
- **FR-017**: `Day` view opened from `+N more` MUST show all appointments for the selected calendar-local date,preserve read-only behavior, and use the same appointment click details modal as `Month`.
- **FR-018**: Appointment notes MUST NOT be rendered inside month/day cells; notes may be shown only inside the owner-scoped read-only appointment details modal.

### Authorization and security

- **AUTH-001**: Access to `Month` tab follows existing authenticated owner-scoped `Calendars` authorization.
- **AUTH-002**: Month data queries MUST filter by current owner and selected calendar id; appointments from other owners/calendars must never be rendered.
- **AUTH-003**: No state-changing operations are introduced by the `Month` tab. Any reused links to existing edit/cancel flows continue using existing POST/antiforgery and confirmation behavior.
- **AUTH-004**: Appointment notes may contain PII and MUST NOT be displayed inside month/day cells; the calendar cells use title/time/source/status level information only.
- **AUTH-005**: Read-only appointment details modal may show notes only if the existing owner-scoped event detail/list already exposes the same notes to the current owner; it must not expose notes in logs or client-visible data for other owners/calendars.

### Data and models

- **Substances**: existing `Calendar`, `CalendarEvent`, appointment source/status fields, calendar timezone and existing calendar detail view model.
- **Changes to ApplicationDbContext/EF Core models**: No baseline changes; existing calendar/event models are reused.
- **Source of business data**: shared MS SQL database through existing EF Core runtime data access.
- **Business settings/tariffs/limits**: no new settings, tariffs or limits.
- **File configuration**: no new `.env.example` variables, external connections, secrets or static business configuration.

### Database and Database Project

- **Affected Database Project Objects**: No in baseline scope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Read-only and use existing appointment records.
- **Remote target database for sync**: It is not required because no schema change is planned.
- **Checking plan after schema sync**: Verify no EF migrations and no ZZXPH0Z project changes are introduced.

## Observations and errors

- **Logated events**: no new business event stream is required. Unexpected month view data load failures may be logged with safe identifiers such as `calendarId`, owner id hash/category, month and reason code, without appointment notes or PII-heavy values.
- **Runtime service debug panel**: not used; this is Portal UI display, not ChatWebApp/runtime orchestration.
- **User errors**: if month data cannot be loaded, Portal shows a friendly error/notification and existing tabs remain usable; invalid month query falls back to current month.
- **Developer/operational errors**: diagnostics should identify denied/missing calendar, invalid month parameter, data load failure and rendering data mismatch using safe ids/reason codes.

## Criteria for success

### Measurable results

- **SC-001**: In 100% covered owner-scoped scenarios, appointments for the selected calendar appear in the correct calendar-local day cells and appointments from other calendars/owners do not appear.
- **SC-002**: The user can switch to previous month, next month and current month in under 2 seconds per navigation in local test conditions.
- **SC-003**: 100% covered empty-month scenarios, the month grid renders without errors and communicates that no appointments exist for that month.
- **SC-004**: 100% covered dense-day scenarios, 5+ appointments in one day show first 3 appointments plus `+N more`selecting `+N more` switches to `Day` view for that date without overlapping text, broken grid rows or horizontalpage overflow.
- **SC-005**: In 100% covered responsive UI checks, the `Month` tab has no incoherent overlap on desktop and mobile viewport widths.
- **SC-006**: Existing `View`, `Settings` and `Add event` tab scenarios continue to pass unchanged.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore`.
- **Backend checks**: add/update `Portal.Tests` with filter `FB054|CalendarMonth` for owner-scoped month data, calendar-local date grouping, cancelled event state, empty month and invalid month query fallback.
- **UI checks**: add/update `Portal.UiTests/FB-054-calendar-month-view.cs`; verify `Calendars -> Details?tab=month`, month navigation, appointments visible in correct day cells, no notes in month/day cells, read-only details modal with notes and without edit/cancel actions, empty month, dense day overflow `+N more` to `Day` view behavior, cancelled event presentation, desktop/mobile layout and preservation of existing `View/Settings/Add event` tabs. Tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
- **Pre-fix UI Verification for Bugfix**: Not applicable.
- **Post-fix UI Verification for Bugfix**: Not applicable.
- **Git branch/commit for bugfix**: Not applicable.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB054`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: The feature does not add external connections, secrets or environment variables.
- **Database checks**: verify no EF migrations and no `Database` project schema changes; data smoke test uses existing calendar/event records only.
- **Feature Backlog closeout**: after successful implementation and verification, update only `docs/Feature-Backlog.md` item `FB-054` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and document blocker/residual risk.

## Assumptions

- `Month` tab is added to the existing calendar detail tabs rather than replacing current `View`, because current `View` contains useful list/actions and the user explicitly asked to add a tab.
- Appointment placement uses `CalendarEvent` local date/time derived from the selected calendar timezone.
- The monthly/day overview displays compact appointment information without notes; full notes/details remain in existing list/edit flows and the owner-scoped read-only details modal to avoid exposing PII-heavy content in dense cells.
- Current Portal static assets and existing vendor libraries are sufficient or can be adapted during planning without adding a new frontend pipeline.
