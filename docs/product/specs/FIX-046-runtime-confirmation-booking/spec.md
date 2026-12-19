# Feature specification: Runtime confirmation booking

**Feature Branch**: `FIX-046-runtime-confirmation-booking`
**Created.**: 2026-06-24
**Status**: Completed
**Input description**: "there's still a problem... just not just Yes but any semantic validation that should do... make a correction... clean up the remnants of the old approach... correct docs/sample_prompt.txt."

## Purpose and boundaries

- **Purpose of the user script**: After the server-validated appointment summary, the client can confirm the recording of a natural one.Runtime creates a calendar event without a repeat validation loop and without a temporary unavailable.
- **Outside the region**: Do not change Portal UI layout, calendar settings, schema, external calendar integrations, Google Calendar, reminders, payments or medical advice.
- **User roles affected**: The end client of ChatWebApp; the owner of Portal, which diagnoses the session through the Debug Panel.
- **BRD compliance**: Supports appointment booking flow from `docs/Product.Name-BRD.md`, where the server is the source of truth for accessibility and writing.
- **backlog correspondence**: associated with `FB-047`, `FB-048`, `FB-049`, `FB-051`, `FB-052`, `FB-053` in `docs/Feature-Backlog.md`; separate bugfix `FIX-046`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-046`, source report is owner-provided ChatWebApp transcript and Session Debug Panel trace.
- **Git workflow**: Dedicated branch `FIX-046-runtime-confirmation-booking` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: MVP appointment booking; date display/parsing remains US-oriented and server-authored where possible.

## Current defect

- **Observable behavior**: After selecting the available slot, the model displays a confirmation summary; the client responds`Yes`; runtime first calls `validate_appointment` again, receives `requires_confirmation`, then the model tries to call `book_appointment` in`RuntimeActionFollowUp`; FIX-045 gate blocks this as `UnexpectedFollowUpServerAction` and the client sees `The assistant is temporarily unavailable`.
- **Expected behaviour**: server validation result `requires_confirmation` retains durable waiting-confirmation state andserver-authorized confirmation prompt. Any semantic confirmation in the next client message launchesdeterministic booking with confirmation flag. No final confirmation summary and weekday labels.
- **Reproducibility**: reproduced in owner trace with `Dental Consultation`, `Next Monday 3pm`, fallback slot `9am`, final client approval `Yes`.
- **Influence on the user/business**: appointment flow is blocked in the final step; the client does not know if he has signed up.
- **Probable area of failure**: `ChatOrchestrationService` runtime path bypasses legacy `CalendarAppointmentCoordinator`; `CalendarServerActionExecutor.ValidateAppointment` does not set durable `AwaitingConfirmation`; runtime prompt allows model-authored confirmation summary; semantic confirmation is not converted to confirmed booking action.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-046-runtime-confirmation-booking.cs` captures nearest Session Debug Panel diagnostic trace for failed runtime confirmation booking.

## UI, navigation and coordination

- **Pages affected**: existing `ChatSessions/Details` only through diagnostic test; no UI layout implementation.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: no UI layout changes; use existing ChatWebApp/Session Debug Panel diagnostics.
- **UILib reference examples**: Not applicable.
- **Component style**: existing ibox/Bootstrap/Font Awesome remains unchanged.
- **Portal UI Conventions**: Not applicable.

## User scenarios and verification

### User history 1 - Semantic confirmation books appointment (Priority: P1)

After server-authorized confirmation prompt, the client responds with natural confirmation, and runtime creates an appointment.

**Why is this a priority?**: this is the final-step blocker in the reported booking flow.

**Independent verification**: backend runtime orchestration tests for `Yes`, `sounds good`, `go ahead`, `book it`, `correct` after `requires_confirmation`.

**Acceptance scenarios**:

1. **Dano.** calendar requires confirmation and draft is awaiting confirmation, ** when** client sends semantic approval, ** then** server books event and visible reply is grounded booking result.
2. **Dano.** client sends a non-confirming correction/negative response, then the event is not booked and conversation continues without false confirmation.

### User History 2 - Server-authored confirmation summary (Priority: P1)

Confirmation prompt and date/weekday labels come from server formatting, not from model invention.

**Why is this a priority?**: trace shows model hallucinated `Wednesday, June 29, 2026` even though `2026-06-29` is Monday.

**Independent verification**: backend and UI diagnostic verify server-authored confirmation contains `Monday, June 29, 2026` and runtime state `AwaitingConfirmation`.

**Acceptance scenarios**:

1. **Dano.** validation returns ZZXPH0Z, ** when** runtime prepares visible reply, **then** it uses server summary and does not ask model to compose final confirmation.

### Border cases

- soft confirmation words such as `ok`, `sounds good`, `looks good`, `go ahead`, `please book`, `schedule it`.
- negative/correction phrases such as `no`, `change it`, `not correct`, `cancel` must not book.
- repeated confirmation after duplicate booked event should return duplicate-safe message.
- no schema/env changes.

## Requirements

### Functional requirements

- **FR-001**: Runtime MUST create the booking deterministically when the latest client message semantically confirms a server-authored appointment confirmation prompt.
- **FR-002**: Runtime MUST treat `requires_confirmation` validation result as a durable awaiting-confirmation state before showing the confirmation prompt.
- **FR-003**: Runtime MUST use server-authored confirmation summary/date labels for the final confirmation prompt.
- **FR-004**: Runtime MUST NOT rely on model follow-up `book_appointment` after a validation follow-up to create confirmed bookings.
- **FR-005**: Runtime MUST reject negative/correction messages and must not book without semantic approval.
- **FR-006**: Remove or bypass unused legacy server-generated appointment text only where the runtime path has a replacement; do not regress non-runtime legacy tests.
- **FR-007**: `docs/sample_prompt.txt` MUST strengthen instructions around server-authored final confirmation and semantic approvals.

### Authorization and security

- **AUTH-001**: No authorization changes.
- **AUTH-002**: No new UI POST actions.
- **AUTH-003**: Identity APIs are not changed.

### Data and models

- **Substances**: existing `ChatSessionAppointmentDraft`, `CalendarEvent`, `ChatMessage`, runtime envelope models.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL through existing EF Core entities.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: update `docs/sample_prompt.txt`; no env/config changes.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: existing runtime server action requested/completed and debug entries should show confirmation booking path without secrets.
- **Runtime service debug panel**: existing persistent Session Debug Panel is used; no new storage.
- **User errors**: semantic confirmation should not produce generic temporary unavailable.
- **Developer/operational errors**: if deterministic confirmation booking fails, debug entries must expose server action status/reason code safely.

## Criteria for success

### Measurable results

- **SC-001**: Backend regression proves `Yes` and soft confirmations book after server-authored confirmation.
- **SC-002**: Backend regression proves negative/correction does not book.
- **SC-003**: UI diagnostic trace passes through existing Session Debug Panel.
- **SC-004**: `docs/sample_prompt.txt` contains owner-facing prompt guidance for the corrected confirmation behavior.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX046"|FIX045|FB053|FIX043"`.
- **UI checks**: `Portal.UiTests/FIX-046-runtime-confirmation-booking.cs` diagnostic trace only; no visual layout changes.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_046_runtime_confirmation_booking` before production changes.
- **Post-fix UI Verification for Bugfix**: rerun the same UI diagnostic after fix.
- **Git branch/commit for bugfix**: current branch must be `FIX-046-runtime-confirmation-booking`; final commit message `fix(FIX-046): runtime confirmation booking`.
- **Launching UI tests**: follow standard `/Chats` readiness and compose/local fallback flow.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: no schema changes; verify no `Database/` changes.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Semantic confirmation is accepted only in confirmation context created by the server, not as a generic standalone `yes` in earlier intake.
- Runtime path should keep model-authored conversational intake, but final confirmation and booking are deterministic.
- US-oriented date formatting is appropriate for `docs/sample_prompt.txt` and server-authored confirmation summaries.
