# Data Model: FB-054 Month view for appointments in Calendars

## Existing EF entities reused

### Calendar

Existing owner-scoped calendar record. No schema change.

Relevant fields:

- `Id`
- `OwnerUserId`
- `Name`
- `Status`
- `TimeZoneId`

### CalendarEvent

Existing appointment/event record. No schema change.

Relevant fields:

- `Id`
- `OwnerUserId`
- `CalendarId`
- `Title`
- `Notes`
- `StartUtc`
- `EndUtc`
- `LocalDate`
- `LocalStartTime`
- `TimeZoneId`
- `Source`
- `Status`
- `CanceledUtc`
- `CancelReason`

## New/extended view models

### CalendarDetailsViewModel

Extend with:

- `MonthView: CalendarMonthViewModel`

`ActiveTab` accepts existing values `view`, `settings`, `add` and new value `month`.

### CalendarMonthViewModel

Purpose: data contract for the read-only Month/Day control inside `Calendars -> Details`.

Fields:

- `CalendarId: Guid`
- `CalendarName: string`
- `CalendarTimeZoneId: string`
- `Month: string` in `YYYY-MM`
- `CurrentView: string` with allowed values `month`, `day`
- `SelectedDate: DateOnly?`
- `RangeStart: DateOnly`
- `RangeEndExclusive: DateOnly`
- `Events: IReadOnlyList<CalendarMonthEventViewModel>`
- `EventsJson: string` or equivalent safe JSON payload for FullCalendar
- `HasEvents: bool`

Validation/normalization:

- invalid `month` falls back to current month in calendar timezone context
- invalid `calendarView` falls back to `month`
- `date` is used only for `day` view; invalid/missing date falls back to first day of selected month or today when in selected month
- range must include the visible month plus any adjacent days required by the calendar grid only if the UI needs them

### CalendarMonthEventViewModel

Purpose: owner-scoped compact appointment payload for month/day rendering and read-only modal.

Fields:

- `Id: Guid`
- `Title: string`
- `Notes: string?`
- `LocalDate: DateOnly`
- `LocalStartTime: TimeOnly`
- `LocalEndTime: TimeOnly?`
- `DisplayTime: string`
- `Source: string`
- `Status: string`
- `IsCanceled: bool`
- `CancelReason: string?`
- `CssClass: string`
- `FullCalendarStart: string`
- `FullCalendarEnd: string?`

Rules:

- `Title`, `DisplayTime`, `Source`, `Status`, `IsCanceled` are available to cells/events.
- `Notes` are included only for the read-only details modal and must not be rendered in month/day cells or logs.
- Canceled events use a muted/struck-through CSS class and a `Canceled` marker.
- Placement uses `LocalDate`/`LocalStartTime` rather than browser-local conversion.

### CalendarMonthRequest

Implementation may use a local helper/record rather than public model.

Fields:

- `Tab: string?`
- `Month: string?`
- `CalendarView: string?`
- `Date: string?`

Rules:

- `tab=month` activates the Month tab.
- `month` accepts `YYYY-MM`.
- `calendarView` accepts `month` or `day`.
- `date` accepts `YYYY-MM-DD`.
- all invalid values degrade to safe defaults and do not throw.

## Relationships

- One `Calendar` has many `CalendarEvent`.
- `CalendarMonthViewModel.Events` includes only events where:
  - `CalendarEvent.OwnerUserId == currentOwnerUserId`
  - `CalendarEvent.CalendarId == selectedCalendarId`
  - `CalendarEvent.LocalDate` falls in selected month/day range

## Security and privacy invariants

- Owner and calendar filters are server-side.
- Appointments from other owners/calendars must never be serialized into the page.
- Notes are never displayed inside month/day cells and are not logged.
- Month/Day control is read-only and does not introduce POST/state-changing operations.

## Database impact

- No new tables, columns, indexes, migrations or Database project changes.
- Existing data smoke tests should create `CalendarEvent` rows through current test helpers.
