# Research: FB-047 Calendars and appointments via AI chat

## 1. Storing calendars and linking to a chat template

**Decision**: add separate SQL tables `Calendars`, `CalendarExcludedDates`, `CalendarEvents`, `ChatTemplateCalendarSettings` to `Database/dbo/Tables`; reflect them in EF CoreModels and `ApplicationDbContext`. The chat template link is stored in a separate table with a unique index over `ChatTemplateId`, rather than addingnullable calendar fields directly in `ChatTemplates`.

**Justification**: a separate settings table saves one calendar per template, allows you to expand settingsassigns without changing the core template row and repeats the existing pattern of individual settings tables for the Chat tabsTemplates.

**Alternatives**:

- ZZXPH0ZZ/ZZXPH1ZZ fields are directly in `ChatTemplates`: simpler, but mixes independent capability with core essence and harder to develop.
- External calendar provider: not required for MVP, adds OAuth/secrets/integration risks.

## 2. Slot availability, capacity and booking horizon

**Decision**: `CalendarAvailabilityService` calculates slots by timezone calendar, allowed weekdays, excluded dates, allowed timeinterval, appointment duration, minimum interval and `BookingHorizonDays`. `CalendarBookingService` re-checks the same slot before the transaction.insert/update only counts active events. `MaxEventsPerSlot` sets the capacity of one start time, default 1.

**Justification**: The rule model should be the same for UI, manual addition and AI booking. Repeated server-side check before recording prevents race when the model has offered a slot that has already been occupied.

**Alternatives**:

- Check availability only in a prompt context: it is not safe because LLM is not the source of truth.
- Use a unique index only for `(CalendarId, StartUtc)`: does not support capacity greater than 1 and minimum interval.

## 3. Calendar UI by UILib reference

**Decision**: add `Calendars` to the left menu and implement a list/detail pages on Razor/Bootstrap/INSPINIA.use `UILib/calendar.html` as reference for striped calendar/table presentation, `UILib/tabs.html` for tabs, `UILib/form_basic.html` for forms, `UILib/table_basic.html`For list/table. If `Portal/wwwroot` already has fullcalendar assets, use them as an existing vendor asset; if not,Make a server-rendered agenda/month table with `table table-striped` and the same visual conventions without adding a new dependency.

**Justification**: AGENTS requires the use of UILib as an example directory, rather than permission to add a new frontend framework/dependency. Razor implementation retains the current Portal UX and testability.

**Alternatives**:

- Add npm/fullcalendar package: Violates the restriction on the new pipeline/dependency for this feature.
- Make only plain list without calendar-like view: does not meet the `UILib/calendar.html` appearance requirement.

## 4. Connecting to AI orchestration

**Decision**: Extend `ChatPromptBuilder` calendar context block, which is built through `CalendarContextBuilder` for active use onlyThe calendar assigned to the current chat template. `ChatOrchestrationService` after saving client message and structured data updatecalls appointment booking coordinator: it defines booking intent/confirmation state by structured business JSON and transcriptsummary, validates date/time, horizon, rules, and capacity, then either adds an event or returns a server-authoredbooking guidance/summary/alternatives for an assistant answer.

**Justification: existing chat flow already stores structured state and transcript; calendar logic must remaindeterministic server-side. The model receives the context of availability and instructions, but the record in the calendar performs onlyPortal service.

**Alternatives**:

- Give the model itself to "decide" that the event is created: creates a discrepancy between the answer and the database.
- Add a separate public calendar booking endpoint to ChatWebApp with calendar id: increases the attack surface and violates the "no arbitrary calendar id" rule.

## 5. Notes, privacy and logging

**Decision**: `CalendarEvent.Notes` stores a summary of the user request from transcript/structured business JSON, available only to the owner. Logs.booking flow contains only safe identifiers, result code, calendar id/template id/session id and reason category; notes rawTranscript, service details and PII are not logged.

**Justification**: Notes are required by the owner for reception, but should not be included in operational logs. This meets the BRD metrics/observability requirements without PII.

**Alternatives**:

- Store full transcript in notes: convenient but redundant and increases PII exposure.
- Do not store notes: does not comply with the requirement to save a user request in an event.
