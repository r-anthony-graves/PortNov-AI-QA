# Data Model: Deletion of advanced scripts

## Retained Entities

### ChatTemplate

Represents the owner-configured chat template.

Retained fields:

- `Id`
- `OwnerUserId`
- `Title`
- `SystemPrompt`
- `DialogInitiator`
- `OpeningMessage`
- `CompletionMessage`
- `IsArchived`
- `CreatedUtc`
- `UpdatedUtc`

Removed fields/navigation:

- `AdvancedFeaturesEnabled`
- `RequiredFields`
- `ConditionalBranchRules`

Rules:

- New and existing templates are simple prompt templates.
- `SystemPrompt` remains the only user-facing AI behavior configuration for simple chat.
- No template can enable strict collection or conditional branching.

### ChatSession

Represents one public chat run.

Retained relationships:

- `ChatLink`
- `ChatTemplate`
- `Messages`
- `StructuredDataState`
- `Summary`
- `AiRuns`
- `Attachments`

Removed relationship:

- `FieldValues`

Rules:

- Session structured data is derived from simple prompt extraction only.
- No session creates strict field values after FB-028.
- Completion readiness continues to use simple structured state and existing completion flow.

### ChatSessionStructuredDataState

Current simple-mode structured data state.

Retained fields:

- `BusinessDataJson`
- `MissingFieldsJson`
- `IsComplete`
- status/error/timestamps
- `LastClientMessageId`
- `UpdatedByAiRunId`

Rules:

- `BusinessDataJson` is user-facing business JSON and must not include internal metadata.
- `MissingFieldsJson` and `IsComplete` remain internal runtime metadata.
- Portal Sessions displays business fields when parseable and non-empty.
- Portal Sessions displays `Unknown` when the state is missing, pending, failed, unparseable or has no visible business fields.

### ChatSessionSummary

Final summary remains separate from current structured state.

Rules:

- Summary is not the source of current collected fields.
- FB-028 does not add or remove summary storage.

## Removed Entities

### ChatTemplateRequiredField

Remove from:

- C# model and view models
- `ApplicationDbContext` DbSet/configuration
- Portal editor UI
- Chat AI runtime
- Database project table `dbo.ChatTemplateRequiredFields`
- Tests and test fixtures

Data impact:

- Existing rows are deleted by schema removal.
- No backfill/archive required.

### ChatTemplateConditionalBranchRule

Remove from:

- C# model and view models
- `ApplicationDbContext` DbSet/configuration
- `IConditionalBranchRuleService` and implementation
- `ChatsController` branch actions
- Database project table `dbo.ChatTemplateConditionalBranchRules`
- Tests and test fixtures

Data impact:

- Existing rows are deleted by schema removal.
- No backfill/archive required.

### ChatTemplateConditionalBranchRuleField

Remove from:

- C# model
- `ApplicationDbContext`
- Database project table `dbo.ChatTemplateConditionalBranchRuleFields`

Data impact:

- Existing rows are deleted by schema removal.

### ChatSessionFieldValue

Remove from:

- C# model and enum states that only support strict field values
- `ApplicationDbContext` DbSet/configuration
- `ChatSession.FieldValues`
- runtime strict collection services
- dashboard advanced mapping fallback
- Database project table `dbo.ChatSessionFieldValues`
- tests and test fixtures

Data impact:

- Existing rows are deleted by schema removal.
- Simple structured data remains in `ChatSessionStructuredDataStates`.

## Enum / Service Types To Remove Or Simplify

- Remove advanced-only enums if no retained code uses them: `FieldValidationType`, `FieldCriticality`, `ConditionalBranchOperator`, `ChatSessionFieldValueState`, `ChatSessionFieldValidationResult`.
- Remove advanced-only services if no retained code uses them: `FieldExtractionService`, `FieldValidationService`, `CriticalityRetryService`, `ChatSessionFieldStateService`, `ConditionalBranchRuleService`.
- Simplify retained services: `StructuredDataCollectionService`, `CompletionDetectionService`, `ChatPromptBuilder`, `ChatSessionDashboardQueryService`.

## Database Schema Diff

Expected destructive removals:

- Drop table `dbo.ChatSessionFieldValues`
- Drop table `dbo.ChatTemplateConditionalBranchRuleFields`
- Drop table `dbo.ChatTemplateConditionalBranchRules`
- Drop table `dbo.ChatTemplateRequiredFields`
- Drop column `dbo.ChatTemplates.AdvancedFeaturesEnabled`
- Remove related indexes, constraints and FKs with their tables/column
- Remove corresponding `<Build Include=...>` entries from `Database/Database.sqlproj`

Must remain unchanged except incidental dependency cleanup:

- `dbo.ChatTemplates` core prompt/link fields
- `dbo.ChatSessions`
- `dbo.ChatMessages`
- `dbo.ChatSessionStructuredDataStates`
- `dbo.ChatSessionSummaries`
- `dbo.ChatLinks`
- `dbo.ChatSessionAttachments`

## State Transitions

Simple structured state:

```text
No state -> Pending -> Completed
No state -> Pending -> Failed
Completed -> Completed (updated with newer business JSON)
Failed -> Completed (successful retry/recovery)
```

Portal display:

```text
Completed + parseable non-empty business JSON -> render business fields
Missing/Pending/Failed/unparseable/empty -> Unknown
```
