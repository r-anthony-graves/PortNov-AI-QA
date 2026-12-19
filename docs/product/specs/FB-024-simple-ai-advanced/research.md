# Research: Simplified configuration of AI chat and advanced mode

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Decision: `AdvancedFeaturesEnabled` is stored on `ChatTemplates`

*Rationale**: The mode is selected by the owner at the template level and affects UI, prompt composition, runtime fieldtracking and branch execution. Boolean column with default 0 provides a secure default for new and existing templates.It is easy to check in EF and SQL, does not require business settings.

**Alternatives considered**:
- RuntimeSetting per template: redundant, worse for ownership/querying, harder for UI save.
- Derivation of the required fields/branches mode: conflicts with the owner’s decision that existing fields can be seen, but inactive when off.

## Decision: Summary is stored separately in `ChatSessionSummaries`

Summary-only extraction is an AI-generated business-facing output, not a deterministic field state.A separate table maintains a clean model: `ChatSessionFieldValues` remains a strict advanced collection, and `ChatSessionSummaries` can be used.future dashboard/export without mixing semantics.

**Alternatives considered**:
- JSON columns on `ChatSessions`: simpler, but inflates session row and worse for retry/status/indexing.
- Write summary in `ChatSessionFieldValues`: mixes uncertain AI summary with validated field values and breaks analytics assumptions.
- Only transcript without summary storage: does not perform value proposition simple mode.

## Decision: Prompt parser tolerant, markers stable

**Rationale**: The user sees one textarea and may accidentally delete/rename headers. Runtime doesn't have to.fall. Stable English markers `### Dialog instructions ###` and `### Extraction rules ###` allow testable parsing, but fallback on the whole prompt saves a lot.compatibility.

**Alternatives considered**:
- Strictly require both sections: creates brittle UX.
- Two separate UI areas: Rejected by the owner because it overloads the interface.
- Localized markers: increase the risk of parser ambiguity; UI copy can be English for US market.

## Decision: Simple mode bypasses strict field/branch services

**Rationale**: in `AdvancedFeaturesEnabled = false` required fields and branches explicitly inactive. Organising must not call`EnsureFieldValues`, validation loop, branch applicability or strict completion detection. Simple mode prompt-first dialog andpost-completion summary extraction are separate.

**Alternatives considered**:
- Create field values, but not show them: hidden state mutation violates the requirement.
- Use branch rules as soft hints: creates a gray area between prompt and strict mode.

## Decision: Advanced mode keeps strict flow and uses prompt sections only as context

**Rationale**: when advanced enabled, strict collection has priority over conflicting prompt collection instructions, but prompt still carries tone, business context and non-conflicting behavior. Existing `ChatPromptBuilder`, field state and completion services remain foundation.

**Alternatives considered**:
- Ignore prompt completely in advanced mode: degrades the tone/business context.
- Let prompt override fields: contradicts owner decision.

## Decision: Cleanup old runtime chat/intake data is optional controlled implementation step

**Rationale**: The project is in its early stages. Migration of old sessions/field values/summaries is not necessary, but destructive dataCleanup should not be hidden inside schema diff. Plan/tasks should name cleanup SQL/test setup separately and verifymissing-data behavior.

**Alternatives considered**:
- Complete migration/backfill: Excessive complexity and low early value.
- Silent cleanup during app startup: violates observability/data rules and may surprise owner.

## Decision: English UI/default prompt for US market

**Rationale**: BRD targets US market. FB-024 UI copy, examples and summary labels should remain English and include US phone/date/currency assumptions, while specs/plans stay Russian per project policy.

**Alternatives considered**:
- Russian UI copy: inconsistent with MVP market and existing UI direction.
- Multi-locale UI: out of scope.
