# Research: AI-Dialogue Engine

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Decision: Portal-hosted orchestration boundary

`ChatWebApp` only sends messages to the server-side chat/orchestration endpoint of the current Solution. LiteLLM, prompt construction, reading DB-backed settings, validation, retry/completion state transitions and Serilog events are performed in the `Portal` backend module.

**Rationale**: `ChatWebApp` is a public client web application and must not receive provider credentials or manage a trusted state. Portal-hosted boundary retains the MVP simplicity of the modular monolith and leaves the possibility of future isolation through contracts/DTOs.Z.

**Alternatives considered**:

- Direct `ChatWebApp` -> LiteLLM: Rejected due to secrecy, prompt/state ownership and inability to reliably enforce server-side validation.
- New AI microservice: rejected for FB-008 because the constitution prohibits distributed components without separate approval.

## Decision: Streaming token relay is required

Backend calls LiteLLM in streaming mode and transmits token/chunk events to `ChatWebApp` before generating a full response. The contract must distinguish between token/chunk, final completion, validation/state update and recoverable error/interrupted events.

**Rationale**: The owner explicitly requires that you do not wait for a full LiteLLM response. Streaming reduces perceived latency and is part of acceptance criteria.

**Alternatives considered**:

- Wait-for-full-response JSON: Rejected as conflicting with clarification.
- Pure polling: only valid as degraded/fallback for diagnosis, but not the primary user-facing behavior.

## Decision: LiteLLM dev/test target

For implementation and integration testing, `litellm.corp.ltaresearch.com` model `llama3` is used. API key is transmitted via local secret/environment mechanism and must not be persisted in tracked files, DB seed/settings, UI output or logs.

**Rationale**: This is an owner-agreed target to verify the real provider path; secret handling preserves the constitutional rules of the project.

**Alternatives considered**:

- Mock-only provider tests: not enough because integration testing of the real streaming path is required.
- Persist key in appsettings/seed data: rejected under security/config project rules.

## Decision: Conditional branch rules are configured in Portal

FB-008 includes Portal UI for branch rules within the existing chat template editor. UI uses chat template tabs, `ibox`, Bootstrap controls, shared notifications and confirmation dialog.

**Rationale**: branch rules are included in the backlog item FB-008, and the owner has chosen option B during clarification. The existing editor context better retains the template owner’s mental model.

**Alternatives considered**:

- Runtime-only seeded rules: Rejected by the owner.
- Separate page/sidebar item: Rejected as unnecessary navigation for the template-bound function.

## Decision: Server-side state is source of truth

AI can suggest extraction and next prompt, but backend validation services decide collected/invalid/skipped/not_applicable/completed states. Completion detection is idempotent and cannot be based only on model text.

Rationale: BRD requires validation loop and retry semantics; AI output is untrusted and must not replace deterministic validation.

**Alternatives considered**:

- LLM-only completion and field state: rejected due to non-determinism and testability risk.
- Manual-only branch/field workflow without AI extraction: rejected because FB-008 is an AI-dialog engine.

## Decision: Additive Database schema

Add tables for session field values, AI runs and conditional branch rules. Existing FB-001..FB-007 tables are not destructively changed; small additive columns may be used only when required for AI/completion status and coordinated with EF models.

**Rationale**: preserves existing data and respects Database project source-of-truth rule.

**Alternatives considered**:

- Store AI state in JSON-only blob on `ChatSessions`: rejected because branch/field state needs queryable validation, tests and future dashboard support.
- EF migrations: forbidden by constitution.

## Decision: UI and test coverage

Portal branch-rule UI and ChatWebApp streaming states require Playwright coverage in `Portal.UiTests`. Backend orchestration, validation, retry, branch activation, completion and schema require `Portal.Tests` coverage.

**Rationale**: both Portal UI and public chat UI change user-visible behavior. Streaming/interruption must be tested separately from completed reply.

**Alternatives considered**:

- Backend-only tests: insufficient for streaming UI and Portal editor behavior.
- Manual-only UI checks: insufficient under project constitution for changed UI.
