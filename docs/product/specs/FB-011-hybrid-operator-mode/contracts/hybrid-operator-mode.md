# Contract: Hybrid mode of the operator

## Routes and Pages

### GET `/ChatSessions`

Existing FB-010 list page.

**FB-011 additions**:
- Connects to Portal realtime hub after page load.
- Receives owner-scoped session row upserts.
- Shows compact bot/operator state indicator per row.
- Does not expose row-level pause/resume/send actions.
- On reconnect failure, shows standard Portal warning notification and attempts to recover current snapshot without manual reload.

**Acceptance hooks**:
- `data-fb011-session-list`
- `data-fb011-session-row="<session-id>"`
- `data-fb011-realtime-state`

### GET `/ChatSessions/{sessionId}`

Existing FB-010 detail page.

**FB-011 additions**:
- Embedded operator controls in existing detail layout.
- Realtime transcript updates for client, AI and operator messages.
- Bot state panel with `Pause bot` or `Resume bot`.
- Operator message form enabled only when session is active and bot is paused.

**Acceptance hooks**:
- `data-fb011-operator-panel`
- `data-fb011-pause-bot`
- `data-fb011-resume-bot`
- `data-fb011-operator-message-form`
- `data-fb011-transcript`
- `data-fb011-transcript-message`

## State-changing Actions

All state-changing actions require:
- authenticated Portal user;
- owner check for `sessionId`;
- POST;
- antiforgery validation;
- server-side validation;
- no transcript/body payload in logs.

### POST `/ChatSessions/{sessionId}/PauseBot`

**Preconditions**:
- session belongs to current user;
- session status is active;
- bot is not already paused.

**Result**:
- sets bot control state to paused;
- records paused timestamp/user id;
- does not interrupt already streaming AI response;
- notifies owner/session realtime groups.

**Invalid cases**:
- foreign session: not found/forbidden behavior without data leak;
- completed/blocked/abandoned session: reject with safe message;
- already paused: return current paused state without duplicate mutation.

### POST `/ChatSessions/{sessionId}/ResumeBot`

**Preconditions**:
- session belongs to current user;
- session status is active;
- bot is paused.

**Result**:
- sets bot control state to active;
- records resumed timestamp/user id;
- future client messages can trigger AI again;
- notifies owner/session realtime groups.

### POST `/ChatSessions/{sessionId}/OperatorMessages`

**Input**:
- `Body`: required, trimmed, max existing chat message limit.

**Preconditions**:
- session belongs to current user;
- session status is active;
- bot is paused.

**Result**:
- appends immutable `ChatMessage` with sender role `Operator`;
- updates session `LastActivityUtc`/`UpdatedUtc`;
- notifies Portal detail, Portal list and then calls the protected `ChatWebApp` internal endpoint so the already-open client transcript receives a live update.

**Invalid cases**:
- direct POST while bot active: reject without transcript change;
- empty/too-long body: inline validation or notification;
- concurrent sequence conflict: retry once or return current safe state without duplicate message.

## Internal ChatWebApp Notification Endpoint

### POST `/internal/chat-session-events`

Used only by `ChatWebApp` after it successfully writes session/client-message changes to the shared MS SQL database.

**Authentication**:
- Request must include shared secret or HMAC/signature header configured through environment variables.
- Invalid or missing credentials return `401`/`403`.
- Portal must not log the shared secret, signature or message body.

**Input**:
- `EventType`: `SessionStarted` or `ClientMessageAccepted`.
- `SessionId`: required GUID.
- `MessageId`: optional GUID for message events.
- `OccurredUtc`: event timestamp for diagnostics only.

**Trust boundary**:
- Portal does not trust owner id, message body, status labels or row payload from `ChatWebApp`.
- Portal re-reads `ChatSession`, `ChatMessage` and related display data from MS SQL before publishing SignalR events.
- If the session/message is missing or no longer active, Portal logs a safe warning and returns a non-secret safe result.

**Results**:
- `202 Accepted` when event is accepted for processing/publish.
- Safe error response for invalid event type or invalid identifiers.
- No transcript body in response.

## Internal Portal Notification Endpoint in ChatWebApp

### POST `/internal/operator-message-events`

Used only by `Portal` after it successfully writes an operator message to the shared MS SQL database.

**Authentication**:
- Request must include `ChatWebAppRealtime__SharedSecret`-based shared secret or HMAC/signature header.
- Invalid or missing credentials return `401`/`403`.
- ChatWebApp must not log the shared secret, signature or message body.

**Input**:
- `EventType`: `OperatorMessageAccepted`.
- `SessionId`: required GUID.
- `MessageId`: required GUID for the operator message.
- `OccurredUtc`: event timestamp for diagnostics only.

**Trust boundary**:
- ChatWebApp does not trust message body, display labels, session token or transcript payload from `Portal`.
- ChatWebApp re-reads `ChatSession` and `ChatMessage` from MS SQL, validates the message belongs to the session and has sender role `Operator`, then maps the safe client transcript payload.
- If the session/message is missing or no longer client-visible, ChatWebApp logs a safe warning and returns a non-secret safe result.

**Results**:
- `202 Accepted` when event is accepted for processing/publish.
- Safe error response for invalid event type, invalid identifiers or unauthorized signature.
- No transcript body in response.

## Portal SignalR Hub

### Hub path

`/hubs/chat-sessions`

### Client-to-server methods

`SubscribeSession(sessionId)`
- Validates current user owns session.
- Adds connection to server-derived session group.
- Returns current operator state and recent transcript snapshot metadata.

`UnsubscribeSession(sessionId)`
- Removes connection from session group.

### Server-to-client events

`sessionUpserted(payload: ChatSessionOnlineRowDto)`
- Sent to owner group.
- Adds/updates a row in `Sessions`.

`sessionStateChanged(payload: ChatSessionOperatorStateViewModel)`
- Sent to owner and session groups.
- Updates bot/operator state in list and detail.

`messageAppended(payload: ChatSessionTranscriptMessageDto)`
- Sent to session group.
- Appends message to transcript if not already present.

`sessionActivityChanged(payload: ChatSessionOnlineRowDto)`
- Sent to owner group.
- Updates last activity/status/message count.

`realtimeWarning(payload)`
- Sent to affected connection/group for recoverable issues.

## ChatWebApp SignalR Hub

### Hub path

`/hubs/client-chat-sessions`

### Client-to-server methods

`SubscribeClientSession(sessionId, sessionToken)`
- Validates the public client session token using existing ChatWebApp session validation rules.
- Adds the connection to a server-derived client session group.
- Returns current transcript metadata needed for idempotent append behavior.

`UnsubscribeClientSession(sessionId)`
- Removes connection from the server-derived client session group.

### Server-to-client events

`messageAppended(payload: ChatClientTranscriptMessageDto)`
- Sent to the client session group.
- Appends an operator message to the ChatWebApp transcript if not already present.

`clientRealtimeWarning(payload)`
- Sent to affected client connection/group for recoverable reconnect or authorization issues.

## ChatWebApp Transcript Contract

ChatWebApp must render `ChatMessageSenderRole.Operator` distinctly from `Client`, `Assistant` and `System`.

**Required behavior**:
- Operator message appears in chronological transcript order.
- Operator message appears in an already-open ChatWebApp transcript through the ChatWebApp SignalR hub without manual reload.
- Operator message is not editable/deletable.
- Client input remains enabled while Portal bot state is paused if session status is active.
- Client messages sent while paused are saved and shown, but do not trigger new AI replies.

## Error and Empty States

- No messages: existing FB-010 empty transcript state remains.
- Realtime disconnected: standard Portal notification stack warning and reconnect indicator.
- Completed/blocked/abandoned: controls hidden or disabled with safe state message.
- Unauthorized/foreign session: not found/forbidden without session metadata leak.
