# Data Model: Local display timestamps and timezone-safe booking

## Existing persisted entities

### UTC Timestamp Fields

**Represents**: Existing persistent UTC instants such as `ChatSession.StartedUtc`, `ChatSession.LastActivityUtc`, `ChatSession.CompletedUtc`, `ChatMessage.CreatedUtc`, attachment upload timestamps, calendar `StartUtc`/`EndUtc`, export `GeneratedUtc`.

**Storage**:

- Existing MS SQL `datetime2` columns remain unchanged.
- Field names ending in `Utc` are treated as UTC even when EF materializes `DateTimeKind.Unspecified`.
- No browser local time is written back to these fields.

**Validation rules**:

- Outgoing HTML/API/realtime values must be ISO-8601 UTC with explicit UTC marker (`Z`) or an unambiguous equivalent.
- Server-side helpers must normalize `DateTimeKind.Unspecified` values from UTC columns with `DateTime.SpecifyKind(value, DateTimeKind.Utc)` before serialization/formatting.

### Calendar Event

**Represents**: Business appointment persisted in the existing calendar model.

**Existing key fields**:

- `StartUtc`: UTC instant for appointment start.
- `EndUtc`: UTC instant for appointment end.
- `LocalDate`: business calendar local date.
- `LocalStartTime`: business calendar local start time.
- `TimeZoneId`: business calendar timezone used when the event was created.
- `Status`: active/canceled lifecycle state.

**Validation rules**:

- Availability and conflict checks use business calendar local fields plus UTC instants.
- Historical events keep their original `TimeZoneId` and must remain interpretable after a calendar timezone change.

## New runtime/view models

### BrowserTimeContext

**Represents**: Request-scoped browser timezone context for the current display/filter/export/appointment request.

**Fields**:

- `TimeZoneId`: browser `Intl.DateTimeFormat().resolvedOptions().timeZone` value, typically IANA (example: `America/New_York`).
- `OffsetMinutes`: optional browser offset at request time for diagnostics/fallback.
- `IsValid`: server validation result.
- `ResolvedTimeZone`: server `TimeZoneInfo` when valid.
- `FallbackReason`: optional sanitized reason when timezone cannot be used.

**Persistence**: Not persisted in DB, session, user profile or tenant settings.

**Validation rules**:

- Treat all fields as untrusted input.
- Accept only non-empty timezone ids that resolve through `TimeZoneInfo` or supported IANA/Windows mapping.
- Log invalid/unrecognized timezone id without raw PII.

### LocalDisplayTimestamp

**Represents**: A UI rendering contract for a UTC timestamp.

**Fields**:

- `UtcIso`: ISO-8601 UTC instant with `Z`.
- `DisplayText`: browser-generated text such as `Jul 8, 2026, 12:30 PM PDT (UTC-07:00)`.
- `TimeZoneName`: short timezone name, such as `PDT`.
- `UtcOffsetText`: numeric offset, such as `UTC-07:00`.
- `FallbackUsed`: whether UTC fallback was used.

**Validation rules**:

- `DisplayText` must include date, time, short timezone name and numeric offset.
- If browser formatting fails, display a safe UTC value and notify/log according to UX context.

### LocalDateFilterRange

**Represents**: Server query range derived from browser-local filter dates.

**Fields**:

- `FromLocalDate`: optional local date from filter input.
- `ToLocalDate`: optional local date from filter input.
- `BrowserTimeZoneId`: request-scoped browser timezone id.
- `FromUtcInclusive`: UTC instant for local midnight at `FromLocalDate`.
- `ToUtcExclusive`: UTC instant for next local midnight after `ToLocalDate`.
- `PeriodType`: existing period selector, for example `LastActivity` or `Completed`.

**Validation rules**:

- `FromLocalDate <= ToLocalDate` in local date terms.
- UTC bounds are recomputed server-side from local dates and validated timezone.
- DST days must not assume 24 hours; use timezone conversion for both local midnights.

### DialogExportLocalTimeContext

**Represents**: Export request local-time metadata.

**Fields**:

- `GeneratedUtc`: existing package UTC generated instant.
- `LocalTimeZoneId`: browser timezone id used for local columns.
- `LocalTimeZoneDisplayName`: optional display name/offset for package metadata.
- `LocalColumnsEnabled`: false when timezone is invalid/unavailable.

**Validation rules**:

- UTC columns are always emitted.
- Local columns are emitted when a valid `BrowserTimeContext` is available.
- Export file generation must not persist browser timezone.

### AppointmentTimeDisplay

**Represents**: Appointment confirmation display values.

**Fields**:

- `BusinessTimeZoneId`: `Calendar.TimeZoneId`.
- `BusinessStartUtc`: UTC start instant.
- `BusinessLocalDate`: business local date.
- `BusinessLocalStartTime`: business local start time.
- `BusinessDisplayText`: primary display string.
- `VisitorTimeZoneId`: browser timezone id for the visitor request.
- `VisitorDisplayText`: optional secondary display string.
- `ShowVisitorTime`: true only when visitor timezone/local representation differs from business time.

**Validation rules**:

- Business time is always primary.
- Visitor time is hidden when it would duplicate business/calendar time.
- Visitor-entered ambiguous phrases are interpreted in visitor timezone before conversion to business calendar local time.

### CalendarSlotIdentity

**Represents**: Stable server-offered appointment slot identity.

**Fields**:

- `SlotId`: stable id from server-offered list, such as `slot_01`.
- `CalendarId`: scoped calendar id.
- `BusinessLocalDate`: business local date.
- `BusinessLocalStartTime`: business local start time.
- `StartUtc`: UTC instant for start.
- `EndUtc`: UTC instant for end.
- `IssuedAtUtc`: when the slot list was generated.

**Validation rules**:

- Booking must revalidate availability server-side using slot identity/UTC and current calendar rules.
- Invalid or expired slot id must be rejected and user asked to choose a listed option or request new slots.

## State transitions

### Date filter

1. Browser fills local date inputs and browser timezone hidden fields.
2. Server validates timezone context.
3. Server converts local date range to UTC range.
4. Query filters existing UTC columns.
5. UI renders results through local timestamp renderer.

### Export

1. Browser submits export filters plus request-scoped timezone context.
2. Server validates entitlement and filter dates.
3. Server builds UTC package records.
4. Server adds local columns/properties when timezone context is valid.
5. Writers emit UTC + local values without changing webhook contracts.

### Appointment

1. Visitor request includes browser timezone context.
2. Server-offered slots are generated in business calendar timezone with UTC instants.
3. Visitor selects a slot id or enters an ambiguous local phrase.
4. Slot id path uses server slot identity; phrase path interprets local phrase in visitor timezone and converts to business calendar time.
5. Server validates availability/conflicts in business calendar timezone.
6. Confirmation shows business time primary and visitor time only if different.
7. Booking persists existing calendar event UTC and business local fields.
