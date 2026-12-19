# Contracts: Attachment Endpoints and UI Interactions

## ChatWebApp Upload

**Purpose**: The end client attaches the file to the current chat session via the composer icon button.

**Route shape**: `POST /{identifier}?handler=Attachment`

**Request**:

- `multipart/form-data`
- Antiforgery token from Razor Page form
- Session token cookie from existing chat session flow
- Form field `AttachmentInput.File`

**Server behavior**:

1. Resolve `{identifier}` and session token using existing `IChatSessionService`.
2. Require active chat state where composer is enabled.
3. Validate owner plan capability `Attachments`.
4. Validate size against DB-backed max attachment size.
5. Validate allowlist PDF/JPEG/PNG/DOC/DOCX/HEIC.
6. Store binary under private storage root with server-generated object key.
7. Persist `ChatSessionAttachment` metadata.
8. Return refreshed page or JSON-safe result depending on existing composer enhancement pattern.

**Success UI**:

- File picker closes.
- Chat transcript or composer area shows a short confirmation with sanitized file name.
- Composer remains usable unless existing chat state disables it.

**Error UI**:

- Unsupported type: `This file type is not supported.`
- Too large: `File is too large.`
- Capability disabled: `Attachments are not available for this chat.`
- Storage failure: `We could not upload this file. Please try again.`

## Portal Attachment List

**Purpose**: The session owner sees a temporary minimum list of attachments.

**Route shape**: `GET /ChatSessions/{sessionId}/Attachments` or equivalent owner-only MVC action chosen during implementation to fit existing controllers.

**Authorization**:

- User must be authenticated.
- `ChatSessions.OwnerUserId` must equal current Identity user id.
- If not owner, return forbidden/not found without exposing file metadata.

**Response UI**:

- Portal `_Layout` page/partial with `wrapper wrapper-content`, `ibox`, Bootstrap `table table-striped table-responsive`.
- Columns: file name, content type, size, uploaded UTC/local display, action.
- Empty state: no attachments for this session.
- Action: Font Awesome icon button/link for open/download.

## Portal Download/Open

**Purpose**: owner of downloads/opens a private attachment.

**Route shape**: `GET /ChatSessions/{sessionId}/Attachments/{attachmentId}/Download`

**Authorization**:

- Same owner check as list.
- Attachment must belong to requested session.
- Attachment status must be `Available`.

**Response**:

- Stream file from private storage.
- Use sanitized `OriginalFileName` for download/display headers.
- Do not return private storage path/object key in response body.

**Failure behavior**:

- Missing metadata or missing file: safe not-found/error message and Serilog event.
- Forbidden owner mismatch: forbidden/not found and Serilog warning without file content.

## Test Contract

- `Portal.Tests` covers validation, quota/capability decisions, metadata persistence, owner-only access, path sanitization.
- `Portal.UiTests/FB-009-chat-attachments.cs` covers:
  - upload icon button visible/enabled on allowed session;
  - successful upload visible in Portal temporary list;
  - unsupported type/too-large/capability disabled errors;
  - other user cannot access download/list;
  - empty state and mobile layout.
