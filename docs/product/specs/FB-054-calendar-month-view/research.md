# Research: FB-054 Month view for appointments in Calendars

## Decision 1: Calendar control

**Decision**: use the `UILib/calendar.html` FullCalendar pattern as the UI reference/control for `Month` and `Day` modes. The local UILib asset is FullCalendar v2.9.1, so custom modal fields should be placed directly on the event object rather than under `extendedProps`. Add only local static assets needed by Portal: `fullcalendar.min.js`, `fullcalendar.css`, and `fullcalendar.print.css` only if needed. Reuse existing Portal `moment`/`jquery-ui` when compatible. Configure the control as read-only: no `editable`, no drag/drop, no event creation, no state-changing buttons.

**Rationale**: the owner requested `App Views -> Calendar` and later clarified that `+N more` should switch the same control to `Day` view. FullCalendar already provides month/day view switching, event rendering and overflow behavior aligned with that request.

**Alternatives considered**:

- Hand-built Razor table: rejected for baseline because it would recreate month/day switching and dense-day behavior already present in the requested UILib control.
- CDN/npm package: rejected because the feature must not add a new frontend package manager/build pipeline or runtime network dependency.

## Decision 2: Month/day data projection

**Decision**: extend `CalendarSettingsService.BuildDetailsAsync` or a small Calendars-local helper to project existing `CalendarEvent` records into a `CalendarMonthViewModel`. Query by owner id, calendar id and selected date range. Use `CalendarEvent.LocalDate`, `LocalStartTime`, `LocalEndTime` and `TimeZoneId` for placement; do not recalculate placement from browser timezone.

**Rationale**: the existing service already owns the Details model and owner-scoped calendar access. Calendar-local fields match the acceptance criteria and avoid browser/server timezone drift.

**Alternatives considered**:

- New public JSON endpoint: deferred unless implementation finds payload size or navigation latency requires it. The initial plan can safely server-render the current month/day event payload and update URL state client-side.
- Query all events then filter in JavaScript: rejected because owner/calendar/month filtering belongs on the server.

## Decision 3: Dense day overflow

**Decision**: render at most 3 appointments per day in month cells and show FullCalendar `+N more`. Override the more-link behavior so it calls `gotoDate(selectedDate)` and `changeView('agendaDay')` on the same calendar instance instead of opening a popover/modal.

**Rationale**: this matches the clarification: click on `+N more` must show `Day` view in the same control. It also keeps month cells stable at desktop and mobile widths.

**Alternatives considered**:

- Open modal with all day appointments: rejected by owner clarification.
- Let month cells grow to fit all events: rejected because it breaks readability and responsive layout.

## Decision 4: Appointment click and notes

**Decision**: appointment click opens a Bootstrap/INSPINIA read-only details modal. The modal shows date, start/end time, title, source, status and notes when notes are present and already owner-visible. Month/day cells and event chips never render notes.

**Rationale**: notes can contain PII-heavy content. The spec allows notes only in owner-scoped read-only details modal and explicitly forbids notes inside cells.

**Alternatives considered**:

- Navigate to existing Add/Edit event tab on click: rejected because owner selected read-only modal; edit/cancel remain in existing tabs.
- Render notes in tooltip/cell: rejected by AUTH-004/FR-018.

## Decision 5: URL state

**Decision**: keep existing tab query behavior and add month/day state query params:

- `tab=month`
- `month=YYYY-MM`
- `calendarView=month|day`
- `date=YYYY-MM-DD` for selected day view

Use `history.replaceState` for tab/view/month/date changes, consistent with Portal tab conventions.

**Rationale**: `Details.cshtml` already syncs tab state through the query string. Extending this pattern preserves reload/share behavior without new routes.

**Alternatives considered**:

- Session/local storage: rejected because the spec requires restore through URL/query string.
- Separate `Month` route/action: rejected because the feature belongs inside the existing Details tab set.

## Decision 6: Testing

**Decision**: add backend coverage in `Portal.Tests/Calendars/FB054_CalendarMonthViewTests.cs` and UI coverage in `Portal.UiTests/FB-054-calendar-month-view.cs`.

Backend checks:

- owner-scoped selected-calendar data
- calendar-local grouping
- cancelled event projection
- empty month
- invalid month/date query fallback
- dense-day overflow metadata or event count/order projection

UI checks:

- `Month` tab appears and can be restored via `?tab=month`
- appointments appear in correct day cells
- cancelled appointment is muted/struck-through with `Canceled`
- click appointment opens read-only modal and no edit/cancel actions
- notes absent from month/day cells and present only in modal
- `+N more` switches same control to `Day` view
- desktop/mobile layout has no incoherent overlap

**Rationale**: the feature has both service-level owner/security behavior and browser interaction behavior, so both test layers are needed.
