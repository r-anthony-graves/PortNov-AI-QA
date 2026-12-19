# Bugfix specification: FIX-041 Calendar natural date server validation

**Feature Branch**: `FIX-041-calendar-natural-date-server-validation`  
**Created.**: 2026-06-18  
**Status**: Complete  
**Input description**: Implement agreed recommendations: deterministic parser/coordinator should understand month-name datesLLM prompt should be generic and avoid invented availability when server validation did not happen.

## Purpose and boundaries

- **Purpose of the user script**: The end client may call the appointment date in the natural US format with the name of the month, and the record goes through the server-side calendar validation instead of LLM-simulated availability.
- **Outside the region**: new UI navigation, new calendar settings, cancellation of coordinator, external calendar integrations, change of database scheme.
- **User roles affected**: the end client of ChatWebApp; the template owner receives the correct `CalendarEvent`.
- **BRD compliance**: `docs/Product.Name-BRD.md`, appointment/chat automation MVP.
- **backlog correspondence**: `docs/Feature-Backlog.md`, associated with `FB-047`; structured runtime from `FB-027`.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-041`, open to pre/post trace, backend tests, build and commit.
- **Git workflow**: Dedicated branch `FIX-041-calendar-natural-date-server-validation` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: bug blocks MVP appointment booking for common US natural dates (`July 3 at 1pm`, `Jul 3rd 13:00`).

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: After `July 3 at 1pm` agent responds as if he has checked availability himself, can declare `1:00 PM is not available` and simultaneously show `13:00-14:00` as available; no event is created in the calendar.
- **Expected behaviour**: parser extracts date/time from month-name date, coordinator validates calendar rules server-side, then returns booking confirmation or deterministic unavailable/horizon/weekday message.
- **Reproducibility**: playback for latest client messages with month names (`July 3`, `July 3rd`, `Jul 3, 2026`) where service is already known.
- **Influence on the user/business**: appointment flow becomes contradictory and can fail to book valid slots, reducing trust in calendar availability.
- **Probable area of failure**: `Portal/Services/Calendars/AppointmentRequestParser.cs` lacks month-name date parsing; `ChatPromptBuilder` still leaves room for LLM to phrase availability as if it checked a slot.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-041-calendar-natural-date-server-validation.cs`, filter `FullyQualifiedName~FIX_041_calendar_natural_date_server_validation`, expected fail: after sending `MMMM d at 1pm`, no AI `CalendarEvent` exists and server-authored booking confirmation is absent.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: ChatWebApp transcript behavior only; Portal UI layout is unchanged.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: no visible UI changes; keep existing ChatWebApp message flow and server-authored calendar replies.
- **UILib reference examples**: UI layout/components do not change.
- **Component style**: Existing ChatWebApp chat UI stays unchanged.
- **Portal UI Conventions**: Not applicable; no tabs/dialogs/notifications are changed.

## User scripts and check *(required)*

### User Story 1 - Month-name date booking (Priority: P1)

The client answers the date question with a phrase like `July 3 at 1pm`, and the calendar records the appointment if the slot is allowed and free.

**Why is this a priority?**: A broken transcript from owner and common US scheduling syntax.

**Independent verification**: backend parser/coordinator regression and ChatWebApp UI regression seed known service, send month-name date/time, then verify server-authored booking and `CalendarEvent`.

**Acceptance scenarios**:

1. **Dano.** service is already collected and calendar allows weekdays 09:00-17:00, ** when** client sends `July 3 at 1pm`, **then** server validates the slot and creates an AI calendar event at 13:00 if available.
2. **Dano.** same state, ** when** client sends `Jul 3rd, 2026 at 13:00`, ** then** parser resolves the same local date/time without falling through to provider-only availability.

---

### User History 2 - No invented LLM availability (Priority: P1)

If server validation did not happen, LLM may collect missing details but must not claim that a slot was checked, unavailable, available, or booked.

**Why is this a priority?**: prevents contradictory responses like "not available" while listing the same time as available.

**Independent verification**: prompt regression checks appointment instructions include explicit server-validation-only availability wording.

**Acceptance scenarios**:

1. **Dano.** appointment prompt with selected calendar context, ** when** prompt is built, ** then** it tells the provider not to declare availability or booking unless the server provided that result.
2. **Dano.** parser cannot fully understand a future unsupported format, ** when** provider responds, ** then** prompt guidance keeps it in collection/clarification mode rather than simulated availability.

### Border cases

- Month names support full and common abbreviated English names (`January`/`Jan`, `September`/`Sep`/`Sept`).
- Ordinal day suffixes (`1st`, `2nd`, `3rd`, `4th`) and optional comma/year are accepted.
- If year is omitted and the date already passed in the current calendar year, parser rolls to next year.
- Parsed dates still obey booking horizon, allowed weekdays, excluded dates, capacity, and allowed hours.
- Existing relative dates, slash dates, ISO dates, weekday parsing, suggested-slot selection and generic service extraction remain unchanged.

## Requirements * (required)*

### Functional requirements

- **FR-001**: Parser MUST extract `LocalDate` from English month-name dates in latest client text and aggregate fallback.
- **FR-002**: Parser MUST support `Month day`, `Month day year`, `Month day, year`, and ordinal suffixes with optional time in the same message.
- **FR-003**: Coordinator MUST server-validate parsed month-name date/time through existing availability/booking services.
- **FR-004**: If month-name date is outside booking horizon, disallowed weekday/date, or unavailable, response MUST come from deterministic calendar services with existing user-safe messages/suggestions.
- **FR-005**: LLM prompt MUST explicitly prohibit invented availability, unavailable, checked, or booked claims unless the server supplied that result.
- **FR-006**: Existing FIX-038, FIX-039, FIX-040 and FB-047 appointment regressions MUST remain green.

### Authorization and security

- **AUTH-001**: No authorization changes; existing owner-scoped calendar assignment and session token checks remain.
- **AUTH-002**: No new POST/UI state-changing actions.
- **AUTH-003**: Identity APIs unchanged.

### Data and models

- **Substances**: existing `ChatSession`, `ChatMessage`, `ChatSessionStructuredDataState`, `CalendarEvent`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL through existing EF Core context.
- **Business settings/tariffs/limits**: No new settings.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: Existing `AppointmentRequested`, booking/unavailable logs remain; no raw transcript logging is added.
- **Runtime service debug panel**: Not used.
- **User errors**: Existing unavailable/horizon/weekday/confirmation messages remain deterministic.
- **Developer/operational errors**: backend tests cover parser and orchestration behavior; no new secrets or PII logging.

## Success criteria * (required)*

### Measurable results

- **SC-001**: FIX-041 UI regression passes and creates a calendar event for `MMMM d at 1pm`.
- **SC-002**: Backend `FIX041|FIX040|FIX039|FIX038|FB047` selected tests pass.
- **SC-003**: No Database schema, `.env.example`, UI layout, or new dependency changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore` or project build fallback if Database tooling blocks solution build.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX041"|FIX040|FIX039|FIX038|FB047"`.
- **UI checks**: `Portal.UiTests/FIX-041-calendar-natural-date-server-validation.cs`; no layout change.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_041_calendar_natural_date_server_validation` before production code change; record expected fail in quickstart.
- **Post-fix UI Verification for Bugfix**: same filter should pass after fix; record in quickstart.
- **Git branch/commit for bugfix**: branch `FIX-041-calendar-natural-date-server-validation`; expected commit `fix(FIX-041): calendar-natural-date-server-validation`.
- **Launching UI tests**: follow standard `/Chats` readiness, compose or local dotnet run fallback, and common `UiBrowserLauncher`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: no schema changes; verify no `Database/` diff.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- English month-name formats are the MVP target because the observed broken transcript and BRD market are US-oriented.
- Calendar timezone remains source of local date interpretation; this fix does not change timezone selection UX.
- LLM remains responsible for conversation/extraction, but final availability and event creation remain server responsibilities.
