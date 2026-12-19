# Contract: FB-068 Pre-chat notice for ChatWebApp

## UI Contract

When a public link resolves to chat-ready state and the current public link + `cbl_session` scope has not entered the chat, ChatWebApp renders a standalone notice screen instead of transcript/composer.

Expected visible content:

- Heading: `You are entering AI-assisted chat`
- Chat title: existing template/chat title, fallback `Chat`
- Body: `Information will be shared with the link owner and may be processed by service providers.`
- Legal line: `By entering this chat you also agree to the Terms of service and Privacy Policy`
- Links:
  - `Terms of service` -> public Terms page
  - `Privacy Policy` -> public Privacy page
- Primary button: `Enter Chat`

Required selectors for tests:

- Root: `[data-fb068-pre-chat-notice]`
- Enter form/button: `[data-fb068-enter-chat]`
- Terms link: `[data-fb068-terms-link]`
- Privacy link: `[data-fb068-privacy-link]`
- Active state: `main.chat-shell[data-state='preChatNotice']` or equivalent stable root state

Rendering constraints:

- No `[data-chat-transcript]` while notice is visible.
- No `[data-chat-composer]` while notice is visible.
- No `data-initial-question-url` while notice is visible.
- Notice must fit desktop and mobile viewports without horizontal overflow.
- Existing password gate and unavailable/blocked/completed states keep their current copy and layout.

## Page Handler Contract

### GET public link

`GET /{identifier}`

Behavior:

- Blank identifier redirects to `/Index`, unchanged.
- Existing unavailable states render unchanged.
- Existing password gate renders unchanged before notice.
- Chat-ready state without gate marker renders `preChatNotice`.
- Chat-ready state with gate marker renders existing chat transcript/composer.

No side effects:

- GET notice must not call AI orchestration.
- GET notice must not create transcript turns.
- GET notice must not create attachment records.

### Enter Chat

`POST /{identifier}?handler=Enter`

Requirements:

- Requires antiforgery token.
- Uses existing ChatWebApp session token from `IChatSessionTokenService.GetOrCreateToken`.
- Resolves entry for the requested identifier.
- If entry is chat-ready, writes protected pre-chat marker for public link + current ChatWebApp session token/browser session.
- Redirects to `GET /{identifier}` after successful mark.
- If entry is not chat-ready, does not write marker and returns the existing safe state.

Logging:

- Log sanitized `PreChatNoticeEntered` with state, identifier hash or normalized non-PII-safe identifier handling, and no transcript/message/attachment content.

### Password gate

`POST /{identifier}?handler=Password`

Behavior:

- Wrong password remains existing `passwordGate`.
- Correct password marks existing password-gate/session state as it does today.
- After correct password, if pre-chat marker is absent, render `preChatNotice` instead of transcript/composer.
- If marker already exists for this public link + session token, render existing chat UI.

## Direct Chat Action Guard Contract

The following existing handlers must verify the pre-chat marker before creating side effects:

- `POST /{identifier}?handler=Message`
- `POST /{identifier}?handler=Attachment`
- `POST /{identifier}?handler=MessageStream`
- `POST /{identifier}?handler=InitialQuestionStream`

Missing marker behavior:

- `Message`: return notice page or safe non-destructive page result; do not call `ChatOrchestrationClient.StreamMessageAsync`.
- `Attachment`: if JSON requested, return `accepted=false` with safe message; otherwise return notice page or safe non-destructive page result. Do not call `IChatSessionAttachmentService.UploadAsync`.
- `MessageStream`: return `text/event-stream` with safe error event; do not call `ChatOrchestrationClient.StreamEventsAsync`.
- `InitialQuestionStream`: return `text/event-stream` with safe error event; do not call `ChatOrchestrationClient.StreamInitialQuestionEventsAsync`.

Safe message:

- Suggested user-facing copy: `Enter the chat before sending messages.`
- Logs may use event name `PreChatNoticeRequiredForChatAction` and handler name, but must not include message text, attachment name/content or full session token.

## Legal URL Config Contract

Preferred config:

- `Server:BaseUrl` / `Server__BaseUrl`: non-secret public Portal base URL used by ChatWebApp to link to `/Terms` and `/Privacy`.

Rules:

- If configured, must be absolute HTTP/HTTPS.
- If missing, fallback links may be same-origin `/Terms` and `/Privacy` for same-host deployments.
- Do not use `PortalApi:BaseUrl` for browser-visible legal links because it can be internal.
- If `Server__BaseUrl` is added to ChatWebApp runtime, update `ChatWebApp/.env.example` and `Util/.env.chatwebapp.example` with safe placeholders.

## Test Contract

Backend tests should cover:

- Missing marker converts chat-ready entry to pre-chat notice view state.
- Marker keyed by public link + session token allows chat after `Enter`.
- New session token or different link requires notice again.
- Password success routes to notice before chat when marker missing.
- Direct message/attachment/stream handlers produce no side effects when marker missing.
- Unavailable/blocked/completed states bypass notice.

UI tests in `Portal.UiTests/FB-068-pre-chat-notice.cs` should cover:

- Valid public link first open shows notice copy/title/legal links/button and no transcript/composer.
- Clicking `Enter Chat` opens existing chat UI.
- Refresh after enter in same browser context does not show notice again.
- New browser context sees notice again.
- Password-protected link shows password gate first, then notice, then chat.
- Unknown/unavailable link shows existing safe unavailable state without notice.
- Desktop and mobile notice viewports have no horizontal overflow.
- Terms/Privacy links point to expected public legal pages.
