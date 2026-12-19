# Contract: Portal Sessions Collected Fields

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Purpose

Define how existing Portal Sessions list/detail UI reads and renders collected fields after FB-027.

## Scope

Existing surfaces:

- `GET /ChatSessions`
- `GET /ChatSessions/{sessionId}`

No new page, tab, drawer, modal, sidebar item or topbar change is introduced.

## Data Source Selection

For each session:

- Advanced mode: read `ChatSessionFieldValues`.
- Simple mode: read `ChatSessionStructuredDataState.BusinessDataJson`.
- Final summary: do not read `ChatSessionSummaries.SummaryJson` as current collected fields.

## List Progress

Advanced mode:

- Display collected count from `ChatSessionFieldValues.State == Collected`.
- Display required count from `ChatTemplate.RequiredFields`.

Simple mode:

- If explicit JSON shape or persisted `MissingFieldsJson` provides reliable known/missing state, display meaningful progress.
- If schema is best-effort and missing state is not reliable, display safe unknown/empty progress.
- Do not infer total progress only from non-null `businessData` keys.

## Detail Fields

Advanced mode:

- Render existing field label, value, state and validation labels.

Simple mode:

- Render top-level `businessData` key/value pairs as read-only collected fields.
- Use a human-readable label derived from the JSON key if no explicit label source is available.
- Render `null` values as "Not provided" or the existing equivalent empty value text.
- Do not render `missingFields`, `isComplete`, status, error category, timestamps, diagnostics or `nextQuestion` as business fields.

## Empty and Error States

- No current state row: show existing safe empty state.
- Failed latest collection with previous business data: show previous business data and avoid exposing provider diagnostics.
- Failed latest collection with no previous state: show safe empty/unavailable state.
- Long JSON keys/values must not cause horizontal overflow or overlap on desktop/mobile.

## UI Test Outcomes

Feature-specific Playwright tests in `Portal.UiTests/FB-027-incremental-structured-data.cs` should verify:

- Advanced session still renders strict `ChatSessionFieldValues`.
- Simple session renders current business JSON fields.
- Simple best-effort session without reliable missing state does not show misleading collected/required count.
- Final `ChatSessionSummaries.SummaryJson` is not used as current collected fields.
- Internal metadata is not visible.
- Desktop and mobile layouts do not overlap.
