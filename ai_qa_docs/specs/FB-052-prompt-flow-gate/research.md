# Research: FB-052 Prompt-derived flow gate

## Decision: required structured fields derive only from `### Extraction rules ###`

**Rationale**: user clarification makes `Extraction rules` the only source for blocking required structured fields. Existing `ChatPromptSectionParser` already separates `Dialog instructions` and `Extraction rules`; this avoids treating conversational style text as a hard completion condition.

**Alternatives considered**:
- Derive from both prompt sections. Rejected because it can turn informal dialog text into blocking business data.
- Hardcode common fields such as age/weight/height. Rejected because the defect is field-agnostic and owners can define arbitrary keys.

## Decision: use deterministic generic required-field resolver

**Rationale**: LLM extraction currently returns an envelope with `missingFields` and `isComplete`, but the attached debug log showed these values can become falsely complete. A server-side resolver must detect required fields from explicit wording and structures in `Extraction rules`, then recompute missing fields from persisted `BusinessDataJson`.

The resolver should support arbitrary names in:
- JSON/list blocks near required wording.
- `collect following fields`, `required`, `mandatory`, `must provide`, `must collect`.
- `before scheduling/booking`, `do not schedule until` and equivalent booking-precondition wording.

Fields that appear only in an output shape are optional unless explicitly required. Stable ordering is prompt/list order; fallback order is JSON property order; final fallback is ordinal key order.

**Alternatives considered**:
- Trust provider `missingFields` and `isComplete`. Rejected because it is the root failure mode.
- Add a new visual required-field builder. Rejected as out of scope and not needed for MVP.
- Add DB columns for prompt plan metadata. Rejected for baseline because current `BusinessDataJson`, `MissingFieldsJson` and `IsComplete` can represent progress without schema diff.

## Decision: appointment flow enablement requires active calendar assignment plus intent

**Rationale**: user clarification says appointment flow is active only when there is an active calendar assignment and either prompt/template booking intent or an explicit user appointment request in transcript. This prevents stale calendar assignments from blocking structured-only conversations.

**Alternatives considered**:
- Enable appointment flow for any active calendar assignment. Rejected because it over-blocks non-booking chats.
- Enable appointment flow from user request without calendar assignment. Rejected because there is no server calendar mechanism to complete.

## Decision: mixed-flow gate blocks final calendar confirmation/booking, not appointment draft collection

**Rationale**: existing order is appointment draft update, structured update, then server-authored calendar coordinator. Keeping draft collection independent preserves appointment parsing and missing appointment-field prompts. The new gate must prevent the coordinator from returning `NeedsConfirmation` or `Booked` while required structured fields are missing.

Appointment-specific fields may still be requested first when the draft lacks service/date/time/contact enough to continue. Once the draft is otherwise ready for final validation/confirmation/booking, missing structured data takes priority and is requested one field per turn.

**Alternatives considered**:
- Disable appointment draft update until structured data is complete. Rejected because it loses useful date/time/service extraction and can degrade natural conversation.
- Let calendar book and keep chat open. Rejected for normal flow because it can create an event before owner-required business data is collected. It remains only a recovery rule for already-booked legacy/edge cases.

## Decision: prompt contract is supportive, server contract is authoritative

**Rationale**: prompt updates are required so the model asks better questions and does not mark extraction complete prematurely. However server-side deterministic readiness must override provider output because prompt adherence cannot be guaranteed.

Prompt updates must cover:
- `StructuredDataCollectionPromptBuilder`: preserve generic field keys, report missing required fields until values exist, do not set `isComplete=true` when server-provided required fields are missing.
- `ChatPromptBuilder`: ask only the next missing structured field before booking language when the state says structured data is incomplete.
- Calendar/server-authored messages: when blocked by structured gate, ask exactly one user-safe missing-field question.

**Alternatives considered**:
- Prompt-only fix. Rejected because it would still depend on provider compliance.
- Code-only fix with no prompt changes. Rejected because user explicitly requested a prompt contract and because model behavior should align with the gate.

## Decision: completion gate uses deterministic flow plan and readiness

**Rationale**: FB-051 introduced composite completion. FB-052 extends that concept by replacing simple `HasExplicitExtractionRules`/provider `IsComplete` reliance with prompt-derived required structured readiness, and by enabling appointment flow only when active calendar assignment plus intent is true.

Completion outcomes:
- Structured-only: complete after required structured fields are present.
- Appointment-only: complete after appointment draft is `Booked`.
- Mixed: complete only after structured required fields are present and appointment draft is `Booked`.

**Alternatives considered**:
- Preserve FB-051 appointment flow enablement as any active calendar assignment. Rejected by clarification.
- Complete on `StructuredDataState.IsComplete` alone. Rejected because readiness must be recomputed from prompt-derived required fields.

## Decision: observability uses existing logs/debug entries

**Rationale**: Existing Serilog and Chat Session Debug Panel can capture sanitized flow decisions. No new runtime debug panel or schema is required.

Log/debug details should include flow flags, required/missing keys or counts, selected next missing field, provider override reason and completion block reason. Avoid raw values, full transcripts, phone/email/name/health values and provider secrets.

**Alternatives considered**:
- Add a new UI debug panel. Rejected as out of scope and unnecessary.
