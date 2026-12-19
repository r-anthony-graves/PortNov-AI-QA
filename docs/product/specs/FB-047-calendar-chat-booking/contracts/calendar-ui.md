# Contract: Calendar Management UI

## Navigation

- Left menu item: `Calendars`
- Target: `GET /Calendars`
- Icon: Font Awesome calendar icon, consistent with `_Navigation.cshtml`
- Active state: `Html.IsSelected(controller: "Calendars")`

## List Calendars

`GET /Calendars`

Purpose: show owner's non-archived calendars in a striped table.

View model:

- `Calendars`: id, name, timezone, active event count, allowed days label, allowed time label, booking horizon, updated date
- `CanCreate`: bool

UI:

- `ibox` container
- `table table-striped table-responsive`
- primary action `Create calendar`
- row action opens `GET /Calendars/{id}`
- archived calendars are hidden from default list; history access can be added later if needed

## Create Calendar

`GET /Calendars/Create`

Shows form with defaults:

- `Name`
- `TimeZoneId`
- `AllowedStartTime`
- `AllowedEndTime`
- `AppointmentDurationMinutes`
- `MinimumIntervalMinutes`
- `MaxEventsPerSlot` default 1
- `BookingHorizonDays` default 30
- `AllowedWeekdays`
- `RequireConfirmationBeforeAdd`
- initial excluded dates list optional

`POST /Calendars/Create`

Validation:

- owner must be authenticated
- name required
- allowed interval must be valid
- appointment duration must fit inside interval
- minimum interval >= 0
- max events per slot > 0
- booking horizon > 0
- at least one weekday selected
- excluded dates unique per calendar

Success:

- create active calendar
- redirect to `GET /Calendars/{id}?tab=view`
- `TempData["StatusMessage"] = "Calendar created."`

Failure:

- return same view with model errors and preserved inputs

## Calendar Detail Tabs

`GET /Calendars/{id}?tab={view|settings|add-event}`

Owner scoping:

- return 404 when calendar does not exist or does not belong to current user

Tabs:

- `View`: main calendar view
- `Settings`: edit settings, excluded dates, archive action
- `Add Event`: manual event form

Visual:

- tabs use `nav nav-tabs`
- content uses `tab-content`
- calendar view follows `UILib/calendar.html` Striped table style

## View Tab

Purpose: show active and canceled events for the selected visible range, with active events highlighted and canceled events visually muted.

Inputs:

- optional `from`
- optional `to`

Rules:

- default range is current local month or next 30 days, whichever matches the implementation selected in tasks
- show event title, local date/time, status, source, notes summary preview
- edit action only for active/manual and active/AI events owned by user
- cancel action uses confirmation dialog

## Settings Tab

`POST /Calendars/{id}/Settings`

Validation:

- same validation as create
- cannot save archived calendar as active unless future reactivation is explicitly implemented
- changing settings does not mutate existing event times, but future availability uses new settings
- if changed settings would make existing events outside rules, show non-blocking warning in UI after save

Success:

- update calendar and excluded dates
- redirect to `GET /Calendars/{id}?tab=settings`
- status notification

Archive:

`POST /Calendars/{id}/Archive`

- requires confirmation dialog
- sets `Status = Archived`, `ArchivedUtc`
- removes calendar from future chat-template selection and booking eligibility
- preserves events/history
- redirect to `/Calendars` with status notification

## Add Event Tab

`POST /Calendars/{id}/Events`

Fields:

- `Title`
- local date
- local start time
- optional notes

Validation:

- calendar belongs to owner and is active
- local date within booking horizon
- local date allowed by weekday/excluded-date rules
- local start/end within allowed interval
- duration uses calendar `AppointmentDurationMinutes`
- capacity and minimum interval must pass

Success:

- create `CalendarEvent` with `Source = Manual`, `Status = Active`
- redirect to `GET /Calendars/{id}?tab=view`
- status notification

Failure:

- return details view with `Add Event` tab active and model errors
- if unavailable, include nearest alternative slots where possible

## Edit Event

`GET /Calendars/{id}/Events/{eventId}/Edit`

`POST /Calendars/{id}/Events/{eventId}/Edit`

Rules:

- event must belong to calendar and owner
- canceled events cannot be edited
- changes re-run the same validation/capacity checks as manual add, excluding the event being edited from conflict count

## Cancel Event

`POST /Calendars/{id}/Events/{eventId}/Cancel`

Rules:

- uses confirmation dialog
- owner-scoped
- active event only
- sets `Status = Canceled`, `CanceledUtc`, optional reason
- does not hard delete

## Chat Template Calendars Tab

`GET /Chats/Edit/{id}?tab=calendars`

Adds a `Calendars` tab to existing `_EditorTabs.cshtml`.

Fields:

- select active owner calendar or "No calendar"
- text input `EventTitle`, required when a calendar is selected

`POST /Chats/{id}/Calendars`

Validation:

- chat template belongs to owner
- selected calendar belongs to owner and is active
- only one calendar assignment per template
- event title required when selected

Success:

- upsert or remove `ChatTemplateCalendarSetting`
- redirect to `GET /Chats/Edit/{id}?tab=calendars`
- status notification
