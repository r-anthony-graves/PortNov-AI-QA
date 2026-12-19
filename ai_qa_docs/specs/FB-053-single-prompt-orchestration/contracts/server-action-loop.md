# Contract: Server action loop for FB-053

This contract defines the internal action-first loop used by `ChatOrchestrationService` and calendar services.

## Actors

- **Model**: writes user-facing text and proposes state/action in a JSON envelope.
- **Chat runtime**: parses, validates, repairs and routes envelopes.
- **Server action executor**: performs deterministic `find_slots`, `validate_appointment` and `book_appointment`.
- **Calendar services**: existing availability and booking authority.
- **Completion gate**: deterministic server-side readiness/completion decision.

## Main loop

### No action requested

1. Runtime builds `ChatRuntimeContext`.
2. Model returns a valid envelope without `requested_server_action`.
3. Runtime validates and applies `state_update`.
4. Runtime displays/streams `assistant_message`.
5. Completion gate evaluates deterministic state.

### Action requested

1. Runtime builds `ChatRuntimeContext`.
2. Model returns a valid envelope with `requested_server_action`.
3. Runtime validates the envelope.
4. Runtime applies only validated non-terminal `state_update` needed as action input.
5. Runtime executes or rejects the action.
6. Runtime builds follow-up context with `server_validation_result` or `available_slots`.
7. Model returns grounded follow-up envelope.
8. Runtime validates follow-up envelope and displays/streams only its `assistant_message`.
9. Completion gate evaluates deterministic state/result.

## `find_slots`

**Input**:
- session-scoped calendar assignment
- service if required by prompt/appointment rules
- date/day/time preference sufficient to search
- current calendar constraints

**Output**:
- `available_slots` with stable turn-scoped `slot_id`
- empty list plus safe reason/retry context when no slots match

**Rules**:
- `available_slots` must not be included before this action succeeds.
- Slot list must be bounded.
- Slot IDs are server generated and scoped to the current session/action context.

## `validate_appointment`

**Input**:
- validated typed appointment state
- selected slot ID or date/time
- machine-readable service whitelist
- calendar constraints

**Output**:
- `server_validation_result` with status/reason code
- confirmation summary if confirmation is required

**Rules**:
- Invalid service, missing required fields, out-of-horizon dates, excluded dates, disallowed weekdays/hours and unavailable slots are blocked.
- No `CalendarEvent` is created by validation.
- Model receives the result for a grounded follow-up response.

## `book_appointment`

**Input**:
- validated typed appointment state
- selected slot ID or date/time
- explicit confirmation when required
- idempotency/session context

**Output**:
- `server_validation_result` with `succeeded`, `duplicate`, `requires_confirmation`, `unavailable`, `invalid` or `failed`
- booked event ID only on successful/idempotent booking result

**Rules**:
- Availability is revalidated immediately before event creation.
- Event creation is server-owned and idempotent.
- Duplicate retries do not create a second event.
- User-visible booking confirmation is model-authored only after server result.

## Envelope repair

**Input**:
- invalid raw provider response summary
- strict prompt/runtime contract
- original runtime context

**Rules**:
- Retry exactly once.
- Apply no state/action from invalid response.
- If repair succeeds, continue normal loop.
- If repair fails, emit safe platform failure and keep session uncompleted.

## Logging and debug

Log/debug allowed data:
- envelope parsed/rejected/repaired reason codes
- state field keys and counts
- action names
- slot IDs/counts
- validation status/reason code
- booked event ID
- completion blocked/completed reason

Log/debug forbidden data:
- raw phone numbers, emails, names and health details unless already required for a user-visible confirmation
- full transcript dumps
- provider credentials/secrets
- raw unbounded provider prompts/responses
