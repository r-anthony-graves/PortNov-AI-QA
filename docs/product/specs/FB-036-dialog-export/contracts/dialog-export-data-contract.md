# Data Contract: Dialog Export Files

## Common Rules

- All timestamps are UTC and serialized unambiguously.
- `formatVersion` starts at `1`.
- All file names use safe fixed prefix + UTC timestamp, e.g. `dialog-export-20260518T120000Z.xlsx`.
- No session token hashes, raw attachment storage keys, provider secrets, passwords or raw attachment binaries are exported.
- CSV/XLSX text values must neutralize formula-like input beginning with `=`, `+`, `-`, `@`, tab or carriage return.

## JSON

Content type: `application/json`

Shape:

```json
{
  "formatVersion": "1",
  "generatedUtc": "2026-05-18T12:00:00Z",
  "filters": {
    "chatTemplateId": null,
    "status": null,
    "periodType": "LastActivity",
    "fromUtcDate": "2026-05-01",
    "toUtcDate": "2026-05-18",
    "searchApplied": true
  },
  "sessions": [],
  "messages": [],
  "collectedData": [],
  "attachments": []
}
```

`searchApplied` may be true/false, but raw search text should not be duplicated in diagnostics. If included in the user-requested file for usefulness, it must be HTML/JSON encoded and never logged.

## CSV

Content type: `application/zip`

ZIP entries:

- `Sessions.csv`
- `Messages.csv`
- `CollectedData.csv`
- `Attachments.csv`

Encoding: UTF-8 with BOM unless implementation tests show project-standard consumers handle UTF-8 without BOM reliably.

CSV headers are stable and match table names below.

## XLSX

Content type: `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`

Sheets:

- `Sessions`
- `Messages`
- `CollectedData`
- `Attachments`

Sheets use stable headers and freeze/header styling only if it does not introduce visual regressions or brittle tests.

## PDF

Content type: `application/pdf`

Report structure:

1. Title and generated UTC timestamp.
2. Safe filter summary.
3. One section per session.
4. Session metadata.
5. Summary if available.
6. Collected data if available.
7. Transcript messages in sequence order.
8. Attachment metadata list.

PDF must wrap long transcript text and avoid overlapping text.

## Normalized Tables

### `Sessions`

| Column | Description |
|--------|-------------|
| `SessionId` | GUID |
| `SessionLabel` | UI label, e.g. `Session #abcd1234` |
| `ChatTemplateId` | GUID |
| `ChatTemplateTitle` | Template title |
| `ChatLinkId` | GUID |
| `ChatLinkDisplayName` | Link display name if any |
| `Status` | UI/session status |
| `AiState` | AI state |
| `StartedUtc` | UTC timestamp |
| `LastActivityUtc` | UTC timestamp |
| `CompletedUtc` | UTC timestamp or empty |
| `CompletionReason` | Safe completion reason |
| `MessageCount` | Count |
| `CollectedDataStatus` | Pending/Completed/Failed/Unknown |
| `CollectedDataJson` | Business JSON string |
| `SummaryText` | Summary text if available |
| `SummaryJson` | Summary JSON if available |
| `AttachmentCount` | Count |

### `Messages`

| Column | Description |
|--------|-------------|
| `SessionId` | Parent session GUID |
| `SessionLabel` | Parent session label |
| `MessageId` | GUID |
| `SequenceNumber` | Transcript order |
| `SenderRole` | Client/Assistant/System/Operator |
| `Status` | Message status |
| `CreatedUtc` | UTC timestamp |
| `Body` | Message text |

### `CollectedData`

| Column | Description |
|--------|-------------|
| `SessionId` | Parent session GUID |
| `SessionLabel` | Parent session label |
| `FieldPath` | JSON property path |
| `ValueKind` | JSON kind |
| `Value` | Scalar or compact JSON string |
| `Source` | `BusinessDataJson` or safe diagnostic source |

### `Attachments`

| Column | Description |
|--------|-------------|
| `SessionId` | Parent session GUID |
| `SessionLabel` | Parent session label |
| `AttachmentId` | GUID |
| `OriginalFileName` | Original filename |
| `ContentType` | MIME content type |
| `FileExtension` | Extension |
| `ByteSize` | Size in bytes |
| `Status` | Attachment status |
| `UploadedUtc` | UTC timestamp |
