# Research: FB-053 Single prompt orchestration

## Decision: normal turns use one model-owned runtime envelope

**Rationale**: the current failure mode comes from splitting behavior and state across separate appointment/structured worker prompts, then sometimes bypassing the main model with server-authored business text. A single runtime envelope keeps the Portal-authored prompt visible to the model that writes the user-facing response and produces state/action data in the same semantic context.

The happy path model output must include:
- `assistant_message` for user-facing text.
- `state_update` for owner-defined business JSON and appointment draft aliases.
- optional `requested_server_action` for server-owned operations.

Separate structured/calendar extractor prompts may remain only as legacy fallback or migration support, and must not own user-facing behavior.

**Alternatives considered**:
- Keep existing extractors and only improve their prompts. Rejected because they still drop important dialog behavior and can disagree with the main prompt.
- Make the server generate all intake questions deterministically. Rejected because it violates owner-authored prompt style, one-question rules and domain-specific behavior.
- Add a new visual flow builder. Rejected as out of scope for MVP and not needed for the prompt-based direction.

## Decision: action-first loop before visible booking/availability replies

**Rationale**: when the model requests `find_slots`, `validate_appointment` or `book_appointment`, the first envelope is an internal orchestration step. The server must execute or reject the action first, then call the model again with `available_slots` or `server_validation_result`; only the grounded follow-up response can be shown to the client. This prevents a visible claim that availability/booking exists before server validation.

**Alternatives considered**:
- Show the first reply immediately, then reconcile later. Rejected because it can show unvalidated availability or false booking language.
- Infer server actions after showing the reply. Rejected because it hides action intent and makes tests/auditing less deterministic.

## Decision: machine-readable prompt declarations are authoritative for service whitelist and required booking fields

**Rationale**: `Dialog instructions` must remain behavioral guidance for tone/order/style. Server validation needs a deterministic source for exact listed services and required booking fields. Therefore the implementation and docs must define machine-readable prompt/contract sections that duplicate or declare those server-parsed facts, and backend validation must rely on those fields rather than incidental prose.

**Alternatives considered**:
- Parse exact service list from natural-language dialog prose. Rejected because prose can be ambiguous and brittle.
- Let the model enforce exact service names without server validation. Rejected because booking safety must be deterministic.
- Use only calendar/config service lists. Rejected for this feature because the owner prompt remains the supported MVP configuration surface.

## Decision: concrete slots are returned only after explicit `find_slots`

**Rationale**: injecting slots automatically on every appointment-enabled turn increases prompt size, staleness and accidental suggestions before the model has enough intent. `calendar_context` may include constraints earlier, but concrete `available_slots` with slot IDs are server action results. The model must explicitly request `find_slots`, then the server validates constraints and returns a bounded turn-scoped set.

**Alternatives considered**:
- Include slots on every calendar-enabled turn. Rejected because greetings and vague turns should not carry stale/broad availability.
- Include slots whenever the server thinks they may be useful. Rejected by clarification; it blurs action boundaries and makes tests less deterministic.

## Decision: only validated non-terminal state can be applied before server action

**Rationale**: server actions need trusted input such as service/date/name/phone collected in the same model envelope. The runtime may apply validated non-terminal `state_update` needed for the action before executing it. Booking status, completion/readiness state and any user-visible claim are persisted only after the server result confirms them.

**Alternatives considered**:
- Persist no state until the final follow-up model response. Rejected because action execution would need to duplicate parsing or run with stale input.
- Persist the full state update immediately. Rejected because completion/booking-style fields could become true before validation.

## Decision: invalid envelope gets exactly one repair retry

**Rationale**: a malformed envelope should not mutate state or execute actions, but one bounded repair/follow-up prompt can recover UX from provider formatting errors. The retry must be logged, must include the strict contract, and must not apply partial state from the invalid response. If repair fails, the user may receive only a safe platform failure message.

**Alternatives considered**:
- Fail immediately. Rejected because transient formatting failures are recoverable and would degrade normal chats.
- Best-effort parse partial fields. Rejected because it can apply unvalidated actions/state and make failures hard to audit.

## Decision: baseline persistence reuses existing records

**Rationale**: the feature changes runtime orchestration semantics, not durable business schema. Existing `ChatSessionStructuredDataState`, `ChatSessionAppointmentDraft`, `CalendarEvent`, `ChatSessionAiRun` and debug log entries can represent state, booking result and diagnostics. Turn-scoped slot IDs can be generated and resolved within current server context/action loop; if implementation discovers durable correlation is required, spec/plan must be updated before Database work.

**Alternatives considered**:
- Add new tables for runtime actions/slot offers now. Rejected for baseline because it expands Database scope without proven need.
- Store machine-readable contract in database. Rejected because the MVP surface is still prompt text plus code-defined contract/docs.

## Decision: observability uses Serilog plus existing persisted chat debug entries

**Rationale**: the implementation needs sanitized diagnostics for prompt context size, envelope parse/retry/reject, state keys, slot IDs/counts, action names and validation reason codes. Existing Serilog and FB-049 Chat Session Debug Panel records are enough. A new runtime-only footer service debug panel is not required.

**Alternatives considered**:
- Add a new debug UI/panel. Rejected as out of scope and unnecessary.
- Log raw envelopes/transcripts for easier debugging. Rejected because prompts can contain PII, health details, phone numbers and secrets.
