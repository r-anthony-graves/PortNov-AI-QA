# Data Model: Simplified configuration of AI chat and advanced mode

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## ChatTemplate

Existing root entity for owner-configured chat behavior.

### New field

- `AdvancedFeaturesEnabled: bool`
  - SQL: `[AdvancedFeaturesEnabled] BIT NOT NULL CONSTRAINT [DF_ChatTemplates_AdvancedFeaturesEnabled] DEFAULT (0)`
  - Default: `false` for new and existing templates.
  - Meaning: when `false`, required fields and branch rules are visible but inactive/read-only for runtime; when `true`, strict collection and branch rules are active.

### Existing fields used by FB-024

- `SystemPrompt`: stores the whole prompt template, including markers:
  - `### Dialog instructions ###`
  - `### Extraction rules ###`
- `RequiredFields`: strict advanced-mode configuration only.
- `ConditionalBranchRules`: strict advanced-mode configuration only.

### Validation rules

- `SystemPrompt` remains required and non-blank.
- `AdvancedFeaturesEnabled` may be saved without required fields; empty advanced config is allowed.
- If advanced mode is off, existing required fields/branch rules remain persisted but inactive for runtime.

## ChatPromptSections

Service DTO, not persisted.

### Fields

- `OriginalPrompt: string`
- `DialogInstructions: string`
- `ExtractionRules: string`
- `UsedDialogFallback: bool`
- `UsedExtractionFallback: bool`

### Parsing rules

- If `### Dialog instructions ###` is found, text after it until `### Extraction rules ###` is dialog instructions.
- If `### Extraction rules ###` is found, text after it is extraction rules.
- If a section is missing, the whole prompt is used as that section fallback.
- Parser must never throw for malformed prompt text; it returns fallback flags for logging/tests.

## ChatSessionSummary

New entity storing simple-mode AI summary output.

### Fields

- `Id: Guid`
- `ChatSessionId: Guid`
- `Status: ChatSessionSummaryStatus`
- `SummaryText: string?`
- `SummaryJson: string?`
- `MissingInformationJson: string?`
- `GeneratedUtc: DateTime?`
- `FailedUtc: DateTime?`
- `ErrorCode: string?` max 120
- `ErrorMessageSafe: string?` max 500
- `CreatedUtc: DateTime`
- `UpdatedUtc: DateTime`

### Status enum

- `Pending = 1`
- `Completed = 2`
- `Failed = 3`

### Relationships

- `ChatSessionSummary.ChatSessionId -> ChatSessions.Id`
- One summary per chat session.
- Recommended SQL unique index: `UX_ChatSessionSummaries_Session`.

### Validation rules

- `SummaryText` and/or `SummaryJson` required when `Status = Completed`.
- `ErrorCode`/`ErrorMessageSafe` allowed when `Status = Failed`.
- Raw transcript body and provider secrets must not be stored in error fields.

## ChatSessionFieldValue

Existing strict field collection entity.

### FB-024 rule

- Created/updated only when `ChatTemplate.AdvancedFeaturesEnabled = true`.
- Not created in simple mode.
- Existing rows may be removed during controlled cleanup or ignored when advanced mode is off.

## ChatTemplateConditionalBranchRule

Existing strict branch configuration.

### FB-024 rule

- Editable only when advanced mode is enabled.
- Runtime evaluation only when advanced mode is enabled.
- Existing rows remain visible read-only when advanced mode is off.

## State Transitions

### Template runtime mode

```text
AdvancedFeaturesEnabled = false
  -> Simple mode
  -> Prompt-first dialog
  -> Completion
  -> ChatSessionSummary Pending
  -> ChatSessionSummary Completed | Failed

AdvancedFeaturesEnabled = true
  -> Advanced mode
  -> Strict required fields + branch rules
  -> Existing field/completion flow
```

### Summary lifecycle

```text
Missing summary
  -> Pending (summary extraction requested)
  -> Completed (summary stored)
  -> Failed (safe error stored)
  -> Pending (manual or service retry, if implemented)
```

## Cleanup Guidance

- Existing runtime rows in `ChatSessions`, `ChatMessages`, `ChatSessionFieldValues`, `ChatSessionAiRuns` and future/temporary summary/intake artifacts may be cleaned during implementation with owner approval.
- Cleanup is not a schema migration/backfill.
- UI/services must handle missing related records even if cleanup leaves templates/links intact.
