# Contract: Calendar Month View

## Existing page route

`GET /Calendars/Details/{id?}` or existing Calendars Details route pattern remains authoritative.

The action continues to require authentication and owner-scoped calendar access. For calendars not owned by the current user, behavior remains the existing not-found/denied behavior.

## Query parameters

| Parameter | Values | Behavior |
|-----------|--------|----------|
| `tab` | `view`, `settings`, `add`, `month` | `month` activates the new Month tab. Existing values keep current behavior. |
| `month` | `YYYY-MM` | Selected month for the month calendar. Invalid or missing values fall back to current month in calendar timezone context. |
| `calendarView` | `month`, `day` | Selected FullCalendar view. Invalid or missing values fall back to `month`. |
| `date` | `YYYY-MM-DD` | Selected date for `day` view. Invalid or missing values fall back safely. |
| `eventId` | `Guid` | Existing Add/Edit event behavior remains unchanged and is not used by the Month modal. |

Example:

```text
/Calendars/Details/00000000-0000-0000-0000-000000000000?tab=month&month=2026-07&calendarView=day&date=2026-07-14
```

## Razor/UI contract

### Tab structure

- Add a `Month` tab header to the existing `Calendars -> Details` tab set.
- Use stable ids:
  - tab link: `#calendar-month-tab`
  - pane: `#calendar-month`
- Preserve existing `View`, `Settings` and `Add event` tab ids and behavior.
- Query string sync uses `history.replaceState` and must not create extra browser history entries for ordinary tab/view navigation.

### Month/Day control

The calendar control renders inside the Month tab using the existing INSPINIA/Bootstrap page structure.

FullCalendar options must include:

- month view by default
- day view support for selected date
- read-only behavior: no edit, drag, drop or resize
- event limit of 3 in month cells
- custom `eventLimitClick`/more-link handler that switches the same control to `Day` view for the clicked date
- event click handler that opens the read-only modal

Week view is not required for FB-054 unless it comes from the underlying control and can be hidden without extra risk.

### Appointment event payload

Each serialized event contains only owner-scoped data for the selected calendar:

The local `UILib` calendar asset is FullCalendar v2.9.1, so custom modal fields are serialized directly on the event object. Do not introduce a separate adapter layer for FB-054.

```json
{
  "id": "appointment-guid",
  "title": "09:00 Consultation",
  "start": "2026-07-14T09:00:00",
  "end": "2026-07-14T09:30:00",
  "className": "calendar-appointment calendar-appointment-canceled",
  "rawTitle": "Consultation",
  "displayTime": "09:00-09:30",
  "source": "AI",
  "status": "Canceled",
  "isCanceled": true,
  "notes": "Owner-visible notes only for modal"
}
```

Rules:

- `notes` must not be rendered in month/day cells.
- If `notes` are included in client data, they are used only by the owner-scoped read-only modal.
- Canceled appointments render with muted/struck-through styling and a visible `Canceled` marker.
- Long titles must not resize or break the calendar grid.

### Read-only details modal

Use Bootstrap/INSPINIA modal markup following `UILib/modal_window.html`.

Modal id:

```text
#calendarAppointmentDetailsModal
```

Required fields:

- date
- start/end time
- title
- source
- status
- notes, only inside modal when present

Forbidden fields/actions:

- edit button
- cancel button
- POST forms
- state-changing links/actions

## Error and empty states

- Empty month: keep the month grid visible and show a small clear empty state in the tab area.
- Invalid query state: fall back to defaults without throwing; existing Details page remains usable.
- Data load failure: show a friendly error/notification and keep existing tabs usable; log safe identifiers only.

## Test selectors

Implementation should add stable selectors for UI tests:

- `[data-testid="calendar-month-tab"]`
- `[data-testid="calendar-month-control"]`
- `[data-testid="calendar-appointment"]`
- `[data-testid="calendar-appointment-canceled"]`
- `[data-testid="calendar-more-link"]` if the FullCalendar more link can be wrapped or annotated safely
- `[data-testid="calendar-appointment-details-modal"]`
