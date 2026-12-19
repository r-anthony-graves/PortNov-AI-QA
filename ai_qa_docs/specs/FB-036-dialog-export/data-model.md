# Data Model: Export of dialogues

## Persistent Data

No new permanent export tables are added. FB-036 reads existing data and adds only seed/business settings.

### Existing `ChatSession`

- **Source**: `Database/dbo/Tables/ChatSessions.sql`, `Portal/Models/ChatSessions/ChatSessionModels.cs`
- **Used fields**: `Id`, `ChatTemplateId`, `ChatLinkId`, `OwnerUserId`, `Status`, `AiState`, `StartedUtc`, `LastActivityUtc`, `CompletedUtc`, `CompletionReason`, `CreatedUtc`, `UpdatedUtc`
- **Relationships**: belongs to `ChatTemplate`, `ChatLink`, `OwnerUser`; has many `ChatMessage`; has one optional `ChatSessionStructuredDataState`; has one optional `ChatSessionSummary`; has many `ChatSessionAttachment`
- **Export role**: root record for filtering, preview and export dataset

### Existing `ChatMessage`

- **Used fields**: `Id`, `ChatSessionId`, `SenderRole`, `SequenceNumber`, `Body`, `Status`, `CreatedUtc`
- **Validation/export rules**: ordered by `SequenceNumber`, then `CreatedUtc`; body included in export files but never logged
- **Export role**: `Messages` normalized table and transcript sections in JSON/PDF

### Existing `ChatSessionStructuredDataState`

- **Used fields**: `ChatSessionId`, `Status`, `BusinessDataJson`, `MissingFieldsJson`, `IsComplete`, `GeneratedUtc`, `UpdatedUtc`
- **Validation/export rules**: `BusinessDataJson` exported as raw JSON in JSON export and flattened top-level properties for `CollectedData` table where possible; invalid historical JSON exports as safe raw string/error marker without crashing file generation
- **Search rule**: not included in text search

### Existing `ChatSessionSummary`

- **Used fields**: `ChatSessionId`, `Status`, `SummaryText`, `SummaryJson`, `MissingInformationJson`, `GeneratedUtc`, `FailedUtc`
- **Export role**: included in JSON/PDF and `Sessions` table summary columns

### Existing `ChatSessionAttachment`

- **Used fields**: `Id`, `ChatSessionId`, `OriginalFileName`, `ContentType`, `FileExtension`, `ByteSize`, `Status`, `UploadedUtc`
- **Export role**: metadata only in `Attachments`; raw file content and stored object keys are not exported

### Existing `PlanCapability`

- **New seed**: `CapabilityKey = DialogExport`
- **Seed values**: Free = disabled, Basic = enabled, Gold = enabled
- **Validation**: active plan assignment and active `PlanCapability` determine access to export generation and enabled UI state

### Existing `SystemLimit`

- **New seed**: `LimitKey = DialogExport.MaxSessions`, `NumericValue = 100`, `Unit = sessions`
- **Validation**: export requests with more than 100 matching sessions are rejected before file generation

## Runtime/View Models

### `DialogExportFilterViewModel`

- `Guid? ChatTemplateId`
- `string? Status`
- `DialogExportPeriodType PeriodType` (`LastActivity`, `Completed`)
- `DateTime? From`
- `DateTime? To`
- `string? Search`
- `DialogExportFormat Format` (`Json`, `Csv`, `Xlsx`, `Pdf`)
- `string? ValidationMessage`

**Rules**:
- `From` and `To` are UTC calendar dates.
- `To` includes the full selected UTC day using exclusive next-day boundary.
- `From > To` is invalid.
- `Search` is trimmed; empty string becomes null.
- Status values map to existing `ChatSessionDashboardStatusMapper` labels where possible.

### `DialogExportIndexViewModel`

- `DialogExportFilterViewModel Filters`
- `IReadOnlyList<SelectListItem> AvailableTemplates`
- `IReadOnlyList<SelectListItem> AvailableStatuses`
- `IReadOnlyList<SelectListItem> PeriodTypes`
- `IReadOnlyList<SelectListItem> Formats`
- `IReadOnlyList<DialogExportPreviewRowViewModel> Sessions`
- `int TotalCount`
- `bool IsEntitled`
- `string? EntitlementMessage`
- `int MaxSessions`

**Rules**:
- If `IsEntitled` is false, preview may be visible as disabled/empty state, but download action is unavailable.
- `TotalCount > MaxSessions` disables download and shows validation/notification.

### `DialogExportPreviewRowViewModel`

- `Guid SessionId`
- `string SessionLabel`
- `string TemplateTitle`
- `string? LinkDisplayName`
- `string StatusLabel`
- `string StatusCssClass`
- `DateTime StartedUtc`
- `DateTime LastActivityUtc`
- `DateTime? CompletedUtc`
- `int MessageCount`
- `int CollectedDataFieldCount`
- `int AttachmentCount`

### `DialogExportPackage`

- `IReadOnlyList<DialogExportSessionRecord> Sessions`
- `IReadOnlyList<DialogExportMessageRecord> Messages`
- `IReadOnlyList<DialogExportCollectedDataRecord> CollectedData`
- `IReadOnlyList<DialogExportAttachmentRecord> Attachments`
- `DialogExportFilterSummary Filters`
- `DateTime GeneratedUtc`
- `string FormatVersion`

**Rules**:
- `Sessions.Count` must be `1..MaxSessions` for generation.
- All records must belong to the same current owner.
- No record contains session token hash, raw attachment storage key, passwords or provider secrets.

## Export Records

### `DialogExportSessionRecord`

- `SessionId`
- `SessionLabel`
- `ChatTemplateId`
- `ChatTemplateTitle`
- `ChatLinkId`
- `ChatLinkDisplayName`
- `Status`
- `AiState`
- `StartedUtc`
- `LastActivityUtc`
- `CompletedUtc`
- `CompletionReason`
- `MessageCount`
- `CollectedDataStatus`
- `CollectedDataJson`
- `SummaryText`
- `SummaryJson`
- `AttachmentCount`

### `DialogExportMessageRecord`

- `SessionId`
- `SessionLabel`
- `MessageId`
- `SequenceNumber`
- `SenderRole`
- `Status`
- `CreatedUtc`
- `Body`

### `DialogExportCollectedDataRecord`

- `SessionId`
- `SessionLabel`
- `FieldPath`
- `ValueKind`
- `Value`
- `Source`

**Rules**:
- Top-level JSON properties become one row each.
- Nested objects/arrays may be serialized as compact JSON in `Value`.
- Invalid JSON produces a single diagnostic-safe row with `Source = InvalidBusinessJson` and no raw exception details.

### `DialogExportAttachmentRecord`

- `SessionId`
- `SessionLabel`
- `AttachmentId`
- `OriginalFileName`
- `ContentType`
- `FileExtension`
- `ByteSize`
- `Status`
- `UploadedUtc`

## State Transitions

Export itself has no persisted lifecycle. Runtime request states:

1. `PreviewReady`: filters valid, result count known.
2. `BlockedByEntitlement`: current user lacks `DialogExport`.
3. `BlockedByValidation`: invalid date/format/search or empty result.
4. `BlockedByLimit`: result count exceeds `DialogExport.MaxSessions`.
5. `Generating`: request accepted and package assembled in memory/response.
6. `Completed`: file response returned.
7. `Failed`: generation failed; user sees safe notification and Serilog receives safe diagnostics.

## Format Rules

- **JSON**: one document with `formatVersion`, `generatedUtc`, `filters`, `sessions`, `messages`, `collectedData`, `attachments`.
- **CSV**: ZIP package with `Sessions.csv`, `Messages.csv`, `CollectedData.csv`, `Attachments.csv`.
- **XLSX**: workbook with sheets `Sessions`, `Messages`, `CollectedData`, `Attachments`.
- **PDF**: human-readable report grouped by session, with transcript and collected data sections; attachment metadata only.

## Validation Summary

- Authenticated Identity user required.
- Owner scope on every query and download.
- `DialogExport` capability required for download.
- Max 100 sessions per export.
- No raw attachment binaries, storage keys, session token hashes or secrets.
- CSV/XLSX cells must neutralize formula-like values.
- Logs and filenames must not include transcript text, collected values or raw search text.
