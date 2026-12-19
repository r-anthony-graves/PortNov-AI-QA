# Research: Display attachments in ChatWebApp messages

## Decision: Successful attachment items load from persisted metadata

**Decision**: successful attachment items in ChatWebApp must be built from existing `ChatSessionAttachment` rows with `Status = Available` for the current session, then merged into the visible transcript after reload.

**Rationale**: FB-025 requires reload persistence. FB-009 already stores accepted attachment metadata, so using it avoids synthetic chat-message rows and avoids a Database schema change.

**Alternatives considered**:

- Store attachment as a new `ChatMessage` row: rejected because FB-009 explicitly models attachment metadata separately and no DB schema change is needed for this UX slice.
- Keep attachments client-only: rejected because clarified requirement requires reload persistence for successful uploads.

## Decision: Pending and failed items are UI upload attempts

**Decision**: pending attachment items appear immediately on file selection in the ChatWebApp message list. Failed attempts may remain local UI state and do not need to survive reload unless the server already persisted a failed attachment row.

**Rationale**: a pending item represents an in-flight browser upload rather than durable business data. The user needs immediate feedback and a file-specific failure state, but no retry/delete lifecycle is in scope.

**Alternatives considered**:

- Persist failed attempts: rejected because this would expand data lifecycle, storage cleanup and reporting scope.
- Show only server terminal state after reload: rejected because the spec requires pending state visible during upload.

## Decision: Use progressive-enhanced fetch upload for in-place status

**Decision**: enhance the existing attachment form JavaScript to upload via `fetch` when available, add a pending attachment item, and update that item from the server result. Preserve a safe non-JS fallback via normal form POST/page reload, but remove legacy success text under the input.

**Rationale**: existing text messages already use progressive enhancement and the attachment form currently does a full submit. In-place status needs a stable DOM item that can transition pending -> success/error without blocking text send.

**Alternatives considered**:

- Full page POST only: rejected because it cannot show a true pending state and makes non-blocking composer behavior difficult to verify.
- Introduce a frontend framework: rejected by constitution; vanilla JS is sufficient and matches current code.

## Decision: Merge display ordering by timestamps without changing message sequence

**Decision**: create a display-level transcript item collection ordered by `CreatedUtc` for messages and `UploadedUtc` for attachments, with a deterministic tie-breaker that keeps existing message order stable.

**Rationale**: `ChatMessage.SequenceNumber` applies to messages only. Attachments have `UploadedUtc`; a display collection can combine both for UI without mutating chat message sequence semantics.

**Alternatives considered**:

- Assign attachments synthetic sequence numbers: rejected because it would imply a cross-entity ordering contract not present in the DB.
- Render attachments in a separate block: rejected because the feature requires items directly in the message list.

## Decision: Error text uses safe server message when available

**Decision**: failed attachment items show red error status and the safe server message from `AttachmentUploadResult.SafeMessage`; if absent, use a generic safe text such as `Upload failed.`

**Rationale**: validation/quota failures already produce user-safe messages in FB-009. Reusing them gives specific feedback without exposing storage paths, internal ids or stack traces.

**Alternatives considered**:

- Icon-only failure: rejected during clarification because it is less actionable.
- Raw server error details: rejected for security/privacy and UX reasons.

## Decision: No Database project diff

**Decision**: FB-025 does not add Database objects, EF migrations, columns or business settings.

**Rationale**: all durable data required for reload persistence already exists in FB-009 `ChatSessionAttachments`. The feature is presentation and session-entry composition work.

**Alternatives considered**:

- Add a status/history table for upload attempts: rejected as out of scope and unnecessary for successful reload behavior.
