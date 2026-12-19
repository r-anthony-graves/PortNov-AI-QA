# Data Model: Dashboard sessions

> **UPDATED BY FB-028 (2026-05-13)**: Portal Sessions collected fields now use simple `ChatSessionStructuredDataState`; historical `ChatSessionFieldValues` references are obsolete and must not be used for new dashboard work.
## Existing Runtime Entities

### ChatSession

- `Id`
- `ChatLinkId`
- `ChatTemplateId`
- `OwnerUserId`
- `Status`
- `AiState`
- `StartedUtc`
- `LastActivityUtc`
- `CompletedUtc`
- `CompletionReason`
- Navigation: `ChatTemplate`, `ChatLink`, `Messages`, `FieldValues`, `Attachments`, `Summary`

Usage: source for list rows, owner isolation, status badge, timestamps and detail header.

### ChatMessage

- `Id`
- `ChatSessionId`
- `SenderRole`
- `SequenceNumber`
- `Body`
- `Status`
- `CreatedUtc`
- `MetadataJson`

Usage: read-only transcript ordered by `SequenceNumber` then `CreatedUtc`.

### Collected Fields Source After FB-028

- Runtime collected data is read from simple `ChatSessionStructuredDataState`.
- Detail view `Collected fields` panel renders clean business JSON fields only.
- If current business JSON is missing, pending, failed or unparseable, the panel and list progress show `Unknown`.
- Historical `ChatSessionFieldValues` was removed in FB-028 and is not a valid source for new dashboard work.

### ChatSessionAttachment

- `Id`
- `ChatSessionId`
- `OriginalFileName`
- `ContentType`
- `ByteSize`
- `Status`
- `UploadedUtc`

Usage: attachment count/indicator in list and compact attachment references in detail. Download/open behavior remains owned by FB-009 controller/service.

## New View Models

### ChatSessionDashboardFilterViewModel

- `Status`: nullable combined UI-status filter
- `ChatTemplateId`: nullable Guid
- `DateFrom`: nullable date
- `DateTo`: nullable date
- `Page`: positive integer, default `1`
- `PageSize`: bounded integer, default `25`

Validation:
- invalid enum values are ignored or produce safe model-state feedback without exception
- `DateFrom > DateTo` shows recoverable validation message and does not run a misleading query
- `PageSize` is clamped to approved values

### ChatSessionDashboardIndexViewModel

- `Filters`: `ChatSessionDashboardFilterViewModel`
- `AvailableTemplates`: current user's templates for dropdown
- `Sessions`: list of `ChatSessionDashboardRowViewModel`
- `TotalCount`
- `Page`
- `PageSize`
- `HasPreviousPage`
- `HasNextPage`
- `IsFiltered`

### ChatSessionDashboardRowViewModel

- `SessionId`
- `TemplateTitle`
- `LinkDisplayName`
- `SessionLabel`
- `StatusLabel`
- `StatusCssClass`
- `StartedUtc`
- `LastActivityUtc`
- `CompletedUtc`
- `CollectedFieldsCount`
- `RequiredFieldsCount`
- `MessageCount`
- `AttachmentCount`

### ChatSessionDetailViewModel

- `SessionId`
- `TemplateTitle`
- `LinkDisplayName`
- `StatusLabel`
- `StatusCssClass`
- `StartedUtc`
- `LastActivityUtc`
- `CompletedUtc`
- `SummaryText`
- `Messages`: list of `ChatSessionTranscriptMessageViewModel`
- `Fields`: list of `ChatSessionCollectedFieldViewModel`
- `Attachments`: list of `ChatSessionAttachmentReferenceViewModel`

### ChatSessionTranscriptMessageViewModel

- `SenderRoleLabel`
- `SenderRoleCssClass`
- `Body`
- `CreatedUtc`
- `StatusLabel`

Rendering rules:
- preserve message order
- wrap long text
- do not log/render raw technical metadata by default

### ChatSessionCollectedFieldViewModel

- `Label`
- `Value`
- `StateLabel`
- `ValidationLabel`
- `CollectedUtc`

Rendering rules:
- missing/null value displays an unobtrusive empty marker
- long value wraps inside its container

### ChatSessionAttachmentReferenceViewModel

- `AttachmentId`
- `OriginalFileName`
- `FormattedSize`
- `ContentType`
- `UploadedUtc`
- `DownloadUrl`

## State Mapping

- `ChatSessionStatus.Active` + non-completed AI state -> "Active"
- `ChatSessionStatus.Blocked` or `AiState.Blocked` -> "Blocked"
- `AiState.Completed` or `ChatSessionStatus.CompletedPlaceholder` -> "Completed"
- `ChatSessionStatus.AbandonedPlaceholder` -> "Abandoned"
- `AiState.FailedRecoverable` -> "Needs attention" without technical exception text

## Session Label

MVP list and detail headers use `Session #<short-id>`.

- `<short-id>` is derived from the session identifier in a stable, non-secret way.
- Client names or other personal identifiers are not displayed in list rows.
- Future personalized labels from client context belong to `FB-023`.

## Database Impact

No new schema objects are planned. Existing Database project objects remain source of truth:

- `Database/dbo/Tables/ChatSessions.sql`
- `Database/dbo/Tables/ChatMessages.sql`
- `Database/dbo/Tables/ChatSessionStructuredDataStates.sql`
- `Database/dbo/Tables/ChatSessionAttachments.sql`
- `Database/dbo/Tables/ChatSessionSummaries.sql`

If implementation discovers a missing field/index, pause implementation and update spec/plan before changing `Database`.
