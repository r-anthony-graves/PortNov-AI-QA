# Contract: Runtime flow gate for FB-052

This is an internal service contract for implementation tasks. Names are proposed and can be adjusted to match local conventions.

## StructuredRequiredFieldResolver

**Input**:
- `ChatPromptSections sections`

**Output**:
- Ordered `IReadOnlyList<StructuredFieldRequirement>`

**Rules**:
- Read only `sections.ExtractionRules`.
- Ignore `sections.DialogInstructions` for blocking fields.
- Detect explicit required/collect/pre-booking wording around arbitrary field keys.
- Treat output-shape-only fields as optional.
- Normalize duplicates case-insensitively while preserving display casing.
- Return empty list when no blocking structured fields can be derived.

## PromptFlowGateService.BuildPlanAsync

**Input**:
- `ChatSession session`
- optional latest `ChatMessage clientMessage`
- cancellation token

**Output**:
- `PromptFlowPlan`

**Rules**:
- `StructuredFlowEnabled=true` when required structured fields are non-empty.
- `AppointmentFlowEnabled=true` only when there is an active calendar assignment plus prompt/template booking intent or explicit user appointment request in transcript.
- The service must not depend on client-supplied flags.
- Debug/log output must use sanitized field keys/counts and reason codes.

## StructuredDataProgress evaluation

**Input**:
- `PromptFlowPlan.RequiredStructuredFields`
- merged `BusinessDataJson`
- provider `missingFields`
- provider `isComplete`

**Output/update**:
- deterministic `MissingFieldsJson`
- deterministic `IsComplete`
- optional next missing field for prompts

**Rules**:
- A required field is present only when the corresponding JSON value is non-null, non-empty and not a placeholder/example.
- Deterministic missing fields override provider `missingFields`.
- Deterministic completeness overrides provider `isComplete`.
- Missing field order follows `RequiredStructuredFields`.

## Calendar gate before server-authored final progress

**Input**:
- `PromptFlowPlan`
- deterministic `StructuredDataProgress`
- current appointment draft/coordinator decision point

**Behavior**:
- If appointment draft lacks required appointment basics, existing calendar missing-field behavior may run.
- If appointment draft is otherwise ready for final validation/confirmation/booking and structured required fields are missing, do not create a calendar event and do not ask final confirmation.
- Persist/send a server-authored message asking exactly one missing structured field.
- Keep `CalendarEvent` absent and keep session open.

## CompletionDetectionService

**Input**:
- `PromptFlowPlan`
- `ChatSessionStructuredDataState`
- `ChatSessionAppointmentDraft`

**Rules**:
- Structured-only completes after deterministic structured readiness.
- Appointment-only completes after `AppointmentDraft.Status == Booked`.
- Mixed completes only after both are complete.
- A pre-existing booked draft with missing structured fields keeps the session open and returns a structured blocked reason.
- Completion side effects remain idempotent.

## Failure handling

**Rules**:
- If required field resolution fails, log sanitized warning and prefer not to falsely complete.
- If structured extraction fails while required fields are active, do not allow mixed final booking as complete for that turn.
- If calendar coordinator fails, existing safe fallback behavior remains.
- Bot paused bypasses draft, structured, coordinator and completion gate for that turn.
