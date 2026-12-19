# Runtime action loop gate for calendar appointments

**Feature Branch**: `FIX-045-runtime-action-loop-gate`
**Created.**: 2026-06-24
**Status**: Completed
**Input description**: You need to make changes to fix the process, when localizing dates and parsing, focus on the US format.

## Purpose and boundaries

- **Purpose of the user script**: The ChatWebApp client must not see internal runtime messages from a model like `Requesting available slots...`.when the model actually asks the server to perform calendar action; after the server validation/follow-up, the client should receive onlygrounded user-facing response.
- **Outside the region**: Do not change Portal UI layout, owner prompt content, external calendar provider, schema, env/config, billing, reminders or Google Calendar integration.
- **User roles affected**: The end client of ChatWebApp; the owner of Portal, which diagnoses the session in the Debug Panel.
- **BRD compliance**: Supports reliable AI appointment booking flow from `docs/Product.Name-BRD.md`, where the server is the source of truth for calendar availability and writing.
- **backlog correspondence**: bugfix is associated with `FB-047`, `FB-048`, `FB-049` and `FB-053` in `docs/Feature-Backlog.md`; separate number `FIX-045`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-045`; source: owner-provided Session Debug Panel trace.
- **Git workflow**: Dedicated branch `FIX-045-runtime-action-loop-gate` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: MVP calendar booking; date parsing must use US-oriented interpretation for ambiguous numeric dates.

## Current defect

- **Observable behavior**: After confirming appointment details, the model first asks for `validate_appointment`, but because of the contractThe repair/follow-up goes to the `find_slots`; the visible message to the client becomes `Requesting available slots...`. Question `was it scheduled?` model againThe issuer is `find_slots`, and does not reply that the appointment is not yet booked.
- **Expected behaviour**: if the envelope contains `requested_server_action`, its `assistant_message` is considered internal and should not be stored asvisible reply. After server action follow-up model must return grounded text without new actionRuntime must use repair/block before visible persistence.
- **Reproducibility**: reproduced on owner-provided trace with runtime envelope repair and `preferred_date_time` payload.
- **Influence on the user/business**: The client receives misleading/internal status, may think that the record is assigned or verified indefinitely; appointment is not created.
- **Probable area of failure**: `ChatOrchestrationService` action follow-up handling, `ChatRuntimeEnvelopeParser` / `ChatRuntimeStateMapper` date-time mapping, `CalendarServerActionExecutor` action argument parsing.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-045-runtime-action-loop-gate.cs` captures the nearest user-visible Session Debug Panel diagnostic trace for an internal action message; backend regressions reproduce the behavior without a live LLM.

## UI, navigation and coordination

- **Pages affected**: existing Portal `ChatSessions/Details` only through diagnostic test; no UI implementation changes.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: no UI layout change; use existing Session Debug Panel diagnostic.
- **UILib reference examples**: Not applicable.
- **Component style**: existing ibox/Bootstrap/Font Awesome remains unchanged.
- **Portal UI Conventions**: Not applicable.

## User scenarios and verification

### User Story 1 - Internal calendar action text is not shown (Priority: P1)

Customer responds to appointment confirmation or asks whether scheduling happened. Runtime may ask the server for validation/booking, but internal action text is never shown as final assistant text.

**Why is this a priority?**: this is the misleading visible symptom in the owner trace.

**Independent verification**: backend orchestration test where a follow-up envelope improperly includes `requested_server_action`; runtime must request repair and persist only a grounded follow-up without internal text.

**Acceptance scenarios**:

1. **Dano.** runtime follow-up after a server action, ** when** model returns another `requested_server_action`, ** then** runtime treats it as invalid for visible reply and repairs/blocks before persisting.
2. **Dano.** repaired grounded envelope without action, ** when** stream completes, ** then** visible assistant message comes from repaired grounded text, not from internal action text.

### User history 2 - US-oriented preferred date/time parsing (Priority: P1)

The client or model may provide `preferred_date_time` as ISO or US-style date/time; server should map it into appointment ZZXPH2Z validation date and time before calendar checks.

**Why is this a priority?**: the trace shows `preferred_date_time` was ignored, causing `MissingRequiredAppointmentFields` and wrong follow-up behavior.

**Independent verification**: backend parser/executor tests for `2026-06-29T13:00:00`, `06/29/2026 1:00 PM` and action arguments.

**Acceptance scenarios**:

1. **Dano.** appointment state update with `preferred_date_time: "06/29/2026 1:00 PM"`, ** when** mapper applies state, **then** draft has `LocalDate=2026-06-29` and `LocalStartTime=13:00`.
2. **Dano.** `validate_appointment` action arguments with `preferred_date_time`, ** when** executor validates, **then** it uses that date/time instead of returning `MissingRequiredAppointmentFields`.

### Border cases

- `preferred_date_time` contains ISO `T` separator.
- ambiguous numeric date uses US month/day/year interpretation.
- follow-up model keeps requesting actions after server context.
- invalid selected slot IDs remain rejected and do not fall back to stale draft.

## Requirements

### Functional requirements

- **FR-001**: Runtime MUST NOT persist a visible assistant reply from an envelope containing `requested_server_action` during a server action follow-up.
- **FR-002**: Runtime MUST repair or fail safely when a follow-up envelope requests another server action instead of producing grounded text.
- **FR-003**: Runtime MUST parse `preferred_date_time` from appointment state and server action arguments into date/time using US-oriented date-time parsing, while also accepting existing ISO input.
- **FR-004**: Calendar executor MUST use parsed `preferred_date_time` for `find_slots`, `validate_appointment` and `book_appointment` when separate date/time fields are absent.
- **FR-005**: Existing slot-id security checks MUST remain unchanged.

### Authorization and security

- **AUTH-001**: No authorization changes.
- **AUTH-002**: No new POST or state-changing UI actions.
- **AUTH-003**: Identity APIs are not changed.

### Data and models

- **Substances**: existing `ChatSessionAppointmentDraft`, `ChatMessage`, runtime envelope models.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL through existing EF Core entities.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: existing runtime envelope rejected/repair debug entries should expose the follow-up action violation without secrets.
- **Runtime service debug panel**: existing persistent Session Debug Panel is used; no new storage or live SignalR behavior.
- **User errors**: repeated follow-up action should not produce internal text; if repair fails, existing safe failure path applies.
- **Developer/operational errors**: debug entries must make stage/failure reason visible.

## Criteria for success

### Measurable results

- **SC-001**: Backend regression proves follow-up `requested_server_action` is repaired before visible reply.
- **SC-002**: Backend regression proves `preferred_date_time` parses under US-oriented format and ISO.
- **SC-003**: UI diagnostic trace passes through existing Session Debug Panel without UI layout changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX045"|FB053"`.
- **UI checks**: `Portal.UiTests/FIX-045-runtime-action-loop-gate.cs` diagnostic trace only; no visual layout change.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_045_runtime_action_loop_gate` before production changes.
- **Post-fix UI Verification for Bugfix**: rerun the same UI diagnostic after fix.
- **Git branch/commit for bugfix**: current branch must be `FIX-045-runtime-action-loop-gate`; final commit message `fix(FIX-045): runtime action loop gate`.
- **Launching UI tests**: follow standard `/Chats` readiness and compose/local fallback flow.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: no schema changes; verify no `Database/` changes.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- `preferred_date_time` may arrive from owner-defined appointment JSON and from action arguments.
- US-oriented parsing means ambiguous numeric dates such as `06/29/2026` are month/day/year.
- A follow-up after server action is the model's chance to produce a visible grounded reply, not to initiate a second action in the same loop.
