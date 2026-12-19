# Data Model: FB-053 Single prompt orchestration

FB-053 reuses existing persisted entities and introduces runtime-only contract/action projections. No baseline Database project change is planned.

## Runtime Entity: MachineReadablePromptDeclarations

**Purpose**: deterministic server-parsed declarations extracted from documented machine-readable prompt/contract sections.

**Fields**:
- `ServiceWhitelist`: exact listed appointment service names accepted by server validation.
- `RequiredBookingFields`: ordered required appointment field keys, at minimum service, name/full_name, phone/phone_number, date, time or preferred_date_time.
- `StructuredBusinessFields`: owner-defined business field keys from `Extraction rules`.
- `FieldAliases`: deterministic mapping between owner keys and typed appointment draft properties.

**Validation**:
- `Dialog instructions` are not authoritative for hard server validation.
- Duplicate service names are normalized case-insensitively but original display text is preserved.
- Required fields with no safe mapping remain unresolved and block state-changing appointment actions.

## Runtime Entity: ChatRuntimeContext

**Purpose**: per-turn model context assembled by the server.

**Fields**:
- `OwnerPrompt`: full Portal-authored template prompt, including `Dialog instructions` and `Extraction rules`.
- `PlatformContract`: minimal rules for envelope shape, grounded claims and action requests.
- `TranscriptWindow`: recent sanitized transcript/messages used by the provider request.
- `StructuredState`: current business JSON state and deterministic missing fields.
- `AppointmentState`: current appointment draft/status and typed aliases.
- `CalendarContext`: calendar constraints, timezone, booking horizon, allowed days/hours, excluded dates, confirmation requirement and capacity rules.
- `AvailableSlots`: optional bounded list, present only after successful `find_slots`.
- `ServerValidationResult`: optional result from prior server action.

**Validation**:
- Concrete `AvailableSlots` must be absent before a successful `find_slots` action.
- Slot IDs and validation results are server generated and scoped to the session/action turn.
- Context summaries in logs must avoid raw PII-heavy values.

## Runtime Entity: ModelOrchestrationEnvelope

**Purpose**: parsed model response for a normal ChatWebApp turn.

**Fields**:
- `assistant_message`: user-facing text candidate.
- `state_update`: optional `UnifiedStateUpdate`.
- `requested_server_action`: optional `ServerActionRequest`.
- `completion_signal`: optional model readiness hint; never authoritative.
- `error_retry`: optional model-provided recoverability metadata; never authoritative.

**Validation**:
- Envelope must be valid JSON in the documented shape.
- No state/action/completion side effect is applied until envelope validation succeeds.
- If `requested_server_action` is present, `assistant_message` from that first envelope is internal and not shown to the client.
- Text that claims availability, booking, confirmation or completion without current server result is blocked, corrected or regenerated.

## Runtime Entity: UnifiedStateUpdate

**Purpose**: a single update for owner business JSON and typed appointment draft aliases.

**Fields**:
- `BusinessData`: owner-defined business fields from `Extraction rules`.
- `AppointmentDraft`: typed appointment fields such as service, local date, local start time, contact phone, client name, email and notes.
- `ExtraFields`: allowed extra appointment fields when active field definitions support them.
- `MissingFields`: model hint only; server recomputes deterministic missing fields.
- `ReadinessHint`: model hint only; server completion gates remain authoritative.

**Validation**:
- Empty, placeholder or example values are rejected for required fields.
- Field aliases must map deterministically before appointment action execution.
- Internal action envelopes may persist only server-validated non-terminal state before the action.
- Booking/completion/readiness state is persisted only after server validation/booking result confirms it.

## Runtime Entity: ServerActionRequest

**Purpose**: model request for server-owned deterministic work.

**Action types**:
- `find_slots`
- `validate_appointment`
- `book_appointment`

**Fields**:
- `ActionType`
- `ActionArguments`: normalized server-validated inputs such as service, date preference, time preference, selected slot ID or confirmation flag.
- `ClientReference`: optional model reference to prior assistant options, such as ordinal selection; resolved server-side.
- `IdempotencyKey`: optional server-created or server-derived key; client/model-provided values are untrusted.

**Validation**:
- ChatWebApp client cannot submit trusted action requests directly.
- `find_slots` must have enough constraints to search safely.
- `validate_appointment` and `book_appointment` must reference typed state and valid server-scoped slot IDs when concrete slots are used.
- All actions are owner/session/calendar scoped.

## Runtime Entity: ServerActionResult

**Purpose**: server result passed into the grounded follow-up model call.

**Fields**:
- `ActionType`
- `Status`: `succeeded`, `blocked`, `requires_confirmation`, `unavailable`, `invalid`, `duplicate`, `failed`.
- `ReasonCode`: safe deterministic reason such as `InvalidService`, `OutOfHorizon`, `SlotUnavailable`, `ConfirmationRequired`, `AlreadyBooked`.
- `AvailableSlots`: bounded `CalendarSlotContext` list for `find_slots`.
- `AppointmentSummary`: safe booking summary for confirmation/final response.
- `BookedEventId`: server ID for successful booking; may be logged/debugged as ID only.
- `RetryGuidance`: safe context for the next model-authored recovery question.

**Validation**:
- No event is created for invalid, unavailable, out-of-horizon or unconfirmed actions.
- Duplicate/retry booking returns an idempotent result and must not create a second event.
- Result passed to the model must avoid raw PII-heavy values unless they are necessary for user confirmation.

## Runtime Entity: CalendarSlotContext

**Purpose**: bounded slot option supplied to the model after `find_slots`.

**Fields**:
- `SlotId`: server-generated, turn/session scoped identifier.
- `LocalDate`
- `LocalStartTime`
- `LocalEndTime`
- `DisplayLabel`
- `TimeZoneId`
- `CalendarId`: server-side scoped ID, not trusted from client/model.
- `ExpiresOrIssuedAtUtc`: optional runtime freshness metadata.

**Validation**:
- Slot IDs cannot be invented by the model or client.
- Booking must revalidate current availability before creating an event.
- If a slot becomes stale, booking returns unavailable and no event is created.

## Runtime Entity: RuntimeEnvelopeRepairAttempt

**Purpose**: bounded recovery for malformed model envelopes.

**Fields**:
- `AttemptNumber`: maximum one repair attempt.
- `OriginalFailureReason`: safe parse/contract reason code.
- `RepairPromptContext`: strict contract and prior model output summary.
- `Succeeded`: true only when repaired envelope validates.

**Validation**:
- No partial state/action from the invalid envelope may be applied.
- If repair fails, only a safe platform failure response may be shown.
- Repair attempts are logged with reason codes, not raw PII-heavy content.

## Runtime Entity: CompletionGateSnapshot

**Purpose**: deterministic final completion decision after state/action processing.

**Fields**:
- `StructuredFlowComplete`
- `AppointmentFlowComplete`
- `ServerActionPending`
- `BookingConfirmed`
- `CanComplete`
- `BlockedReason`

**Validation**:
- Model completion hints are never sufficient alone.
- Appointment flow completes only after server-owned booking success/idempotent already-booked result.
- Mixed flow completes only after structured required fields and appointment booking are complete.

## Persisted Entity: ChatSessionStructuredDataState

**Existing fields used**:
- `BusinessDataJson`
- `MissingFieldsJson`
- `IsComplete`
- `Status`
- timestamps/failure fields

**FB-053 rule**:
- Updated from validated `UnifiedStateUpdate.BusinessData`.
- Server recomputes required/missing readiness using FB-052 field resolver behavior.
- No destructive backfill is required for existing sessions.

## Persisted Entity: ChatSessionAppointmentDraft

**Existing fields used**:
- service, date/time/contact/name/email/notes/extra fields
- status, missing fields, validation/booking metadata

**FB-053 rule**:
- Updated from validated typed aliases in `UnifiedStateUpdate.AppointmentDraft`.
- Draft status changes that imply booking/readiness wait for server validation/action result.
- Existing draft extractor can remain as fallback but is not required for normal happy path.

## Persisted Entity: CalendarEvent

**Existing role**:
- Server-owned final booking record.

**FB-053 rule**:
- Created only by server action execution after validation.
- Duplicate/idempotent retries must not create multiple events for the same session/booking.

## State Transitions

### Normal non-action turn

1. Build `ChatRuntimeContext` without concrete slots unless a prior action result supplies them.
2. Provider returns `ModelOrchestrationEnvelope`.
3. Runtime validates envelope and applies safe `UnifiedStateUpdate`.
4. Runtime streams/displays model-authored `assistant_message`.
5. Server completion gate evaluates deterministic readiness.

### Action turn

1. Provider returns envelope with `requested_server_action`.
2. Runtime validates envelope and applies only validated non-terminal state needed by the action.
3. Server executes or rejects `find_slots`, `validate_appointment` or `book_appointment`.
4. Runtime performs follow-up model call with `ServerActionResult`.
5. Only follow-up `assistant_message` is visible to the client.
6. Completion gate evaluates after server result and grounded response.

### Invalid envelope

1. Runtime rejects the envelope before state/action side effects.
2. Runtime attempts exactly one strict repair call.
3. If repair succeeds, processing continues from the repaired envelope.
4. If repair fails, user receives safe platform failure and session remains uncompleted.
