# Data Model: AI dialog engine

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## ChatSession extensions

Existing FB-007 `ChatSession` remains the root aggregate for one anonymous client interaction.

| Field | Type | Rules |
|-------|------|-------|
| AiState | tinyint | Required if added: NotStarted=0, WaitingForProvider=1, Streaming=2, AwaitingClient=3, Completed=4, FailedRecoverable=5, Blocked=6 |
| CompletedUtc | datetime2, null | Set once when completion detection finalizes session |
| CompletionReason | nvarchar(80), null | Safe code such as `AllApplicableFieldsProcessed` |
| LastAiRunId | uniqueidentifier, null | Optional FK/reference to latest AI run |

Rules:

- Existing `Status` values from FB-007 must remain compatible.
- Completion transition is idempotent: repeated refresh/retry cannot create duplicate completion side effects.
- If link/session is blocked, AI orchestration does not start.

## ChatMessage extensions

Existing FB-007 `ChatMessage` stores final transcript items.

| Field | Type | Rules |
|-------|------|-------|
| SenderRole | tinyint | Add/confirm Assistant=3; keep Client/System roles |
| Status | tinyint | Add/confirm StreamingFinalized, Interrupted or Failed if final/partial distinction is stored here |
| AiRunId | uniqueidentifier, null | Optional FK to `ChatSessionAiRuns.Id` for assistant messages |

Rules:

- AI message is stored as finalized transcript only after successful stream completion, or partial/interrupted state is stored distinctly.
- Full transcript body and extracted values are never written to structured logs.
- `(ChatSessionId, SequenceNumber)` remains unique.

## ChatSessionFieldValue

Represents runtime collection state for one required field in one chat session.

| Field | Type | Rules |
|-------|------|-------|
| Id | uniqueidentifier | Primary key |
| ChatSessionId | uniqueidentifier | Required, FK to `ChatSessions.Id` |
| RequiredFieldId | uniqueidentifier | Required, FK to `ChatTemplateRequiredFields.Id` |
| State | tinyint | Required: Pending=1, Collected=2, Invalid=3, Skipped=4, NotApplicable=5 |
| Value | nvarchar(max), null | Stored only when collected or invalid value must be retained for session data; may contain PII |
| NormalizedValue | nvarchar(max), null | Optional normalized representation for phone/date/number/boolean |
| ValidationType | tinyint | Snapshot from required field when session starts or first used |
| ValidationResult | tinyint | Unknown=0, Valid=1, Invalid=2, NotValidated=3 |
| InvalidFormatAttempts | int | Required default 0 |
| MissingValueAttempts | int | Required default 0 |
| LastPromptedUtc | datetime2, null | Updated when AI asks for this field |
| CollectedUtc | datetime2, null | Set when valid value collected |
| UpdatedUtc | datetime2 | Required |

Relationships:

- Many `ChatSessionFieldValue` rows belong to one `ChatSession`.
- Each row references one `ChatTemplateRequiredField`.

Indexes and constraints:

- Unique `(ChatSessionId, RequiredFieldId)`.
- Index `(ChatSessionId, State)`.
- Check attempts are `>= 0`.
- Check `State` and `ValidationResult` in known enum sets.

Validation:

- Server-side validators support none/free text, email, US phone, date, number, integer, boolean yes/no and custom regex.
- Mandatory fields cannot transition to completed session while missing or invalid.
- High/Medium/Low fields can transition to Skipped/Invalid after configured attempts.

## ChatSessionAiRun

Represents one backend orchestration attempt for one client message.

| Field | Type | Rules |
|-------|------|-------|
| Id | uniqueidentifier | Primary key |
| ChatSessionId | uniqueidentifier | Required, FK to `ChatSessions.Id` |
| TriggerMessageId | uniqueidentifier | Required, FK to client `ChatMessages.Id` |
| AssistantMessageId | uniqueidentifier, null | FK to finalized assistant message after stream completion |
| ProviderSettingId | uniqueidentifier, null | Optional FK/reference to active provider setting row |
| ProviderName | nvarchar(80) | Required safe value, e.g. `LiteLLM` |
| ModelName | nvarchar(120) | Required safe value, e.g. `llama3` |
| Status | tinyint | Required: Requested=1, Streaming=2, Completed=3, Interrupted=4, Failed=5, Cancelled=6 |
| StartedUtc | datetime2 | Required |
| FirstTokenUtc | datetime2, null | Set when first token/chunk received |
| CompletedUtc | datetime2, null | Set on final completion or terminal failure |
| PromptTokenCount | int, null | Optional metadata, no prompt body |
| CompletionTokenCount | int, null | Optional metadata |
| ErrorCode | nvarchar(120), null | Safe provider/system code |
| ErrorMessageSafe | nvarchar(500), null | No secrets, no full transcript |

Relationships:

- One `ChatSessionAiRun` belongs to one session and trigger client message.
- Zero or one finalized assistant `ChatMessage`.

Indexes and constraints:

- Index `(ChatSessionId, StartedUtc DESC)`.
- Index `(TriggerMessageId)`.
- Check status in enum set.
- No provider API key, prompt text or raw response body in this table.

## ChatTemplateConditionalBranchRule

Represents one owner-configured conditional branch on a chat template.

| Field | Type | Rules |
|-------|------|-------|
| Id | uniqueidentifier | Primary key |
| ChatTemplateId | uniqueidentifier | Required, FK to `ChatTemplates.Id` |
| SourceRequiredFieldId | uniqueidentifier | Required, FK to `ChatTemplateRequiredFields.Id` |
| Operator | tinyint | Required: Equals=1, NotEquals=2, Contains=3, GreaterThan=4, LessThan=5, MatchesRegex=6, IsTrue=7, IsFalse=8 |
| CompareValue | nvarchar(500), null | Required for operators that need value/pattern; not needed for boolean operators |
| SortOrder | int | Required, `> 0` |
| IsActive | bit | Required |
| CreatedUtc | datetime2 | Required |
| UpdatedUtc | datetime2 | Required |

Relationships:

- Many rules belong to one `ChatTemplate`.
- Source field must belong to the same template.
- Rule has one or more dependent fields through `ChatTemplateConditionalBranchRuleField`.

Indexes and constraints:

- Index `(ChatTemplateId, SortOrder)`.
- Check `SortOrder > 0`.
- Check operator in known enum set.
- Server-side validation prevents obvious cycles and cross-template references.

## ChatTemplateConditionalBranchRuleField

Represents one dependent required field activated by a branch rule.

| Field | Type | Rules |
|-------|------|-------|
| Id | uniqueidentifier | Primary key |
| BranchRuleId | uniqueidentifier | Required, FK to `ChatTemplateConditionalBranchRules.Id` |
| RequiredFieldId | uniqueidentifier | Required, FK to `ChatTemplateRequiredFields.Id` |
| SortOrder | int | Required, `> 0` |

Indexes and constraints:

- Unique `(BranchRuleId, RequiredFieldId)`.
- Index `(RequiredFieldId)`.
- Dependent field must belong to the same template as the parent rule.

## AI runtime settings

Use existing DB-backed settings/provider patterns (`ProviderSettings`, `RuntimeSettings`, `SystemLimits`) where possible.

| Setting | Default for dev/test | Secret? | Rules |
|---------|----------------------|---------|-------|
| AI.Provider.BaseUrl | `litellm.corp.ltaresearch.com` | No | Business/runtime setting in DB |
| AI.Provider.Model | `llama3` | No | Business/runtime setting in DB |
| AI.Provider.StreamingRequired | `true` | No | Missing/false is configuration error for FB-008 |
| AI.Provider.ApiKey | from local secret/env | Yes | Never stored in tracked files or DB seed/settings |
| AI.MaxContextMessages | project default | No | DB-backed runtime setting |
| AI.MaxOutputTokens | project default | No | DB-backed runtime setting |
| AI.ProviderCallRetryLimit | project default | No | DB-backed runtime setting, observable retries only |

## State transitions

```text
Client message accepted
  -> AiRun(Requested)
  -> AiRun(Streaming) + ChatSession.AiState=Streaming after provider stream starts
  -> AiRun(Completed) + finalized assistant ChatMessage
  -> Field extraction/validation updates ChatSessionFieldValue
  -> AwaitingClient or Completed

AiRun(Streaming)
  -> Interrupted when stream breaks before completion
  -> Failed when provider/API error is terminal
  -> Completed only after explicit final completion event

Branch rule inactive or condition false
  -> dependent fields NotApplicable for this session path

Branch rule active and condition true
  -> dependent fields Pending/Collected according to normal field flow
```

## Validation rules

- `ChatWebApp` cannot specify template, owner, provider URL, model, or API key.
- All field state transitions require session ownership/template linkage from the database.
- Branch rule source and dependent fields must belong to the same template.
- Branch rules cannot create obvious cycles in the required-field dependency graph.
- Streaming interruption cannot create a finalized assistant message or trigger completion.
- Completion requires all applicable fields to be Collected, Skipped or Invalid according to criticality/retry rules.
- Provider settings must be present and active before orchestration starts; missing secret produces safe recoverable provider configuration error.
