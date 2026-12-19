# Feature specification: FIX-039 Calendar LLM Extraction Booking

**Feature Branch**: `FIX-039-calendar-llm-extraction-booking`
**Created.**: 2026-06-17
**Status**: Draft
**Input description**: Implement option 2: LLM for conversation/extraction, coordinator only for deterministic booking by fix process.

## Purpose and boundaries

- **Purpose of the user script**: The client can record via AI chat when the LLM has already understood reason/service from a natural response, without repeating the server question from the coordinator.
- **Outside the region**: New calendar UI settings, new calendar schema fields, integration with external calendars, change of provider/model.
- **User roles affected**: The end client of ChatWebApp; the owner of Portal, who configured the calendar for chat template.
- **BRD compliance**: `docs/Product.Name-BRD.md`, AI intake and appointment booking within MVP.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-047: Calendars and recording of reception via AI chat`; associated with `FB-027` for structured extraction.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, `FIX-039`, source transcript from the project owner associated with `FB-047`.
- **Git workflow**: Dedicated branch `FIX-039-calendar-llm-extraction-booking` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: The fix is required for MVP appointment booking and does not add post-MVP integration.

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: ChatWebApp agent asks for reason, client responds to `need to replace spark plugs`, agent asks for date, client responds to `tomorrow 1pm`, then agent responds to `What service are you interested in?`.
- **Expected behaviour**: LLM/extraction retains appointment reason/service from the previous replica, coordinator in the presence of service/date/timeValidates calendar and creates event without new provider-call; if details are incomplete, coordinator should not interruptLLM's own service/date question.
- **Reproducibility**: playback for calendar chat template without explicit extraction markers and with assistant wording `reason for your appointment`.
- **Influence on the user/business**: client gets stuck in the booking loop, the record is not created despite the collected reason/date/time.
- **Probable area of failure**: `CalendarAppointmentCoordinator` server-authored `NeedsMoreInformation` bypass and `SimplePromptStructuredDataCollector` skip for prompts without `### Extraction rules ###`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-039-calendar-llm-extraction-booking.cs`, filter `FullyQualifiedName~FIX_039_calendar_llm_extraction_booking`, expected fail/diagnostic: transcript contains a repeat `What service are you interested in?` after `need to replace spark plugs` and `tomorrow 1pm`.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: ChatWebApp runtime only; Portal UI does not change.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: No UI changes; orchestration/runtime behavior changes.
- **UILib reference examples**: Not applicable, the UI layout does not change.
- **Component style**: Doesn't change.
- **Portal UI Conventions**: Not applicable.

## User scripts and check *(required)*

### User history 1 - Appointment reason is not lost (Priority: P1)

The client responds to the agent's natural appointment reason, then gives the date and time. The system must createrecord or deterministically return the result to availability/confirmation/horizon, rather than repeating the service question.

**Why is this a priority?**: This is the main happy path booking for generic businesses.

**Independent verification**: Backend orchestration test with fake LLM extraction and UI trace in ChatWebApp.

**Acceptance scenarios**:

1. **Dano.** chat template with selected calendar and without `### Extraction rules ###`, ** when** transcript contains `need to replace spark plugs` after questionreason and client sends `tomorrow 1pm`, **then** LLM extraction saves appointment details, coordinator creates AIcalendar event.
2. **Dano.** calendar selected, **when * appointment details incomplete, **then** coordinator returns `NoAction` and lets LLM continue conversation instead of server-authored `What service are you interested in?`.
3. **Dano.** LLM has already saved reason/service in the structured state, ** when** the client sends only the date/time, **then** coordinator books deterministically without re-referring to the provider.

### User History 2 - Deterministic booking boundaries saved (Priority: P2)

When appointment details are complete, the coordinator continues to be responsible for availability, booking horizon, confirmation, duplicate prevention and event creation.

**Why is this a priority?**: An LLM should not create events or invent availability.

**Independent verification**: existing FB-047 coordinator tests plus FIX-039 regressions.

**Acceptance scenarios**:

1. **Dano.** full appointment details from extraction, ** when** slot is available, ** then** coordinator creates exactly one AI event with configured title and notes.
2. **Dano.** slot outside horizon/unavailable/confirmation required, ** when** request is complete, **then** coordinator returns existing deterministic user-safe result.

### Border cases

- Calendar template has no explicit extraction rules.
- Existing explicit extraction rules continue to work and are not overwritten.
- LLM extraction fails or returns invalid JSON: coordinator must not produce misleading booking; LLM conversation may continue through provider path.
- Date/time-only reply must not become service.

## Requirements * (required)*

### Functional requirements

- **FR-001**: For chat template with selected active calendar structured extraction MUST run even when template system prompt lacks `### Extraction rules ###`, using calendar appointment extraction rules.
- **FR-002**: Calendar appointment extraction MUST ask LLM to populate generic `requestedService`, date and time fields from full transcript and latest message.
- **FR-003**: Coordinator MUST create/validate events only when appointment request has service/date/time; missing-information state must not bypass provider with server-authored intake questions.
- **FR-004**: Existing deterministic outcomes for booked, unavailable, outside horizon, confirmation required, invalid calendar and duplicate booking MUST remain server-authored.
- **FR-005: Existing templates with explicit extraction rules MUST continue using owner-provided rules while allowing appointment fields from business JSON to drive booking.
- **FR-006**: Orchestration MUST attempt deterministic calendar booking from existing structured state before startinganother extraction/provider call then retry deterministic booking after successful extraction if details were not complete beforeextraction.

### Authorization and security

- **AUTH-001**: No new roles or policies.
- **AUTH-002**: No new POST endpoints.
- **AUTH-003**: No Identity changes.

### Data and models

- **Substances**: existing `ChatSessionStructuredDataState`, `ChatTemplateCalendarSetting`, `Calendar`, `CalendarEvent`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL via EF Core.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: Use existing structured extraction requested/completed/failed and calendar booking events; do not add raw transcript/service/notes to new logs.
- **Runtime service debug panel**: Not used.
- **User errors**: existing ChatWebApp AI/provider error handling.
- **Developer/operational errors**: invalid extraction JSON already logs bounded redacted preview; no new secret-bearing logs.

## Success criteria * (required)*

### Measurable results

- **SC-001**: Spark plugs transcript no longer receives server-authored `What service are you interested in?`.
- **SC-002**: Backend orchestration creates AI calendar event from LLM-extracted appointment reason/date/time for a template without extraction markers.
- **SC-003**: Backend orchestration creates the final appointment from existing LLM-extracted service plus the latest date/time reply without invoking the provider again.
- **SC-003**: `FB047|FIX038|FIX039` backend tests and FIX-039 UI regression pass; no Database or `.env.example` changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX039"|FIX038|FB047|StructuredDataCollection"`.
- **UI checks**: `Portal.UiTests/FIX-039-calendar-llm-extraction-booking.cs`, `FullyQualifiedName~FIX_039_calendar_llm_extraction_booking`.
- **Pre-fix UI Verification for Bugfix**: run before production changes and record expected fail in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: same test should pass after fix.
- **Git branch/commit for bugfix**: branch `FIX-039-calendar-llm-extraction-booking`, expected commit `fix(FIX-039): calendar-llm-extraction-booking`.
- **Launching UI tests**: per standard: check `http://localhost:64921/Chats`, use compose if needed, run Portal.UiTests with runsettings, stop compose if started only for test.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: no schema changes; verify diff excludes `Database/`.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Existing LiteLLM-compatible provider is available in deployed/runtime environments where AI chat works.
- Calendar extraction fallback applies only when an active calendar is selected for the chat template.
- Coordinator remains the only component that writes `CalendarEvent`.
