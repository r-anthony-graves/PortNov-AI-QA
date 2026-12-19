# Data Model: FB-049 Detailed dialog

## New Essence: ChatSessionDebugLogEntry

Purpose: Append-only recording of a detailed debug/audit log relating to a single Chat Session and available in the read-only Debug Panel.

### Field

| Field. | Type C# | SQL type | Mandatory | Description |
|------|-------|---------|--------------|----------|
| `Id` | `Guid` | `uniqueidentifier` | Yes. | Primary key, default `newid()` in SQL. |
| `ChatSessionId` | `Guid` | `uniqueidentifier` | Yes. | FK on `ChatSessions`; delete cascade. |
| `AiRunId` | `Guid?` | `uniqueidentifier null` | No. | Optional link on `ChatSessionAiRuns` for LLM/server-authored runs. |
| `RelatedMessageId` | `Guid?` | `uniqueidentifier null` | No. | Optional link on `ChatMessages` for user/assistant/system-visible messages. |
| `SequenceNumber` | `int` | `int` | Yes. | Monotonous entry number inside the session for stable display. |
| `CreatedUtc` | `DateTime` | `datetime2(7)` | Yes. | Creation time for entry to UTC. |
| `Category` | `string` | `nvarchar(40)` | Yes. | Event type: `ConversationMessage`, `LlmRequest`, `LlmResponse`, `StructuredExtraction`, `AppointmentDraft`, `CalendarDecision`, `DeterministicDecision`, `Error`. |
| `Component` | `string` | `nvarchar(120)` | Yes. | Source: `ChatOrchestrationService`, `ChatPromptBuilder`, `SimplePromptStructuredDataCollector`, `AppointmentDraftService`, `CalendarAppointmentCoordinator`, etc. |
| `Stage` | `string?` | `nvarchar(80) null` | No. | Stage: `BeforeCall`, `StreamCompleted`, `ParseStarted`, `MergeCompleted`, `ValidationBlocked`, `BookingCreated`, etc. |
| `Severity` | `string` | `nvarchar(20)` | Yes. | `Debug`, `Info`, `Warning`, `Error`. |
| `Role` | `string?` | `nvarchar(40) null` | No. | `system`, `user`, `assistant`, `tool`, `server`, if applicable. |
| `Title` | `string` | `nvarchar(160)` | Yes. | Short title for Debug Panel. |
| `Summary` | `string?` | `nvarchar(1000) null` | No. | A short human-readable description of the result. |
| `ContentText` | `string?` | `nvarchar(max) null` | No. | Prompt/message/request text or other basic payload. |
| `RawProviderOutput` | `string?` | `nvarchar(max) null` | No. | Full raw provider output for LLM calls after secret redaction. |
| `DetailsJson` | `string?` | `nvarchar(max) null` | No. | Structured details: parsed fields, merge diff, validation reasons, token usage, provider metadata. |
| `ErrorCode` | `string?` | `nvarchar(120) null` | No. | Safe machine-readable error code/category. |
| `ErrorMessageSafe` | `string?` | `nvarchar(500) null` | No. | Sanitized error message without secrets/stack trace noise. |

### Invariants

- `ChatSessionId` is mandatory and indicates an existing session.
- `SequenceNumber` is unique within the `ChatSessionId`.
- `CreatedUtc` is always UTC.
- `Category`, `Component`, `Severity`, `Title` are not empty.
- At least one of the fields `Summary`, `ContentText`, `RawProviderOutput`, `DetailsJson`, `ErrorMessageSafe` must be filled.
- `RawProviderOutput` is retained in its entirety, except for redaction secrets and auth metadata.
- Debug entry is created only if owner login/email matches `ServiceDebugPanel__LoginPattern` at the time of processing.
- `ChatSession` removes all entries. Optional FK on `ChatSessionAiRuns` and `ChatMessages` should not create multiple cascade paths; use nullable FK without cascade.

## Changes in existing models

### ChatSession

Add navigation:

```csharp
public ICollection<ChatSessionDebugLogEntry> DebugLogEntries { get; set; } = new List<ChatSessionDebugLogEntry>();
```

### ApplicationDbContext

Add `DbSet<ChatSessionDebugLogEntry> ChatSessionDebugLogEntries`.

Mapping:
- table `ChatSessionDebugLogEntries`;
- PK `Id`;
- required FK `ChatSessionId` to `ChatSessions` with cascade delete;
- optional FK `AiRunId` to `ChatSessionAiRuns` with `DeleteBehavior.NoAction` or equivalent;
- optional FK `RelatedMessageId` to `ChatMessages` with `DeleteBehavior.NoAction` or equivalent;
- unique index `(ChatSessionId, SequenceNumber)`;
- index `(ChatSessionId, CreatedUtc, Id)`;
- check constraints for positive `SequenceNumber` and known ZZXPH1ZZ/ZZXPH2ZZ if the design style of SQL constraints allows this next to existing tables.

## View Models

### ChatSessionDetailViewModel

Add:

```csharp
public bool CanViewDebugLog { get; set; }
public IReadOnlyList<ChatSessionDebugEntryViewModel> DebugEntries { get; set; } = Array.Empty<ChatSessionDebugEntryViewModel>();
```

### ChatSessionDebugEntryViewModel

Fields for UI:

- `Guid Id`
- `int SequenceNumber`
- `DateTime CreatedUtc`
- `string Category`
- `string Component`
- `string? Stage`
- `string Severity`
- `string? Role`
- `string Title`
- `string? Summary`
- `string? ContentText`
- `string? RawProviderOutput`
- `string? DetailsJson`
- `string? ErrorCode`
- `string? ErrorMessageSafe`
- computed helpers: `HasContent`, `HasRawOutput`, `HasDetails`, `SeverityCssClass`, `IconCssClass`

## Capture service

### IChatSessionDebugLogService

Expected methods:

- `Task<bool> IsCaptureEnabledAsync(Guid chatSessionId, CancellationToken cancellationToken)`
- `Task AppendAsync(ChatSessionDebugLogEntryDraft draft, CancellationToken cancellationToken)`
- `Task AppendLlmRequestAsync(...)`
- `Task AppendLlmResponseAsync(...)`
- `Task AppendDeterministicDecisionAsync(...)`
- `Task AppendErrorAsync(...)`

`AppendAsync` itself re-checks eligibility or accepts verified capture context to avoid recording at stale caller state.

### ChatSessionDebugLogEntryDraft

DTO for callers to avoid dragging the EF entity out:

- `ChatSessionId`
- `AiRunId`
- `RelatedMessageId`
- `Category`
- `Component`
- `Stage`
- `Severity`
- `Role`
- `Title`
- `Summary`
- `ContentText`
- `RawProviderOutput`
- `Details`
- `ErrorCode`
- `ErrorMessageSafe`

## Conditions and transitions

Debug entries append-only. No editing or removal of individual entries is planned. Possible lifecycle transitions:

1. Chat turn starts.
2. User/server message persisted.
3. Eligibility checked by owner login/email.
4. Entries appended for prompt build, provider streaming, parser/merge/validation and final assistant/server message.
5. Chat Session deleted by existing cleanup/account lifecycle.
6. Cascade delete removes debug entries.

## Data access for Details page

`ChatSessionDashboardQueryService.GetDetailAsync`:

- determines `CanViewDebugLog` by the current authenticated user: the viewer must be the owner of this Chat Session and also match `ServiceDebugPanel__LoginPattern`;
- if `CanViewDebugLog == true` downloads `DebugLogEntries` ordered by `SequenceNumber`, then `CreatedUtc`;
- If false, it does not download the payload and returns the blank list.

## Data security

- Debug log can contain prompts, user messages, and provider outputs, so only owner + login pattern access.
- Redaction is mandatory for secrets/auth metadata before saving.
- Do not store provider request headers, API key, authorization bearer tokens, connection strings.
- UI should not give debug entries to a non-owner user even when guessed by URL/id.
