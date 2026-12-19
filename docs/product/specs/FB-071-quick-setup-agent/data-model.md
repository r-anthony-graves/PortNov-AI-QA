# Data Model: Quick Setup agent

## Overview

Quick Setup creates ordinary existing artifacts:

- `ChatTemplate`
- optional `Calendar`
- optional `ChatTemplateCalendarSetting`
- default `ChatLink`

New persistent entities are only for Quick Setup analysis history and do not replace existing artifact models.

## QuickSetupConversation

Purpose: one visible Quick Setup page visit/conversation for an owner. It is persisted for indefinite internal product analysis and is never used to resume the user's UI session.

### Fields

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `Id` | `uniqueidentifier` / `Guid` | Yes | Primary key, default `newid()` in SQL. |
| `OwnerUserId` | `nvarchar(450)` / `string` | Yes | FK to `AspNetUsers.Id`; every query is owner-scoped. |
| `Status` | `nvarchar(40)` / enum string | Yes | `Started`, `AwaitingUserInput`, `AwaitingCalendarName`, `AwaitingConfirmation`, `Finalizing`, `Completed`, `Failed`, `Blocked`, `Abandoned`. |
| `SourceType` | `nvarchar(40)` / enum string | Yes | `None`, `SystemTemplate`, `CustomDescription`. |
| `SelectedSystemPromptTemplateId` | `uniqueidentifier` | No | FK/reference to selected `SystemPromptTemplates.Id`; nullable because template may not be selected. |
| `SelectedSystemPromptTemplateLabel` | `nvarchar(300)` | No | Snapshot label such as `Domain - Description`. |
| `SelectedSystemPromptTemplateBodySnapshot` | `nvarchar(max)` | No | Snapshot of selected System Template body for analysis and reproducibility. |
| `ModelName` | `nvarchar(120)` | No | Effective Quick Setup agent model for custom inference; selected-template deterministic flow may still store configured model for diagnostics. |
| `CalendarIntentDetected` | `bit` | Yes | Default `0`; set when clear calendar intent exists. |
| `CalendarName` | `nvarchar(160)` | No | Raw accepted calendar name after trim/validation. |
| `DraftTemplateJson` | `nvarchar(max)` | No | Validated draft artifact payload before confirmation. |
| `SetupSummaryJson` | `nvarchar(max)` | No | Summary shown for confirmation, including selected/custom source, calendar flag/name and default link parameters. |
| `ConfirmationToken` | `nvarchar(120)` | No | Server-generated nonce/idempotency token for final confirmation action. |
| `ConfirmedUtc` | `datetime2(7)` | No | Set when user confirms artifact creation. |
| `CreatedChatTemplateId` | `uniqueidentifier` | No | Nullable FK/reference to `ChatTemplates.Id`. |
| `CreatedCalendarId` | `uniqueidentifier` | No | Nullable FK/reference to `Calendars.Id`. |
| `CreatedChatLinkId` | `uniqueidentifier` | No | Nullable FK/reference to `ChatLinks.Id`. |
| `PublicUrlSnapshot` | `nvarchar(600)` | No | Public URL shown to user after successful link creation. |
| `FailureCode` | `nvarchar(120)` | No | Safe machine-readable failure/block code. |
| `FailureMessageSafe` | `nvarchar(500)` | No | User/log-safe message; not raw LLM transcript. |
| `StartedUtc` | `datetime2(7)` | Yes | Default `sysutcdatetime()`. |
| `LastTurnUtc` | `datetime2(7)` | No | Updated when a message/selection/finalization action completes. |
| `CompletedUtc` | `datetime2(7)` | No | Set only for successful finalization. |
| `AbandonedUtc` | `datetime2(7)` | No | Set when a fresh GET abandons an older non-terminal conversation or explicit abandon endpoint succeeds. |
| `CreatedUtc` | `datetime2(7)` | Yes | Default `sysutcdatetime()`. |
| `UpdatedUtc` | `datetime2(7)` | Yes | Default `sysutcdatetime()`. |
| `RowVersion` | `rowversion` | Yes | Optimistic concurrency. |

### Relationships

- `OwnerUserId` -> `AspNetUsers.Id`, no cross-owner access.
- `SelectedSystemPromptTemplateId` -> `SystemPromptTemplates.Id`, nullable and `NO ACTION`.
- `CreatedChatTemplateId` -> `ChatTemplates.Id`, nullable and `NO ACTION`.
- `CreatedCalendarId` -> `Calendars.Id`, nullable and `NO ACTION`.
- `CreatedChatLinkId` -> `ChatLinks.Id`, nullable and `NO ACTION`.
- One `QuickSetupConversation` has many `QuickSetupConversationMessages`.

### Indexes and constraints

- Primary key `PK_QuickSetupConversations`.
- `IX_QuickSetupConversations_Owner_Status_StartedUtc` on `OwnerUserId`, `Status`, `StartedUtc DESC`.
- `IX_QuickSetupConversations_Model_Status_StartedUtc` on `ModelName`, `Status`, `StartedUtc DESC`.
- `IX_QuickSetupConversations_SelectedSystemTemplate` on `SelectedSystemPromptTemplateId` where not null.
- Check constraint for allowed `Status`.
- Check constraint for allowed `SourceType`.
- Check constraint: if `Status = 'Completed'`, `CreatedChatTemplateId`, `CreatedChatLinkId`, `CompletedUtc` and `PublicUrlSnapshot` must be non-null.
- Check constraint: if `CalendarIntentDetected = 1` and `Status = 'Completed'`, `CreatedCalendarId` must be non-null.

### State transitions

```text
Started
  -> AwaitingUserInput
  -> AwaitingCalendarName
  -> AwaitingConfirmation
  -> Finalizing
  -> Completed
```

Allowed failure/exit transitions:

```text
Started/AwaitingUserInput/AwaitingCalendarName/AwaitingConfirmation -> Abandoned
AwaitingUserInput/AwaitingCalendarName/AwaitingConfirmation/Finalizing -> Failed
AwaitingConfirmation/Finalizing -> Blocked
Finalizing -> Completed
```

Rules:

- Fresh `GET /QuickSetup` starts a new visible conversation and marks previous non-terminal owner conversations as `Abandoned`.
- No artifacts are created before `ConfirmedUtc` is set.
- A completed conversation is immutable except internal correction of safe failure/status metadata is not expected.
- Raw messages remain indefinitely even when created artifacts are later edited, archived or deleted through ordinary UI.

## QuickSetupConversationMessage

Purpose: one persisted raw user/assistant/system message or in-chat action event inside a Quick Setup conversation.

### Fields

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `Id` | `uniqueidentifier` / `Guid` | Yes | Primary key, default `newid()` in SQL. |
| `ConversationId` | `uniqueidentifier` | Yes | FK to `QuickSetupConversations.Id`. |
| `SequenceNumber` | `int` | Yes | 1-based order inside conversation. |
| `SenderRole` | `nvarchar(40)` / enum string | Yes | `Assistant`, `User`, `System`, `Tool`. |
| `MessageKind` | `nvarchar(40)` / enum string | Yes | `Initial`, `TemplateList`, `TemplateSelection`, `UserText`, `AgentReply`, `CalendarName`, `SetupSummary`, `Confirmation`, `FinalLink`, `Error`, `Status`. |
| `Body` | `nvarchar(max)` | Yes | Full raw message/action text, without PII replacement/masking/redaction/summarization. |
| `MetadataJson` | `nvarchar(max)` | No | Structured metadata such as template id, option list snapshot, summary payload, artifact ids, safe failure codes. |
| `ModelName` | `nvarchar(120)` | No | Effective model for assistant inference message, where applicable. |
| `TurnStartedUtc` | `datetime2(7)` | No | For LLM or finalization turn timing. |
| `TurnCompletedUtc` | `datetime2(7)` | No | For LLM or finalization turn timing. |
| `DurationMs` | `int` | No | Optional bounded timing metric. |
| `CreatedUtc` | `datetime2(7)` | Yes | Default `sysutcdatetime()`. |

### Relationships and constraints

- `ConversationId` -> `QuickSetupConversations.Id` with cascade delete only if an internal admin/database maintenance process explicitly deletes the parent. No automatic purge is planned.
- Unique index `UX_QuickSetupConversationMessages_Conversation_Sequence` on `ConversationId`, `SequenceNumber`.
- Index `IX_QuickSetupConversationMessages_Conversation_CreatedUtc` on `ConversationId`, `CreatedUtc`.
- Check constraints for allowed `SenderRole`, allowed `MessageKind`, positive `SequenceNumber`, nonblank `Body`.

## Existing artifacts used by finalization

### ChatTemplate

Created through the existing quota-safe Chat Template creation path. Required fields:

- `Title`
- `SystemPrompt`
- `DialogInitiator`
- `OpeningMessage`
- `CompletionMessage`

Rules:

- `SystemPrompt` must be nonblank and compatible with simple prompt markers.
- Created template is owned by current user.
- Created template appears in normal `Chat Templates` list and remains editable by existing editor.
- Quick Setup must not create an alternate template table/schema/edit path.

### Calendar

Created only when calendar intent is detected and after user provides a valid `Calendar name` and confirms setup summary.

Rules:

- Use `CalendarSettingsService.BuildCreateModel()` defaults.
- Override only `Name`.
- User can later edit settings in `Calendars`.

### ChatTemplateCalendarSetting

Created only for calendar-backed setup.

Rules:

- Use existing `ChatTemplateCalendarSettingsService.SaveAsync`.
- `EventTitle` is derived from generated/selected Chat Template title.
- The setting must reference the created Chat Template and created active Calendar.

### ChatLink

Created after successful Chat Template creation using existing `ChatLinkService.CreateAsync`.

Default request:

- `IdentifierType = Random`
- `UsageMode = Reusable`
- `OpenLimit = null`
- `PasswordProtected = false`
- selected server is existing configured/default active server
- `IsActive = true`

The final assistant response shows `PublicUrlSnapshot` built from the created link/server behavior.

## Validation and retention

- Raw transcript bodies are intentionally retained indefinitely for internal product analysis.
- No automatic purge/anonymization/backfill job is planned.
- Serilog/runtime debug/metrics must not duplicate raw transcript bodies.
- Ordinary Portal users do not get a transcript analysis list or resume UI in FB-071.
