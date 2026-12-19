# Data Model: Realtime investments in Portal Sessions

## Persistent Entities

### ChatSessionAttachment

Existing persistent entity/table from FB-009.

**Fields used by FB-026**:

- `Id` (`Guid`): unique attachment identifier and idempotency key for UI append.
- `ChatSessionId` (`Guid`): session relation.
- `OriginalFileName` (`string`): sanitized display filename.
- `ContentType` (`string`): normalized content type.
- `ByteSize` (`long`): file size for formatted display.
- `Status` (`ChatSessionAttachmentStatus`): only `Available` attachments are published to Portal UI.
- `UploadedUtc` (`DateTime`): display timestamp and ordering.
- `StoredObjectKey` (`string`): storage lookup key; must not be sent to browser.

**Relationships**:

- Belongs to one `ChatSession`.
- `ChatSession.OwnerUserId` determines Portal owner scope.

**Validation / invariants**:

- Attachment must exist in MS SQL before notification is processed.
- Attachment must match the notification `SessionId`.
- Attachment status must be `Available`.
- Browser payload must not contain `StoredObjectKey`, private paths, session token hash, shared secrets, or raw file content.

## Event / DTO Models

### RealtimeNotificationEvent

Existing internal event payload extended for attachments.

**Fields**:

- `EventType` (`string`): supports existing `SessionStarted`, `ClientMessageAccepted` and new `ClientAttachmentUploaded`.
- `SessionId` (`Guid`): target chat session.
- `MessageId` (`Guid?`): used by existing message events.
- `AttachmentId` (`Guid?`): required when `EventType == "ClientAttachmentUploaded"`.
- `OccurredUtc` (`DateTime`): event timestamp for logging/diagnostics.

**Validation**:

- `ClientAttachmentUploaded` is accepted only when `AttachmentId` is present.
- Invalid/missing event type, missing session, missing attachment, or owner-scope mismatch returns a rejected processing result and does not publish SignalR.

### ChatSessionAttachmentDto

New owner-scoped realtime DTO for Portal browser clients. Name can align with existing view model conventions during implementation.

**Fields**:

- `SessionId` (`Guid`)
- `AttachmentId` (`Guid`)
- `OriginalFileName` (`string`)
- `FormattedSize` (`string`)
- `ContentType` (`string`)
- `UploadedUtc` (`DateTime`)
- `DownloadUrl` (`string`)

**Source**:

- Built by Portal from MS SQL after owner-scope re-read.
- `DownloadUrl` is generated through existing Portal route/action for owner-only attachment download.

## UI State

### Attachment Detail Item

Client-side DOM representation appended to the existing session detail `Attachments` block.

**Stable attributes**:

- Container: existing `[data-fb010-attachments]`; add a feature-specific alias such as `[data-fb026-attachments]` if useful.
- Item: `data-fb026-attachment` and `data-attachment-id="<AttachmentId>"`.

**State transitions**:

1. Detail page starts with DB-backed attachments or empty state.
2. SignalR `attachmentAppended` arrives.
3. Handler verifies `SessionId` matches current detail page and `AttachmentId` is not already present.
4. Empty state is removed if present.
5. Attachment item is appended/prepended consistently with current detail ordering.
6. Refresh returns the same DB-backed attachment list.

## No Schema Changes

FB-026 does not add or alter `Database` objects. If implementation discovers that `ChatSessionAttachments` or EF Core models cannot provide `Id`, `ChatSessionId`, display filename, content type, byte size, `Available` status and `UploadedUtc`, planning must stop and the Database diff must be clarified before implementation.
