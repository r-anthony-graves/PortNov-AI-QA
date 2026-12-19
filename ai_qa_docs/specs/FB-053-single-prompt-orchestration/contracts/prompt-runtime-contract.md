# Contract: Prompt/runtime envelope for FB-053

This design contract describes the model-facing and server-parsed runtime contract. The implementation must also publish the canonical project document at `docs/Chat-Runtime-Prompt-Contract.md`.

## Prompt parts

### Owner-authored behavioral prompt

Includes Portal template sections such as:
- `### Dialog instructions ###`
- domain role/style/order guidance
- natural-language service guidance
- conversational constraints such as one concise question at a time

Server behavior:
- Pass this prompt to the model that writes user-facing replies.
- Treat it as behavioral guidance, not as the only server validation source.
- Do not parse incidental prose for hard booking state unless the same fact is declared in a documented machine-readable section.

### Owner-authored extraction rules

Includes Portal template sections such as:
- `### Extraction rules ###`
- owner business JSON fields
- machine-readable required structured fields where present

Server behavior:
- Preserve owner field keys in structured state.
- Use documented machine-readable fields for deterministic required-field and service whitelist validation.
- Maintain deterministic aliases to typed appointment fields.

### Platform contract

Injected by the server in the model request. It must require:
- one parseable envelope
- model-authored `assistant_message`
- `state_update` for structured/appointment fields
- optional `requested_server_action`
- no claims of availability, booking, confirmation or completion without current server context/result
- exact action names and expected result handling
- repair behavior when prior response violated the contract

## Model response envelope

The model must return exactly one JSON object in this conceptual shape:

```json
{
  "assistant_message": "User-facing text, or an internal draft when requested_server_action is present.",
  "state_update": {
    "business_data": {
      "full_name": "Jane Doe",
      "phone_number": "+15550101010"
    },
    "appointment": {
      "service": "Dental Cleaning",
      "local_date": "2026-07-10",
      "local_start_time": "14:00",
      "client_name": "Jane Doe",
      "contact_phone": "+15550101010",
      "notes": "Prefers afternoon."
    },
    "missing_fields": ["preferred_date_time"],
    "readiness_hint": false
  },
  "requested_server_action": null,
  "completion_signal": false,
  "error_retry": null
}
```

Implementation can choose exact C# DTO names, but tests and `docs/Chat-Runtime-Prompt-Contract.md` must name every server-parsed field.

## `requested_server_action`

Allowed action names:
- `find_slots`
- `validate_appointment`
- `book_appointment`

Conceptual shape:

```json
{
  "action": "find_slots",
  "arguments": {
    "service": "Dental Cleaning",
    "date_preference": "2026-07-10",
    "time_preference": "afternoon"
  }
}
```

Rules:
- If present, the first envelope is internal orchestration output.
- The first envelope's `assistant_message` is not displayed to the client.
- Server executes or rejects the action and calls the model again with action result context.

## Calendar context

Always allowed when calendar flow is active:

```json
{
  "calendar_context": {
    "time_zone": "America/Los_Angeles",
    "booking_horizon_days": 30,
    "allowed_weekdays": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
    "requires_confirmation": true,
    "capacity_rule": "one appointment per slot"
  }
}
```

Concrete slots are allowed only after successful `find_slots`:

```json
{
  "available_slots": [
    {
      "slot_id": "slot_01",
      "local_date": "2026-07-10",
      "local_start_time": "14:00",
      "local_end_time": "14:30",
      "display_label": "Friday, July 10 at 2:00 PM",
      "time_zone": "America/Los_Angeles"
    }
  ]
}
```

Rules:
- The model may suggest only server-supplied slots when naming concrete times.
- Slot IDs are turn/session scoped and cannot be invented.
- Booking revalidates availability before event creation.

## Server validation result

Conceptual shape passed to the follow-up model call:

```json
{
  "server_validation_result": {
    "action": "book_appointment",
    "status": "requires_confirmation",
    "reason_code": "ConfirmationRequired",
    "appointment_summary": {
      "service": "Dental Cleaning",
      "date": "2026-07-10",
      "time": "14:00",
      "time_zone": "America/Los_Angeles"
    },
    "retry_guidance": null
  }
}
```

Allowed status values:
- `succeeded`
- `blocked`
- `requires_confirmation`
- `unavailable`
- `invalid`
- `duplicate`
- `failed`

## Safe examples required in project docs

`docs/Chat-Runtime-Prompt-Contract.md` must include examples for:
- greeting with no server action
- missing field collection
- `find_slots` request and slot suggestion
- selected slot validation
- confirmation-required booking
- unavailable-slot recovery

Examples must avoid secrets and PII-heavy real values.

## Test obligations

Backend/prompt tests must assert:
- full Portal prompt reaches the model that writes `assistant_message`
- happy path does not require `StructuredDataCollectionPromptBuilder` or `AppointmentDraftPromptBuilder` to write user-facing behavior
- invalid envelopes are retried once and not partially applied
- exact service whitelist/required fields are parsed only from documented machine-readable sections
- concrete `available_slots` are absent before `find_slots`
- model is instructed not to claim booking/availability without server result
