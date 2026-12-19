# Data Model: FB-052 Prompt-derived flow gate

FB-052 uses existing persisted entities and introduces runtime-only projections. No baseline Database project change is planned.

## Runtime Entity: PromptFlowPlan

**Purpose**: per-turn plan derived from chat template prompt, active calendar assignment and transcript.

**Fields**:
- `StructuredFlowEnabled`: true when `### Extraction rules ###` contains at least one prompt-derived required structured field.
- `RequiredStructuredFields`: ordered list of `StructuredFieldRequirement`.
- `AppointmentFlowEnabled`: true when active calendar assignment exists and booking intent exists in prompt/template or user transcript.
- `AppointmentIntentSource`: `PromptTemplate`, `UserTranscript`, `Both` or `None`.
- `HasActiveCalendarAssignment`: server-side calendar assignment status.

**Validation**:
- Required structured fields must come only from `Extraction rules`.
- Field keys are case-insensitive for comparison but preserve original key casing for persistence/display.
- Empty/duplicate field keys are ignored after normalization.

## Runtime Entity: StructuredFieldRequirement

**Purpose**: generic required field derived from prompt text.

**Fields**:
- `FieldKey`: canonical key used in `BusinessDataJson` and `MissingFieldsJson`.
- `DisplayLabel`: user-safe label derived from prompt label or field key.
- `Order`: stable order from prompt/list/JSON; fallback deterministic order.
- `SourceSnippetKind`: list, JSON property, required phrase, booking precondition phrase.

**Validation**:
- No field-specific branching such as `age`, `weight` or `height`.
- Output-shape-only fields are not required unless nearby wording marks them required.
- Explicit optional/context/notes markers remove the field from blocking requirements.

## Runtime Entity: StructuredDataProgress

**Purpose**: deterministic readiness snapshot after provider extraction and merge.

**Persisted surface**:
- `ChatSessionStructuredDataState.BusinessDataJson`
- `ChatSessionStructuredDataState.MissingFieldsJson`
- `ChatSessionStructuredDataState.IsComplete`
- `ChatSessionStructuredDataState.Status`

**Computed fields**:
- `PresentRequiredFields`
- `MissingRequiredFields`
- `NextMissingField`
- `ProviderReadinessOverridden`
- `ProviderMissingFieldsBeforeOverride`

**State transitions**:
- No extraction rules or no required fields: structured blocking flow disabled; optional extraction may still update `BusinessDataJson`.
- Required fields exist and any required value is absent: `Status=Completed` may still mean extraction call succeeded, but `IsComplete=false` and `MissingFieldsJson` contains deterministic missing required field keys.
- All required values present: `IsComplete=true`, `MissingFieldsJson=[]`.
- Provider/parse failure: existing failure handling remains; mixed-flow booking cannot proceed as complete if required fields cannot be verified.

## Runtime Entity: AppointmentFlowSignal

**Purpose**: determine whether calendar mechanics participate in completion.

**Inputs**:
- Active `ChatTemplateCalendarSetting` with active `Calendar`.
- Prompt/template booking intent.
- User transcript explicit appointment request.
- Existing `ChatSessionAppointmentDraft`.

**Validation**:
- Active calendar assignment is mandatory.
- Prompt/template booking intent or explicit user appointment request is mandatory.
- Client cannot set this flag directly.

## Persisted Entity: ChatSessionStructuredDataState

**Existing fields used**:
- `BusinessDataJson`: merged business facts and optional scaffold/null keys if implementation uses scaffolding.
- `MissingFieldsJson`: deterministic missing required field keys after FB-052 override.
- `IsComplete`: deterministic readiness for required structured fields.
- `Status`, timestamps and failure fields: existing extraction lifecycle.

**No planned schema changes**:
- Prompt-derived field definitions are recomputed from the current template prompt per turn.
- Existing sessions do not need backfill.

## Persisted Entity: ChatSessionAppointmentDraft

**Existing role**:
- Appointment service/date/time/contact and status remain the source of truth for calendar booking.
- `Booked` remains the only appointment success state for completion.

**FB-052 rule**:
- Do not copy structured business fields into appointment draft.
- Do not use structured state as event creation source of truth.

## Runtime Entity: FlowCompletionSnapshot

**Purpose**: composite result used by `CompletionDetectionService`.

**Fields**:
- `StructuredFlowEnabled`
- `StructuredFlowComplete`
- `AppointmentFlowEnabled`
- `AppointmentFlowComplete`
- `CanComplete`
- `CompletionReason`
- `BlockedReason`

**Completion reasons**:
- `SimpleStructuredDataComplete`
- `AppointmentBookedComplete`
- `StructuredDataAndAppointmentComplete`

**Blocked reasons**:
- `NoSupportedFlowEnabled`
- `WaitingForStructuredData`
- `WaitingForAppointmentBooking`
- `WaitingForStructuredDataAndAppointmentBooking`
