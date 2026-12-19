# Feature specification: Runtime appointment action routing

**Feature Branch**: `FIX-047-runtime-appointment-action-routing`
**Created.**: 2026-06-24
**Status**: Completed
**Input description**: Which fix would be best to support both scenarios when the user has given the exact date andWhen and when did he ask what slots were available? Implement this option by fixing the process and adjust the prompt to docs.

## Purpose and boundaries

- **Purpose of the user script**: appointment runtime must deterministically distinguish between exact date/time booking and openavailability lookup so that the exact query reaches validation/confirmation, and the question of available slots shows the list of optionsUnbounded model action chain.
- **Outside the region**: Do not change Portal UI layout, calendar settings UI, schema, external calendar integrations, Google Calendar, reminders, payments or medical advice behavior.
- **User roles affected**: The end client of ChatWebApp; the owner of Portal, who watches the Session Debug Panel.
- **BRD compliance**: Supports appointment booking flow from `docs/Product.Name-BRD.md`, where server/calendar validation is the source of truth.
- **backlog correspondence**: associated with `FB-047`, `FB-048`, `FB-049`, `FB-052`, `FB-053` in `docs/Feature-Backlog.md`; separate bugfix `FIX-047`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-047`, source report is owner-provided ChatWebApp transcript and Session Debug Panel trace.
- **Git workflow**: Dedicated branch `FIX-047-runtime-appointment-action-routing` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: MVP appointment booking; exact date parsing remains US-oriented when client writes numeric dates.

## Current defect

- **Observable behavior**: after client sends exact `06/25/2026 1pm`, model emits `find_slots`; server finds `slot_05` for `Thursday, June 25 at 13:00`; follow-up model emits `validate_appointment`; FIX-045 follow-up gate rejects it as `UnexpectedFollowUpServerAction`; client sees temporary unavailable and appointment is not scheduled.
- **Expected behaviour**: exact date+time with required appointment fields routes to server validation directly, regardless of model choosing `find_slots`; open availability questions route to slot lookup and ask the client to choose a slot; offered slot selection routes to validation.
- **Reproducibility**: reproducible in owner trace with Dental Consultation, collected name/phone/age/weight/height, and exact date/time `06/25/2026 1pm`.
- **Influence on the user/business**: final booking flow is blocked even though the requested slot is available; users cannot complete appointments.
- **Probable area of failure**: `ChatOrchestrationService` accepts model action choice before applying deterministic appointment action policy; `RuntimeActionFollowUp` forbids chained server actions; prompt contract still suggests the model can choose multiple server actions without routing guidance.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-047-runtime-appointment-action-routing.cs` captures the Session Debug Panel diagnostic trace for exact-time `find_slots -> validate_appointment` failure.

## UI, navigation and coordination

- **Pages affected**: existing `ChatSessions/Details` through diagnostic UI test only.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: no UI layout changes; use existing ChatWebApp/session runtime behavior and existing Debug Panel diagnostics.
- **UILib reference examples**: Not applicable.
- **Component style**: existing ibox/Bootstrap/Font Awesome remains unchanged.
- **Portal UI Conventions**: Not applicable.

## User scenarios and verification

### User history 1 - Exact date/time validates appointment (Priority: P1)

The client gives a specific date and time, and runtime runs server validation/confirmation instead of showing the list of available slots or the action loop drop.

**Why is this a priority?**: this is the reported blocker and the most direct booking path.

**Independent verification**: backend runtime test where model returns `find_slots` for exact date/time; runtime coerces/routes to `validate_appointment` and returns server-authored confirmation when confirmation is required.

**Acceptance scenarios**:

1. **Dano.** all required appointment fields and exact local date/time are known, ** when** model emits `find_slots`, ** then** runtime executes `validate_appointment`.
2. **Dano.** calendar requires confirmation, ** when** exact slot validates successfully, **then** client receives server-authored confirmation prompt and draft becomes `AwaitingConfirmation`.

---

### User history 2 - Availability questions show slots only (Priority: P1)

The client asks which slots are available and runtime performs a slot lookup without selecting or validating one slot on behalf of the client.

**Why is this a priority?**: supporting open availability questions must not regress while exact booking is fixed.

**Independent verification**: backend runtime test where user asks for available times, model emits `find_slots`, follow-up replies with available slots and no extra server action.

**Acceptance scenarios**:

1. **Dano.** client asks for openings without exact time, ** when** model emits `find_slots`, **then** visible reply lists server-supplied options and asks the client to choose.
2. **Dano.** Model attempts to validate after an availability-only lookup, ** when** no exact user selection exists, ** then** runtime ZZXPH0Z and does not book.

---

### User history 3 - Offered slot selection validates (Priority: P2)

After the list of available slots, the client selects one of the offered options, and runtime validates that specific slot.

**Why is this a priority?**: availability flow must continue naturally after the client chooses a listed slot.

**Independent verification**: backend test with persisted/offered slot and client reply `1pm` or `slot_05`; runtime executes validation for the selected slot.

**Acceptance scenarios**:

1. **Dano.** previous turn offered slots and client selects one, ** when** model emits `find_slots` or selected slot state, ** then** runtime validates selected date/time instead of doing another generic lookup.

### Border cases

- Exact time can arrive through `preferred_date_time`, `local_date` + `local_start_time`, or selected offered slot id.
- Time-only text without a known date must not invent a date.
- Availability phrases such as "what times are available tomorrow" must not auto-select a slot.
- Follow-up server actions remain bounded; no unlimited action chains.
- No schema/env changes.

## Requirements

### Functional requirements

- **FR-001**: Runtime MUST route exact date+time appointment requests to `validate_appointment` when required appointment fields are known, even if the model requested `find_slots`.
- **FR-002**: Runtime MUST route open availability/list questions to `find_slots` and must not validate or book a slot until the client selects one.
- **FR-003**: Runtime MUST route a client-selected server-offered slot to `validate_appointment`.
- **FR-004**: Runtime MUST keep semantic confirmation booking from `FIX-046`: server-authored confirmation + semantic approval books without a new LLM request.
- **FR-005**: Runtime MUST keep `RuntimeActionFollowUp` guard against model-requested chained actions; routing decisions happen before or around server action execution, not by letting the model chain actions freely.
- **FR-006**: Runtime prompt contract and `docs/sample_prompt.txt` MUST explain the deterministic action policy: exact date/time validates, availability questions find slots, user-selected slots validate, final confirmation books deterministically.
- **FR-007**: User-visible errors MUST not expose internal action names or raw diagnostics.

### Authorization and security

- **AUTH-001**: No authorization changes.
- **AUTH-002**: No new UI POST actions.
- **AUTH-003**: Identity APIs are not changed.

### Data and models

- **Substances**: existing `ChatSessionAppointmentDraft`, `CalendarServerActionResult`, runtime envelope models and debug entries.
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

- **Logated events**: existing runtime server action requested/completed and debug entries should expose routed/coerced action safely.
- **Runtime service debug panel**: existing persistent Session Debug Panel is used; no new storage.
- **User errors**: exact-time scheduling should not produce generic temporary unavailable.
- **Developer/operational errors**: action routing decision should be diagnosable without secrets and without excessive PII.

## Criteria for success

### Measurable results

- **SC-001**: Backend regression proves exact date/time + model `find_slots` results in validation/confirmation, not `UnexpectedFollowUpServerAction`.
- **SC-002**: Backend regression proves availability question still returns server-supplied options without booking.
- **SC-003**: Backend regression proves offered slot selection validates the selected slot.
- **SC-004**: UI diagnostic trace is present and post-fix UI test passes.
- **SC-005**: `docs/sample_prompt.txt` contains owner-facing prompt guidance for the corrected action policy.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX047"|FIX046|FIX045|FB053"`.
- **UI checks**: `Portal.UiTests/FIX-047-runtime-appointment-action-routing.cs` diagnostic trace only; no visual layout changes.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_047_runtime_appointment_action_routing` before production changes.
- **Post-fix UI Verification for Bugfix**: rerun the same UI diagnostic after fix.
- **Git branch/commit for bugfix**: current branch must be `FIX-047-runtime-appointment-action-routing`; final commit message `fix(FIX-047): runtime appointment action routing`.
- **Launching UI tests**: follow standard `/Chats` readiness and compose/local fallback flow.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: no schema changes; verify no `Database/` changes.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Exact date/time should be routed server-side because the client has already selected a requested appointment time.
- Availability questions are intentionally non-committal and should not let the model pick a slot for the client.
- US-oriented numeric date parsing remains the runtime default for appointment inputs.
