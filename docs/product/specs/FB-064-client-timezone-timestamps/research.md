# Research: Local display timestamps and timezone-safe booking

## Decision: Persistent timestamps remain UTC-only

**Decision**: Existing persistent `*Utc` fields remain UTC instants. No `datetimeoffset` migration and no persisted browser timezone. Server emits HTML/API/realtime timestamp values as ISO-8601 UTC with explicit `Z` or equivalent UTC marker.

**Rationale**: This preserves existing query/index behavior, webhook contracts, audit semantics and historical data. It also avoids mixing viewer-specific timezone with shared business data.

**Alternatives considered**:

- Store local timestamps per user/session: rejected because browser timezone is request-scoped and would create ambiguous cross-user records.
- Migrate all timestamps to `datetimeoffset`: rejected for this feature because current requirement is UI/display behavior, not a schema migration.
- Format everything server-side in server local time: rejected because server timezone is not the client timezone.

## Decision: Browser display uses shared client-side formatter

**Decision**: Portal and ChatWebApp render user-facing timestamps through an app-local JS formatter using browser `Intl.DateTimeFormat`. Razor and realtime payloads expose UTC machine values; the formatter produces local display text like `Jul 8, 2026, 12:30 PM PDT (UTC-07:00)`.

**Rationale**: The browser is the agreed source for viewer timezone. Client-side rendering handles Portal operator and ChatWebApp visitor independently and keeps initial render/realtime append consistent.

**Alternatives considered**:

- Server renders browser local time after reading a persisted user timezone: rejected because browser timezone must not be persisted.
- Moment.js usage: rejected for new work because native `Intl` covers required browser-local formatting and no new pipeline/dependency is needed.
- Keep current short `toLocaleTimeString` only: rejected because requirement needs date/time plus short timezone and numeric offset.

## Decision: Server-side request context validates browser timezone when server must compute

**Decision**: Forms/actions that require server computation accept request-scoped `BrowserTimeZoneId` and optional diagnostics such as browser offset. Server treats all browser timezone fields as untrusted, resolves them with `TimeZoneInfo`, and recomputes authoritative UTC ranges/local export values.

**Rationale**: Date filters, exports and visitor appointment phrase interpretation require server-side UTC conversion. Recomputing server-side prevents tampering with submitted UTC bounds.

**Alternatives considered**:

- Trust hidden `FromUtc`/`ToExclusiveUtc` fields from the browser: rejected because hidden fields can be modified.
- Persist timezone in user profile/session: rejected by clarification.
- Add a timezone mapping NuGet dependency now: rejected unless implementation proves .NET 8 `TimeZoneInfo` mapping is insufficient in target runtime.

## Decision: Local date filters are local-day to UTC-range conversions

**Decision**: Dashboard, Sessions and Dialog Export filters keep user-entered local calendar dates. Server converts `[from local midnight, next local midnight)` in the browser timezone to UTC before querying `StartedUtc`, `LastActivityUtc`, `CompletedUtc`, etc.

**Rationale**: A local business day in Pacific/Eastern timezone does not match a UTC day, especially near midnight and DST.

**Alternatives considered**:

- Existing `.Date`/`AddDays(1)` UTC logic: rejected because it shifts local user days.
- Client-only filtering after fetching UTC rows: rejected for performance, pagination, security and export correctness.

## Decision: Export includes UTC and local columns

**Decision**: Export packages retain existing UTC columns and add local timestamp columns calculated in the browser timezone of the exporting request. Package metadata includes the local timezone id used. If timezone is invalid/unavailable, export still succeeds with UTC columns and a logged/fallback status; local columns are empty or explicitly marked unavailable according to writer format.

**Rationale**: UTC is needed for audit/integration; local columns are needed for human readability.

**Alternatives considered**:

- Replace UTC columns with local columns: rejected because audit and deterministic external processing need UTC.
- Generate local columns in browser after download: rejected because CSV/XLSX/PDF/JSON contents are server-generated files.

## Decision: Appointment business time is primary, visitor time conditional

**Decision**: Appointment business rules use `Calendar.TimeZoneId`. Confirmation display shows business/calendar time as primary. Visitor/browser equivalent is shown only when it differs from business time. Visitor phrases like `tomorrow at 10` are interpreted in visitor browser timezone, converted to business calendar local time and UTC, then validated.

**Rationale**: Business availability is defined by business calendar hours, not the visitor's local clock. Conditional visitor time prevents noisy duplicate rows when both timezones are the same.

**Alternatives considered**:

- Treat all appointment inputs as business timezone: rejected because visitor phrases were clarified as visitor browser time.
- Treat all appointment displays as visitor timezone only: rejected because business schedule owners need stable business slots and conflict checks.
- Always show both business and visitor rows: rejected because owner clarified visitor time should be hidden when identical.

## Decision: Server-offered slot identity prevents cross-timezone conflicts

**Decision**: Server-offered slots carry stable `slotId` and UTC instant/business local fields. Booking repeats server-side availability validation using the selected slot/UTC instant before creating the event.

**Rationale**: Two visitors in different timezones can see different local equivalents for the same business slot. Slot identity and repeat validation prevent duplicate or shifted bookings.

**Alternatives considered**:

- Book based only on the visitor-displayed text: rejected because text is timezone-dependent and ambiguous.
- Client-side conflict detection: rejected because server owns availability and capacity.

## Decision: DST invalid/ambiguous times are explicit paths

**Decision**: Invalid local times are rejected with a recoverable message. Ambiguous user-entered local times require confirmation or selection from server-offered slots; server-offered slots carry a concrete UTC instant and avoid ambiguity at booking time.

**Rationale**: Silent correction around DST can create appointments at the wrong instant. Explicit confirmation keeps data correct and testable.

**Alternatives considered**:

- Let `TimeZoneInfo.ConvertTimeToUtc` silently choose an offset for ambiguous input: rejected for visitor-entered appointment phrases.
- Assume all local days have 24 hours: rejected because DST days can be 23 or 25 hours.

## Decision: Database project stays unchanged

**Decision**: No planned changes to `Database/`, `Database.sqlproj`, DACPAC or schema sync. Existing `CalendarEvents` local/UTC fields are sufficient.

**Rationale**: The feature is a presentation/request-context correction and existing appointment records already store UTC plus business local fields.

**Alternatives considered**:

- Add browser timezone columns to chat sessions/events: rejected by request-scoped clarification.
- Add persisted export timezone records: rejected because export timezone is per request.
