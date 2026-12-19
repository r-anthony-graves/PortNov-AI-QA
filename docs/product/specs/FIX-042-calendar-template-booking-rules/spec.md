# Bugfix specification: FIX-042 Calendar template booking rules

**Feature Branch**: `FIX-042-calendar-template-booking-rules`  
**Created.**: 2026-06-18  
**Status**: Complete  
**Input description**: “Fix a scenario where deterministic booking ignores the chat-template system prompt rules: authorized services and the mandatory phone number before scheduling.”

## Purpose and boundaries

- **Purpose of the user script**: The end client cannot be recorded in a calendar if the chat-template prompt requires additional recording conditions and these conditions are not met.
- **Outside the region**: UI calendar settings, new fields in the database, new extraction rules editor scheme, refusal of coordinator, integration with external calendars.
- **User roles affected**: the end client of ChatWebApp; the template owner gets more reliable compliance with their scheduling instructions.
- **BRD compliance**: `docs/Product.Name-BRD.md`, appointment/chat automation MVP.
- **backlog correspondence**: `docs/Feature-Backlog.md`, associated with `FB-047`; structured runtime from `FB-027`.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-042`, status closed after pre/post trace, backend tests, build fallback and commit.
- **Git workflow**: Dedicated branch `FIX-042-calendar-template-booking-rules` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: bug blocks MVP appointment booking reliability by allowing server-created events that violate the owner's prompt-defined business rules.

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: system prompt says services can be only `consultation`, `cleaning`, `oil change`, unsupported services should call office, and contact phone is required before scheduling. After user asks for `tire change`, then sends `July 3 at 1pm`, the agent returns server-authored booking confirmation and creates a calendar event without phone and for an unsupported prior service.
- **Expected behaviour**: before any event creation, deterministic booking checks prompt-derived scheduling constraints. Unsupported service must block booking with call-office guidance. If the service is allowed but phone is required and missing, booking must be blocked with a request for contact phone.
- **Reproducibility**: playback when calendar is selected, prompt lacks explicit extraction rules for phone/allowed service status, structured state contains `requestedService: Tire change`, and latest user message contains a valid date/time.
- **Influence on the user/business**: calendar can store invalid appointments, violate owner instructions, and skip required contact information.
- **Probable area of failure**: `CalendarAppointmentCoordinator` books when `AppointmentRequestParser` has service/date/time; prompt-specific service whitelist and phone requirement are only in LLM prompt and are not enforced by deterministic booking boundary.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-042-calendar-template-booking-rules.cs`, filter `FullyQualifiedName~FIX_042_calendar_template_booking_rules`, expected fail before production fix: sending a valid date/time after unsupported service results in AI `CalendarEvent` instead of no event plus call-office guidance.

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

### User Story 1 - Unsupported service cannot be booked (Priority: P1)

Customer first requests service outside the allowed template list then provides a valid appointment date/time.Create an event and tell the client to call the office when the prompt says unsupported services should call.

**Why is this a priority?**: Owner-reported production-like transcript and the highest risk because it stores an invalid appointment.

**Independent verification**: UI regression seeds chat template prompt, structured `requestedService: Tire change`, sends `July 3 at 1pm`, and verifies no `CalendarEvent` exists plus assistant message contains unsupported-service guidance.

**Acceptance scenarios**:

1. **Dano.** Selected calendar and prompt with `Service - can be ONLY consultation, cleaning, oil change`, ** when** client previously requested `tire change` and then sends `July 3 at 1pm`, **then** coordinator must not create an event and must return a call-office/unsupported-service response.
2. **Dano.** The stale unsupported service must not permanently poison the session if the latest message clearly corrects it.

---

### Required phone blocks booking until provided (Priority: P1)

If prompt says contact phone number is mandatory before scheduling, a supported service and valid date/time are not enough to create a calendar event until the client supplies a phone number.

**Why is this a priority?**: it preserves the owner's required intake data and prevents unusable appointments.

**Independent verification**: backend coordinator regression uses supported service/date/time with no phone and expects a server-authored request for contact phone and no event; another regression includes phone and expects booking.

**Acceptance scenarios**:

1. **Dano.** prompt requires contact phone, supported service is `consultation`, and user sends `July 3 at 1pm`, ** when** nophone-like value exists in the transcript/structured data, then** coordinator asks for a contact phone and does not book.
2. **Dano.** The client provides a phone-like value with supported service/date/time, then** existing calendar availability validation and event creation proceed normally.

### Border cases

- Prompt may contain only `### Dialog instructions ###`; calendar fallback extraction must still be protected by deterministic constraints.
- Phone requirement detection must not log or expose raw phone numbers beyond existing transcript/event notes behavior.
- Service whitelist matching is case-insensitive and whitespace/punctuation tolerant.
- If latest client message explicitly contains an allowed service, it can override a stale unsupported service in structured state before booking.
- Existing calendar rules still apply after constraints pass: horizon, allowed weekdays, excluded dates, working hours, capacity, confirmation requirement.
- Calendar prompt remains generic; no dental/automotive hardcode is introduced.

## Requirements * (required)*

### Functional requirements

- **FR-001**: System prompt-derived calendar booking constraints MUST be evaluated before coordinator creates a `CalendarEvent`.
- **FR-002**: If prompt defines allowed services and current requested service is outside the list, coordinator MUSTreturn a user-safe unsupported-service message and MUST NOT create a calendar event.
- If prompt requires contact phone before scheduling and no phone-like value is present in current clientmessage, prior client transcript or structured business JSON, coordinator MUST ask for contact phone and MUST NOTcreate a calendar event.
- **FR-004**: If the latest client message clearly names an allowed service, coordinator/parser MUST allow that correction to override stale unsupported service from structured state.
- **FR-005: When service and phone constraints are satisfied, existing deterministic availability, confirmation, capacity and event creation behavior MUST remain unchanged.
- **FR-006**: Existing FIX-038, FIX-039, FIX-040, FIX-041 and FB-047 appointment regressions MUST remain green.

### Authorization and security

- **AUTH-001**: No authorization changes; existing owner-scoped calendar assignment and session token checks remain.
- **AUTH-002**: No new POST/UI state-changing actions.
- **AUTH-003**: Identity APIs unchanged.

### Data and models

- **Substances**: existing `ChatTemplate`, `ChatSession`, `ChatMessage`, `ChatSessionStructuredDataState`, `CalendarEvent`.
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

- **Logated events**: Existing appointment requested/booked/unavailable logs remain. New rejections may be logged only as sanitized reason codes such as unsupported service or missing required phone, without raw phone values.
- **Runtime service debug panel**: Not used.
- **User errors**: server-authored chat replies explain unsupported service or missing phone in generic language.
- **Developer/operational errors**: backend tests cover prompt constraint parser and coordinator gate behavior; no new secrets or excessive PII logging.

## Success criteria * (required)*

### Measurable results

- **SC-001**: FIX-042 UI regression passes and creates no calendar event for unsupported `tire change` followed by `July 3 at 1pm`.
- **SC-002**: Backend `FIX042|FIX041|FIX040|FIX039|FIX038|FB047` selected tests pass.
- **SC-003**: Supported service with required phone still books via existing coordinator flow.
- **SC-004**: No Database schema, `.env.example`, UI layout, or new dependency changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore` or project build fallback if Database tooling blocks solution build.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX042"|FIX041|FIX040|FIX039|FIX038|FB047"`.
- **UI checks**: `Portal.UiTests/FIX-042-calendar-template-booking-rules.cs`; no layout change.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_042_calendar_template_booking_rules` before production code change; record expected fail in quickstart.
- **Post-fix UI Verification for Bugfix**: same filter should pass after fix; record in quickstart.
- **Git branch/commit for bugfix**: branch `FIX-042-calendar-template-booking-rules`; expected commit `fix(FIX-042): calendar-template-booking-rules`.
- **Launching UI tests**: follow standard `/Chats` readiness, compose or local dotnet run fallback, and common `UiBrowserLauncher`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: no schema changes; verify no `Database/` diff.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- The owner wants prompt-defined service and phone rules enforced server-side when a calendar is attached because coordinator can bypass the provider.
- Prompt parsing is intentionally conservative and targets explicit scheduling constraints; arbitrary prompt policy interpretation remains LLM responsibility.
- Phone-like detection is a booking gate only and does not add a normalized phone field to the calendar schema in this bugfix.
