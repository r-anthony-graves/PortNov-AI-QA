# Data Model: Incremental collection of structured data

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Overview

FB-027 introduces a current structured state model for simple-mode sessions and keeps advanced-mode state in existing required-field entities.

- Simple mode: `ChatSessionStructuredDataState` stores the latest clean business JSON plus minimal metadata.
- Advanced mode: existing `ChatSessionFieldValue` remains the persisted source of truth.
- Final summary: existing `ChatSessionSummary` remains post-completion output and is not used as current collected fields.

## Entity: ChatSessionStructuredDataState

New EF entity and Database table for simple-mode current collection state.

Suggested table: `dbo.ChatSessionStructuredDataStates`

Fields:

- `Id: Guid` - primary key.
- `ChatSessionId: Guid` - required FK to `dbo.ChatSessions`.
- `Status: ChatSessionStructuredDataStateStatus` - `Pending`, `Completed`, `Failed`.
- `BusinessDataJson: string` - clean user-facing business JSON; default `{}`.
- `MissingFieldsJson: string?` - JSON array of missing field names when known/reliable.
- `IsComplete: bool` - readiness signal only; does not complete the session by itself.
- `LastClientMessageId: Guid?` - client message that last triggered successful or failed collection.
- `UpdatedByAiRunId: Guid?` - optional AI run correlation if implementation creates one for extraction; may remain null.
- `GeneratedUtc: DateTime?` - last successful collection timestamp.
- `FailedUtc: DateTime?` - last failed collection timestamp.
- `ErrorCode: string?` - safe technical category, max 120.
- `ErrorMessageSafe: string?` - safe diagnostic message, max 500.
- `CreatedUtc: DateTime`
- `UpdatedUtc: DateTime`

Relationships:

- Many-to-one/one-to-one from `ChatSession` perspective: one current structured state per session.
- FK `ChatSessionId` references `dbo.ChatSessions(Id)` with cascade delete.
- Optional FK-like references to `ChatMessages`/`ChatSessionAiRuns` can remain nullable IDs without FK if circular ordering complicates Database project; if added, they must be additive and no-action safe.

Indexes and constraints:

- Primary key on `Id`.
- Unique nonclustered index `UX_ChatSessionStructuredDataStates_Session` on `ChatSessionId`.
- Nonclustered index `IX_ChatSessionStructuredDataStates_StatusUpdated` on `Status`, `UpdatedUtc DESC`.
- Check `Status IN (1, 2, 3)`.
- Check `BusinessDataJson IS NOT NULL`.
- Check failed state has either `ErrorCode` or `ErrorMessageSafe`.
- No column for `nextQuestion`.

Validation rules:

- `BusinessDataJson` must parse as JSON object before storing successful state.
- `MissingFieldsJson`, when present, must parse as JSON array of strings.
- `IsComplete` is an internal readiness signal and must not automatically change `ChatSessions.Status`.
- Service/internal metadata must be stored outside `BusinessDataJson`.
- Dedicated strip/reject behavior for service fields nested inside `BusinessDataJson` is deferred; FB-027 does not add special remediation.

State transitions:

- `Pending` -> `Completed`: extraction succeeds and state is saved.
- `Pending` -> `Failed`: extraction fails before any successful state exists.
- `Completed` -> `Completed`: later client messages update/merge business JSON.
- `Completed` -> `Failed`: latest extraction fails, but previous `BusinessDataJson` remains preserved.
- `Failed` -> `Completed`: later extraction succeeds.

## Enum: ChatSessionStructuredDataStateStatus

Suggested values:

- `Pending = 1`
- `Completed = 2`
- `Failed = 3`

## Entity: ChatSession

Existing entity.

Add navigation:

- `StructuredDataState: ChatSessionStructuredDataState?`

No new core session columns are planned for FB-027.

Important rules:

- `CompletedUtc`, `CompletionReason` and `Status` are not changed solely because `ChatSessionStructuredDataState.IsComplete == true`.
- Existing sessions without `StructuredDataState` must load safely.

## Entity: ChatSessionFieldValue

Existing advanced-mode entity.

FB-027 rules:

- Remains the source of truth for advanced-mode collected fields.
- Values are accepted only through existing backend validation.
- Advanced-mode dashboard progress remains `Collected` count / required fields count.
- Simple mode must not create fake `ChatSessionFieldValue` rows.

## Entity: ChatSessionSummary

Existing final summary entity.

FB-027 rules:

- Remains post-completion business summary.
- `SummaryJson` must not be used as current collected fields.
- `GenerateSummaryAsync` is not required for per-step structured data collection.

## DTO: StructuredDataCollectionResult

Service result returned by the unified collection entrypoint.

Fields:

- `SessionId: Guid`
- `ClientMessageId: Guid`
- `Mode: Simple | Advanced`
- `Succeeded: bool`
- `BusinessDataJson: string?` - simple only, clean business JSON.
- `MissingFields: IReadOnlyList<string>` - internal metadata when known.
- `IsComplete: bool` - readiness signal.
- `NextQuestion: string?` - transient only, never persisted.
- `UpdatedFieldsCount: int`
- `ErrorCode: string?`
- `ErrorMessageSafe: string?`

Rules:

- Advanced mode may return updated field DTOs while persisting only through `ChatSessionFieldValues`.
- Simple mode must preserve previous successful `BusinessDataJson` on failure.
- Result data must not include raw transcript or secrets in logs.

## Dashboard View Models

Update existing `ChatSessionDashboardRowViewModel` and `ChatSessionDetailViewModel` mapping without creating a new page.

Suggested additions:

- `CollectedFieldsProgressLabel: string` or equivalent to support unknown/empty simple progress.
- `CollectedFieldsProgressKnown: bool`
- `FieldsSource: AdvancedFields | SimpleBusinessJson | None`
- `ChatSessionCollectedFieldViewModel.Source`

Mapping rules:

- Advanced session: map `ChatSession.FieldValues` as today.
- Simple session with `StructuredDataState`: map top-level `BusinessDataJson` properties to read-only key/value rows.
- Simple list progress: use explicit schema or persisted `MissingFieldsJson`; otherwise display safe unknown/empty state.
- Final summary JSON is never used for current collected fields.

## Database Project Impact

Files to add/update:

- Add `Database/dbo/Tables/ChatSessionStructuredDataStates.sql`.
- Add the table to `Database/Database.sqlproj`.
- Update `Portal/Models/ChatSessions/ChatSessionModels.cs`.
- Update `Portal/Data/ApplicationDbContext.cs`.

Backfill:

- Not required.
- Existing sessions may have no structured state row.

Data loss risk:

- No destructive operations.
- New table is additive.
