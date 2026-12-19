# Bugfix specification: FIX-076 Runtime autobook after validation

**Feature Branch**: `FIX-076-runtime-autobook-after-validation`  
**Created.**: 2026-07-23  
**Status**: Completed  
**Input description**: "Analyse why no appointment has been appointed" + "Make corrections to the fix process"

## Purpose and boundaries

- **Purpose of the user script**: when all appointment details are collected and the server validates an exact slot on a calendar that does not require confirmation, the runtime must create the calendar appointment immediately instead of stopping at validation.
- **Outside the region**: no Portal visual layout changes, no calendar settings UI changes, no prompt-template management changes, no Database schema changes, no external calendar integrations, no Google Calendar, no reminders and no frontend pipeline changes.
- **User roles affected**: The end client of ChatWebApp who is waiting for an appointment; the owner of Portal who checks the appointment in calendar and session Debug Panel.
- **BRD compliance**: supports `docs/Product.Name-BRD.md` appointment/intake MVP behavior where server/calendar validation is the source of truth and appointment records are available to the business owner.
- **backlog correspondence**: FB-053: Change request - single prompt orchestration for AI chat and appointment booking; separate bugfix `FIX-076`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-076`, status closed after post-fix verification, source is owner-provided Session Debug Panel trace from 2026-07-23.
- **Git workflow**: dedicated branch `FIX-076-runtime-autobook-after-validation` created before Bug Backlog/spec/tests/production-code changes; final commit is required on this branch.
- **MVP/US market/out-of-scope check**: in scope for MVP appointment booking; numeric dates remain US-oriented as already required by calendar prompts.

## Current defect

- **Observable behavior**: after the client provides exact `07/24/2026 13:00`, the runtime executes `validate_appointment`; the server result is `status=succeeded`, but `bookedEventId=null`. The visible reply is model-authored: `Your requested viewing has been processed. The system will now confirm the appointment.` No event appears in the calendar.
- **Expected behaviour**: for `RequireConfirmationBeforeAdd=false`, successful validation should immediately call deterministic `book_appointment`, create one `CalendarEvent` with `Source=AiChat`, set the draft to `Booked`, and persist a server-authored booked reply. For `RequireConfirmationBeforeAdd=true`, existing confirmation prompt and semantic confirmation booking remain unchanged.
- **Reproducibility**: reproducible from the owner trace with leasing prompt, calendar `Rentals viewing`, allowed time window 09:00-17:00, weekday Friday 2026-07-24 13:00 America/Los_Angeles and all required intake fields collected.
- **Influence on the user/business**: the client is told the request was processed, but the business calendar has no appointment; this can cause missed property viewings and false completion.
- **Probable area of failure**: `ChatOrchestrationService.CreateRuntimeModelAuthoredEventsAsync` follows `validate_appointment` with a model follow-up unless confirmation is required; `CalendarServerActionExecutor.ValidateAppointmentAsync` intentionally validates only and does not write `CalendarEvents`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-076-runtime-autobook-after-validation.cs`, filter `FullyQualifiedName~FIX_076_runtime_autobook_after_validation`, captures the Session Debug Panel diagnostic: successful validation, `bookedEventId=null`, model-authored reply selected and no booking-created server message.

## UI, navigation and coordination

- **Pages affected**: no production UI layout changes; diagnostic UI test uses existing `ChatSessions/Details` Debug Panel.
- **Shapes affected**: Nope.
- **Affected tables/lists**: existing calendar event list is affected by data outcome only; no view layout changes.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: server-side runtime fix only; user-visible booking text must be the existing server-authored booked message.
- **UILib reference examples**: Not applicable, no UI design change.
- **Component style**: existing ibox/Bootstrap/Font Awesome Debug Panel remains unchanged.
- **Portal UI Conventions**: Not applicable.

## User scenarios and verification

### User history 1 - Exact no-confirmation validation books appointment (Priority: P1)

Customer provides all mandatory appointment details and exact date/time for a calendar that does not require final confirmation.

**Why is this a priority?**: this is the reported blocker; the most direct appointment path silently fails to create a calendar event.

**Independent verification**: backend runtime test where the model emits `validate_appointment`, the server validates the slot, and runtime then books without another provider request.

**Acceptance scenarios**:

1. **Dano.** calendar confirmation is disabled and all appointment fields are known, ** when** model requests `validate_appointment`,Runtime creates exactly one AI calendar event and returns server-authored booked text.
2. **Dano.** validation successes, ** when** booking is attempted, **then** the appointment draft status becomes `Booked` and `BookedEventId` is set.

---

### Confirmation-required validation keeps confirmation flow (Priority: P1)

Calendar that requires confirmation, still stops at server-authored confirmation prompt until the client semantically approves.

**Why is this a priority?**: the fix must not regress `FIX-046` confirmation behavior.

**Independent verification**: existing `FIX046` and new focused regression confirm provider follow-up is not used for confirmation prompts and no event is created before approval.

**Acceptance scenarios**:

1. **Dano.** calendar confirmation is enabled, ** when** `validate_appointment` succeeds, ** then** runtime persists a server-authored confirmation prompt and creates no event yet.

---

### User Story 3 - Invalid/unavailable validation does not book (Priority: P2)

If server validation returns unavailable/invalid, runtime must not attempt booking.

**Why is this a priority?**: server-side availability/horizon/capacity rules remain source of truth.

**Independent verification**: existing action-loop and calendar action executor tests for unavailable/invalid validation remain green.

**Acceptance scenarios**:

1. **Dano.** validation result is unavailable or invalid, ** when ** runtime receives the result, ** then ** it does not create a calendar event and returns grounded guidance.

### Border cases

- Duplicate booking after validation should return duplicate/server-authored text and still keep only one event.
- `book_appointment` must use the same scoped calendar and owner as validation.
- Slot availability can change between validation and booking; booking service remains final source of truth.
- Model follow-up after successful no-confirmation validation must not be used for final user-visible booking text.
- No schema/env changes.

## Requirements

### Functional requirements

- **FR-001**: Runtime MUST auto-execute `book_appointment` after `validate_appointment` returns `succeeded` for a calendar that does not require confirmation.
- **FR-002**: Runtime MUST persist server-authored booked/duplicate/unavailable guidance after the auto-book action instead of a model-authored follow-up.
- **FR-003**: Runtime MUST keep `RequiresConfirmation` validation behavior unchanged: server-authored confirmation prompt, no event until semantic approval.
- **FR-004**: Runtime MUST NOT auto-book when validation returns invalid, unavailable, blocked or failed.
- **FR-005**: Runtime MUST keep duplicate and stale-capacity checks in `CalendarBookingService` as the final write gate.
- **FR-006**: Debug/observability MUST make the auto-book decision diagnosable without exposing internal IDs to the client.

### Authorization and security

- **AUTH-001**: No authorization changes; runtime uses existing session token, owner-scoped calendar setting and server-side calendar lookup.
- **AUTH-002**: No new UI POST actions.
- **AUTH-003**: Identity APIs are not changed.

### Data and models

- **Substances**: existing `ChatSessionAppointmentDraft`, `CalendarEvent`, `CalendarServerActionResult`, runtime envelope/debug models.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL through existing EF Core entities.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: no SQL users/logins/server principals/role memberships.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: reuse runtime server action requested/completed logs; add or reuse deterministic debug entry for validation-to-booking auto action.
- **Runtime service debug panel**: existing persistent Session Debug Panel is used; diagnostics must remain sanitized and not expose raw internal IDs to end client.
- **User errors**: user sees grounded booked/duplicate/unavailable server text; no false `processed` wording when no event was created.
- **Developer/operational errors**: Debug Panel should show validation action result and final booking action result/status.

## Criteria for success

### Measurable results

- **SC-001**: Focused backend regression proves no-confirmation `validate_appointment` creates exactly one AI calendar event and sets draft `Booked`.
- **SC-002**: Focused backend regression proves provider is not called for a validation follow-up in the no-confirmation success path.
- **SC-003**: Existing `FIX046` confirmation tests remain green.
- **SC-004**: Pre/post UI diagnostic evidence is recorded in `quickstart.md`.
- **SC-005**: `dotnet build Portal/Portal.csproj --no-restore` passes and no Database/env-template files are changed.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX076"|FIX046|FIX047|FIX045|FB053"`.
- **UI checks**: diagnostic only through `Portal.UiTests/FIX-076-runtime-autobook-after-validation.cs`; no visual layout change.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_076_runtime_autobook_after_validation` before production-code changes.
- **Post-fix UI Verification for Bugfix**: rerun the same diagnostic after the fix.
- **Git branch/commit for bugfix**: current branch must be `FIX-076-runtime-autobook-after-validation`; final commit message `fix(FIX-076): runtime autobook after validation`.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; if Portal is not running, use `docker compose -f Util/docker-compose.yml up --build -d`, wait for `/Chats`, run the UI test, and stop compose if started only for tests.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: no schema changes; verify no `Database/` files staged for FIX-076.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- The user's submitted date/time is exact when `local_date` and `local_start_time` are available in the runtime appointment state/action arguments.
- `CalendarBookingService.CreateAiEventAsync` remains the only method that writes AI-created calendar events.
- `validate_appointment succeeded` means the slot was available at validation time, but booking still rechecks availability/capacity.
