# Contract: Prompt guidance for FB-052

This contract describes model-facing prompt obligations. The server-side flow gate remains authoritative even when provider output conflicts with this guidance.

## Structured extraction prompt

Applies to `StructuredDataCollectionPromptBuilder`.

Required behavior:
- Identify required structured fields from the server-provided extraction rules and preserve their generic field keys exactly.
- Return exactly one JSON envelope with `businessData`, `missingFields`, `nextQuestion`, `isComplete`.
- Keep required fields in `missingFields` until a non-empty value exists in `businessData`.
- Set `isComplete=false` whenever any required field remains missing.
- Do not mark output-shape-only fields as required unless the extraction rules explicitly say they are required, mandatory, must be collected/provided, or are a precondition before scheduling/booking.
- Do not erase previously collected values when the latest user reply omits a field.
- Do not rely on specific examples such as `age`, `weight` or `height`.

Example instruction fragment to implement:

```text
Required structured fields are derived from the extraction rules, not from dialog style text.
If required fields are supplied by the server, every required field must either have a real non-empty value in businessData or appear in missingFields.
Never return isComplete=true while any required field is missing.
```

## Dialog prompt

Applies to `ChatPromptBuilder`.

Required behavior:
- Use current structured collection state to avoid asking again for captured facts.
- If the server says required structured fields are missing, ask for exactly one next missing field and do not move to final appointment confirmation/booking language.
- Keep appointment validation server-owned; do not claim availability, confirmation or booking unless the server produced that result.
- If no required structured fields are missing, continue normal appointment or structured-only dialog.

Example instruction fragment to implement:

```text
When Current structured collection state lists missing required fields, ask only for the first missing required field in a concise user-safe way.
Do not ask final appointment confirmation and do not say an appointment is booked until the server calendar coordinator supplies that message.
```

## Calendar/server-authored prompt wording

Applies to structured gate blocks before `CalendarAppointmentCoordinator` final confirmation/booking.

Required behavior:
- When required structured fields are missing and appointment draft is otherwise ready for final progress, return a server-authored recoverable message for exactly one missing structured field.
- Use a user-safe display label. If none exists, convert key names such as `policy_number` to readable text such as `policy number`.
- Do not mention internal JSON, field ids, prompt sections, provider errors or debug details to the client.

Example message shape:

```text
Could you please provide {displayLabel} before I schedule this appointment?
```

## Test obligations

Prompt-focused tests must assert:
- Required structured fields are described generically.
- `Extraction rules` are named as the source for required structured fields.
- The prompt says one missing field per turn.
- Appointment final confirmation/booking remains server-owned.
- The generated prompt does not contain hardcoded reliance on `age`, `weight` or `height`.
