# Appointment Timezone Contract

## Scope

Applies to ChatWebApp appointment requests, calendar server actions, available slot display and booking confirmation.

## Timezone roles

`BusinessTimeZoneId`:

- Source: `Calendar.TimeZoneId`.
- Purpose: allowed hours, excluded dates, booking horizon, capacity, conflict checks and primary appointment display.
- Persistence: stored on existing calendar/event records where already modeled.

`VisitorTimeZoneId`:

- Source: visitor browser timezone for the current request.
- Purpose: interpret ambiguous visitor phrases and optionally show visitor-local equivalent.
- Persistence: request-scoped only; not stored in DB/session/profile.

## Slot offer contract

Server-offered slots include:

```json
{
  "slotId": "slot_01",
  "calendarId": "00000000-0000-0000-0000-000000000000",
  "businessLocalDate": "2026-07-08",
  "businessLocalStartTime": "10:00",
  "businessTimeZoneId": "America/Los_Angeles",
  "startUtc": "2026-07-08T17:00:00Z",
  "endUtc": "2026-07-08T18:00:00Z",
  "issuedAtUtc": "2026-07-08T16:30:00Z"
}
```

Rules:

- UI may display visitor equivalent, but booking uses `slotId` or UTC instant plus server-side revalidation.
- Invalid/expired slot id is rejected and user is asked to choose a currently listed slot.

## Visitor phrase interpretation

For phrases such as `tomorrow at 10`:

1. ChatWebApp sends request-scoped `VisitorTimeZoneId`.
2. Runtime prompt/action context includes visitor local date/time context.
3. Parsed local date/time is treated as visitor local time.
4. Server converts visitor local time to UTC.
5. Server converts UTC to business calendar local date/time.
6. Availability/conflict checks run against business calendar local rules.

If visitor timezone is invalid/unavailable:

- Server asks for explicit date/time or offers server-generated slots.
- It must not silently interpret the phrase as business timezone unless the UI/AI message clearly says so.

## Confirmation display

Primary row:

```text
Business time: Jul 8, 2026, 10:00 AM PDT (UTC-07:00)
```

Secondary row only when different:

```text
Your time: Jul 8, 2026, 1:00 PM EDT (UTC-04:00)
```

Rules:

- If visitor timezone equals business timezone or produces the same local display, omit `Your time`.
- Use `Business time`, not domain-specific wording tied to one vertical.
- Always confirm before final booking when the appointment was derived from ambiguous visitor text and confirmation is required by calendar settings.

## DST policy

- Invalid local time: reject with recoverable message and ask for another time or show slots.
- Ambiguous visitor-entered local time: ask for confirmation/slot selection; do not silently choose an offset.
- Server-offered slots carry UTC instants and are safe to book after revalidation.

## Booking persistence

On successful booking, existing `CalendarEvent` fields are populated:

- `StartUtc`
- `EndUtc`
- `LocalDate`
- `LocalStartTime`
- `TimeZoneId`

Visitor timezone is not persisted.
