# Research: Incremental collection of structured data

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Decision: Dedicated current-state table for simple mode

**Decision: Store simple-mode current structured state in a new `dbo.ChatSessionStructuredDataStates` table with one row per `ChatSessionId`.

**Rationale: Current collection state and final summary have different life cycles. `ChatSessionSummaries` already meanspost-completion summary, so reuse this table will create mixed semantics for `SummaryJson`. A separate table givesSimple owner/session-scoped read, safe empty behavior for old sessions and clear Database diff.

**Alternatives considered**:
- Extend `ChatSessionSummaries` with type/status: rejected because it couples runtime current state to final summary lifecycle.
- Add columns to `ChatSessions`: rejected because JSON and metadata would bloat the core session row and make future state transitions harder to isolate.

## Decision: Persist minimal metadata, not `nextQuestion`

**Decision**: Persist clean `BusinessDataJson`, `MissingFieldsJson`, `IsComplete`, status/error category and timestamps. Do not persist `nextQuestion`.

**Rationale**: Business JSON remains the user-facing result. `missingFields` and `isComplete` are useful for prompt context, progress and recovery; `nextQuestion` is turn-specific generated text and can become stale after the next client message.

**Alternatives considered**:
- Persist only `businessData`: rejected because progress and prompt context would need unreliable recomputation.
- Persist full internal envelope including `nextQuestion`: rejected because it stores ephemeral assistant behavior and increases stale/PII risk.

## Decision: Collection runs before assistant prompt construction

**Decision**: `ChatOrchestrationService` should save the client message, run structured data collection, then build the assistant prompt with the updated current state.

**Rationale**: This order is the core value of FB-027: AI sees what was just collected and avoids repeating questions. It also preserves transcript source of truth before provider/extraction failures.

**Alternatives considered**:
- Run collection after assistant reply: rejected because the next response cannot use the new state.
- Run collection before saving client message: rejected because failures could lose source transcript evidence.

## Decision: Simple extraction uses an internal envelope

**Decision**: Simple mode wraps user `Extraction rules`, transcript and previous business JSON in an internal prompt requiring top-level envelope: `businessData`, `missingFields`, optional transient `nextQuestion`, `isComplete`.

**Rationale**: Users should author only business extraction rules. The runtime needs internal metadata for orchestration, but that metadata must not be stored inside user business JSON.

**Alternatives considered**:
- Ask users to include internal metadata in `Extraction rules`: rejected because it leaks implementation details into the business prompt.
- Continue relying on `GenerateSummaryAsync`: rejected because it is post-completion summary, not current state.

## Decision: Top-level envelope validation and safe failure

**Decision**: Parse provider output as JSON and validate top-level envelope enough to identify `businessData`. On invalid JSON/envelope/provider failure, preserve previous successful state and continue dialog. Dedicated strip/reject policy for service fields nested inside `businessData` is deferred.

**Rationale**: Invalid provider output is expected failure behavior and must not erase data. Nested service-field contamination is acknowledged but intentionally outside FB-027 unless it manifests in practice.

**Alternatives considered**:
- Strip nested service fields now: rejected by owner as premature.
- Reject nested service fields now: rejected by owner as premature.

## Decision: Advanced mode remains strict-field source of truth

**Decision**: Advanced mode uses existing `ChatTemplateRequiredFields`, `ChatSessionFieldValues`, `ChatSessionFieldStateService`, `FieldExtractionService`, `FieldValidationService`, `CriticalityRetryService` and `CompletionDetectionService` as deterministic state. LLM-assisted advanced candidates may be added later but are not required for FB-027.

**Rationale**: Existing advanced mode already has validation, retry and field state semantics. FB-027 should unify orchestration entrypoints without weakening strict required fields.

**Alternatives considered**:
- Replace advanced extraction with prompt-only JSON: rejected because it violates FB-024/FB-027 priority of strict fields.
- Add new parallel advanced storage: rejected because it duplicates `ChatSessionFieldValues`.

## Decision: Mode-aware Portal collected fields

**Decision**: Portal Sessions `Collected fields` reads `ChatSessionFieldValues` for advanced sessions and `ChatSessionStructuredDataState.BusinessDataJson` for simple sessions. It never reads `ChatSessionSummaries.SummaryJson` as current collected fields.

**Rationale**: This preserves final summary semantics and gives users current data during an active simple conversation.

**Alternatives considered**:
- Continue showing only `ChatSessionFieldValues`: rejected because simple sessions would remain empty.
- Show `SummaryJson` for simple sessions: rejected because summary is final/completion-only and stale during ongoing dialog.

## Decision: Simple list progress is conservative

**Decision**: For simple sessions, list progress is shown only when explicit JSON shape or persisted `MissingFieldsJson` provides reliable known/missing state. Best-effort sessions without reliable missing state show unknown/empty progress instead of inferred counts from non-null keys.

**Rationale**: Non-null JSON keys do not prove the full required set when the user did not provide a schema. Conservative progress avoids misleading owner dashboards.

**Alternatives considered**:
- Infer progress from all non-null keys: rejected because it overstates completeness for best-effort extraction.
- Hide simple progress always: rejected because explicit schema/missing state can support useful progress.

## Decision: No new env/config integration

**Decision**: Reuse existing LiteLLM/provider configuration path; FB-027 does not add env variables or `.env.example` entries unless implementation unexpectedly introduces new bootstrap configuration.

**Rationale**: The feature adds runtime data/state behavior, not a new provider or external integration.

**Alternatives considered**:
- Add dedicated extraction provider config: rejected as unnecessary for this slice.
