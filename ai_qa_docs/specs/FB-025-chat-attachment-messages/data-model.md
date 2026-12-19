# Data Model: Display attachments in ChatWebApp messages

## Existing Entity: ChatSessionAttachment

FB-025 reuses the FB-009 metadata entity without schema changes.

| Field | Usage in FB-025 |
|-------|-----------------|
| Id | Stable attachment identifier for DOM/test attributes if needed; not shown as technical id. |
| ChatSessionId | Filters attachments to the current public session. |
| OriginalFileName | Display filename in the attachment message item. |
| ContentType | Optional display/accessibility metadata; not required as visible text. |
| ByteSize | Optional display metadata; not required for MVP inline item unless existing pattern uses it. |
| Status | Only `Available` attachments are rendered after reload. |
| UploadedUtc | Timestamp used to merge attachment item into transcript display order. |

## View Model: ChatTranscriptItem

Display-level item used by ChatWebApp to render both text messages and attachments in one message list.

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| Kind | enum/string | Yes | `Message` or `Attachment`. |
| SenderRole | `ChatMessageSenderRole` | Yes for messages; default client for attachments | Attachments are client-originated. |
| SequenceNumber | int? | For messages | Preserve existing message sequence; attachments do not need DB sequence. |
| SortUtc | DateTime | Yes | `ChatMessage.CreatedUtc` or `ChatSessionAttachment.UploadedUtc`. |
| Body | string | For messages | Existing message text. |
| AttachmentId | Guid? | For persisted attachments | Not rendered as raw text; can support DOM ids/test hooks. |
| FileName | string? | For attachments | Sanitized filename from `OriginalFileName`. |
| AttachmentStatus | enum/string | For attachments | `Pending`, `Uploaded`, `Failed`. Persisted reload items use `Uploaded`. |
| SafeMessage | string? | For failed attachments | Safe user text only, never internal details. |

## Client-Side Temporary Item: PendingAttachmentItem

Temporary browser-side state created when a file is selected.

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| ClientUploadId | string | Yes | Generated in browser to find and update the DOM item. |
| FileName | string | Yes | Browser file name displayed safely via `textContent`. |
| Status | string | Yes | `pending`, then `uploaded` or `failed`. |
| SafeMessage | string? | For failed state | Server safe message or generic fallback. |

## State Transitions

```text
File selected
  -> Pending client item appended to transcript
  -> Uploaded item after accepted server response
  -> Failed item after rejected/failed response with safe message

Page reload
  -> Uploaded persisted item rebuilt from ChatSessionAttachment(Status=Available)
  -> Failed local item disappears unless a future feature persists failed attempts
```

## Validation Rules

- Only `ChatSessionAttachmentStatus.Available` persisted attachments are rendered after reload.
- Attachment filename is always rendered as text, not HTML.
- UI must not expose `StoredObjectKey`, private storage root, stack traces, internal ids, provider details or secrets.
- Pending upload must not disable the normal message input or Send button while the chat remains active.
- Long filenames must wrap or truncate without horizontal overflow at 390px mobile viewport.

## Relationships

- `ChatTranscriptItem(Attachment)` is derived from `ChatSessionAttachment` and belongs to the current `ChatSession`.
- `ChatTranscriptItem(Message)` is derived from existing `ChatMessage`.
- No new FK or table is introduced.
