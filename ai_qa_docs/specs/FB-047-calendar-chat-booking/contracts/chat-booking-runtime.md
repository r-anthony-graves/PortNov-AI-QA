# Contract: Chat Appointment Booking Runtime

## Scope

Runtime booking is available only when:

- chat session belongs to an active chat template
- chat template has one `ChatTemplateCalendarSetting`
- selected calendar belongs to the same owner
- selected calendar has `Status = Active`
- calendar assignment has non-empty `EventTitle`

If any condition fails, the chat behaves as a normal AI intake chat and no calendar context is sent.

## Calendar Context Sent to Model

Provider: `CalendarContextBuilder`

Included:

- calendar display name
- timezone
- appointment duration
- booking horizon days
- allowed weekdays and allowed local time interval
- excluded dates within horizon
- active events or derived unavailable slots within horizon
- nearest available slots for a currently requested date/time when known
- confirmation requirement flag
- instructions that final booking is server-confirmed

Excluded:

- archived calendars
- canceled events
- calendars from other owners
- events beyond booking horizon
- raw database ids
- notes/full transcript/PII beyond what is required to reason about slot availability

## Booking Coordinator Inputs

Called from `ChatOrchestrationService` after client message persistence and structured data update.

Inputs:

- `ChatSession`
- latest client `ChatMessage`
- `ChatSessionStructuredDataState.BusinessDataJson`
- transcript messages already loaded for the session
- current UTC time

Collected appointment facts:

- appointment/service request summary
- requested local date
- requested local time
- confirmation response when required

The implementation may use existing structured field extraction and prompt sections; deterministic calendar validation remains server-side.

## Outcomes

### NeedsMoreInformation

Condition:

- appointment intent exists, but service/request, date, or time is missing.

Behavior:

- no event created
- prompt context instructs model to ask exactly one missing appointment question

### OutsideBookingHorizon

Condition:

- requested local date is after `today + BookingHorizonDays` in calendar timezone.

Behavior:

- no event created
- assistant must tell the client that the current calendar does not allow booking more than `{BookingHorizonDays}` days ahead
- optionally suggest dates within the allowed horizon if useful

Required user-safe message shape:

```text
Unfortunately, the current calendar does not allow you to write more than {N} days in advance.
```

The final wording may be localized by the prompt, but it must include the actual number of days.

### Unavailable

Condition:

- requested slot violates weekday/excluded-date/time interval/minimum interval/capacity rules.

Behavior:

- no event created
- assistant should explain that the requested slot is unavailable
- provide nearest available alternatives, for example two to three slots inside horizon

### NeedsConfirmation

Condition:

- slot is available and `RequireConfirmationBeforeAdd = true`, but user has not confirmed the appointment summary.

Behavior:

- no event created yet
- assistant returns appointment summary for confirmation
- summary includes service/request, local date/time, calendar/business context safe for client, and asks for confirmation

### Booked

Condition:

- slot is available and either confirmation is not required or user confirmed the latest appointment summary.

Behavior:

- create `CalendarEvent`
- `Title` is the Chat Template Calendars tab event title
- `Notes` stores summarized user request from transcript/structured business JSON
- `Source = AiChat`
- `Status = Active`
- assistant confirms the booking with local date/time

### DuplicateBooking

Condition:

- same chat session already has an active AI-created event for the same calendar.

Behavior:

- do not create another active event
- assistant should acknowledge existing booking and avoid duplicate confirmation

### InvalidCalendar

Condition:

- assigned calendar is archived, missing, foreign-owned, or otherwise invalid at runtime.

Behavior:

- do not send availability context
- do not create event
- assistant can continue intake without promising booking, or provide safe unavailable message if appointment intent is explicit

## Transaction and Concurrency

Before insert/update:

1. Reload calendar and assignment owner-scoped.
2. Recompute local slot and UTC range.
3. Revalidate horizon, weekday, excluded date, allowed time interval and duration.
4. Count active events that conflict with same start time capacity and minimum interval.
5. Insert event only if capacity remains.

For relational DB, use a short transaction around steps 1-5. If a concurrent write makes the slot unavailable, return `Unavailable` with fresh alternatives.

## Logging

Allowed log fields:

- event name
- owner user id
- chat template id
- chat session id
- calendar id
- booking result/status
- safe reason category

Disallowed in logs:

- appointment notes
- raw transcript
- raw `BusinessDataJson`
- client name/contact/request details

## ChatWebApp Boundary

ChatWebApp continues to call the existing chat orchestration flow. It must not submit a calendar id or direct event create request. Calendar selection is resolved only from the server-side chat template assignment.
