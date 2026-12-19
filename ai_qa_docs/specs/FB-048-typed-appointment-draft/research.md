# Research: FB-048 Typed appointment draft and LLM-first extraction

## Decision: typed draft is kept separate from clean business JSON

**Rationale**: `ChatSessionStructuredDataState.BusinessDataJson` remains a custom business result for Portal Sessions/export/events. Appointment booking needsinternal fields, provenance and lifecycle that must not leak into collected fields. A separate `ChatSessionAppointmentDraft` keeps thecoordinator deterministic and avoids generic scan of arbitrary JSON strings.

**Alternatives considered**:
- Reuse `BusinessDataJson`: rejected because it would mix internal scheduling state with owner-visible/exported data.
- Store draft only in `ChatMessage.MetadataJson`: rejected because coordinator needs one current session-scoped state with constraints/indexes and status transitions.
- Keep current parser over transcript/business JSON: rejected because FB-048 exists to remove stale/generic scan failures.

## Decision: add `ChatSessionAppointmentDrafts` table with explicit booking-aware status

**Rationale**: clarifications selected lifecycle `Collecting`, `ReadyForValidation`, `AwaitingConfirmation`, `Booked`, `Blocked`, `Failed`. A dedicated SQL table with constrained `Status` makes confirmation, rule blocks and already-booked sessions testable and queryable without inferring lifecycle from nullable fields.

**Alternatives considered**:
- Minimal `Pending`/`Completed`/`Failed`: rejected because it cannot distinguish awaiting confirmation, blocked by deterministic rules and booked.
- No status column: rejected because it would recreate hidden inference and make duplicate/replay behavior harder to test.
- Byte enum only: rejected for this feature because named SQL status constraints are clearer for schema compare and operational inspection.

## Decision: appointment LLM extraction runs before coordinator validation

**Rationale**: The spec requires LLM-first extraction into typed draft, then deterministic coordinator checks business/calendar rules. The orchestration should update draft after accepting a client message for calendar-enabled sessions, then let the coordinator read the draft. If the bot is paused, draft may be updated like existing structured collection, but coordinator must not create a server-authored booking reply while paused.

**Alternatives considered**:
- Keep current pre-extraction coordinator pass: rejected because it can book from stale parser output.
- Run only provider chat first, then extraction: rejected because final booking would lag one turn and provider could invent availability.
- Use deterministic parser only: rejected because FB-048 explicitly moves understanding/extraction to LLM-assisted typed draft.

## Decision: calendar fallback extraction should move out of clean structured data collection

**Rationale**: Current `SimplePromptStructuredDataCollector` has calendar fallback rules that populate generic appointment fields when no owner `Extraction rules` exist. With FB-048, calendar appointment state belongs in typed draft. Owner-provided `Extraction rules` should still update clean business JSON, but the calendar fallback should no longer be the coordinator source of truth.

**Alternatives considered**:
- Keep fallback and mirror it into draft: rejected because two sources can diverge.
- Remove all structured collection for calendar templates: rejected because owner-defined business JSON remains useful and in scope.
- Continue generic scan from clean JSON: rejected by spec FR-007.

## Decision: merge policy preserves valid fields unless latest turn explicitly corrects them

**Rationale**: The main failure class is date/time or suggested slot selection overwriting service/contact fields. The merge policy should update only fields supported by the latest evidence, preserve previous non-null values on null/ambiguous extraction, and record per-field provenance by message/run IDs without raw transcript snippets.

**Alternatives considered**:
- Last LLM output fully replaces draft: rejected because null/ambiguous turns would erase valid data.
- Never overwrite non-null fields: rejected because client corrections must work.
- Store raw excerpts in provenance: rejected because it increases PII exposure without being required for deterministic validation.

## Decision: required fields are parsed from the whole system prompt with explicit requirement wording

**Rationale**: Clarification selected whole-prompt parsing across `Dialog instructions` and `Extraction rules`, but only when wording is explicit: required, mandatory, must provide or before scheduling. Only active supported field definitions map to requirements. FB-048 seeds service, date, time, phone, name and email as built-ins; `notes` remains optional event-summary content and is not a booking-required candidate by default. The field catalog is Database-backed so future fields can be activated and stored in `extraFields` without using clean business JSON.

**Alternatives considered**:
- `Extraction rules` only: rejected because owner instructions may live in `Dialog instructions`, as seen in calendar fixes.
- Any mention means required: rejected because incidental mentions would over-block booking.
- Free-form arbitrary required fields without a catalog: rejected because the coordinator needs known storage/validation rules. A Database-backed catalog with built-in typed fields and optional `ExtraFieldsJson` storage is selected for future extension.

## Decision: coordinator remains final deterministic boundary

**Rationale**: The coordinator must validate required fields, allowed service, booking horizon, weekdays, excluded dates, working hours, capacity, duplicate booking and confirmation-before-add before `CalendarBookingService.CreateAiEventAsync`. LLM updates draft only and must not declare availability or create events.

**Alternatives considered**:
- Let LLM decide availability from context: rejected by FB-047/FIX-041 constraints and risk of invented availability.
- Make draft service create events directly: rejected because it splits deterministic booking rules.
- Keep prompt-only allowed services/phone validation: rejected because coordinator can bypass provider.

## Decision: full calendar cleanup is allowed but must be explicit before remote execution

**Rationale**: Owner selected full cleanup boundary. Implementation may clear calendars, calendar settings, events, appointment state and related runtime/test records if it simplifies the transition. Because this can delete real calendar data, remote execution must be documented in quickstart/plan and require operator/owner approval plus backup/rollback note.

**Alternatives considered**:
- Targeted cleanup only: rejected by clarification answer.
- No cleanup/migrate everything: rejected because old ad hoc state is not worth preserving for the typed draft transition.
- Automatic destructive pre-deploy by default: rejected as unsafe unless explicitly approved before sync.

## Decision: observability uses Serilog reason codes, not runtime debug panel

**Rationale**: FB-048 needs normal structured logs for extraction requested/completed/failed, merge rejected, validation blocked and booking created. Logs must use session/draft/calendar IDs and safe reason codes without raw phone/email/name/transcript/notes. The shared runtime debug panel is not needed.

**Alternatives considered**:
- Runtime debug panel: rejected because the feature does not require live local diagnostics beyond tests and Serilog.
- Raw extraction response logs: rejected due PII and prompt data exposure.
- No new logs: rejected because schema validation/merge failures would be hard to diagnose.

## Decision: verification focuses on schema, merge/coordinator behavior and ChatWebApp regression

**Rationale**: Risk sits in data model, orchestration order, deterministic booking and visible chat behavior. Tests should cover Database SQL/EF mapping, field-definition catalog, draft extraction schema validation, merge policy, required prompt fields, lifecycle transitions, suggested slot selection, stale correction, no invented availability/booking claims, calendar rule blocks and clean business JSON separation.

**Alternatives considered**:
- Backend-only tests: rejected because owner-reported failures are visible through ChatWebApp transcript.
- UI-only tests: rejected because schema/merge/coordinator rules need targeted coverage.
- Manual-only cleanup verification: rejected because Database impact and clean JSON separation need repeatable checks.
