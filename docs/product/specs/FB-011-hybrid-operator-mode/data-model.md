# Data Model: Hybrid Operator Mode

## Existing Entities Extended

### ChatSession

Represents one client conversation for a chat link/template.

**Existing key fields used**:
- `Id`: session id.
- `OwnerUserId`: owner and operator authorization boundary.
- `Status`: lifecycle (`Active`, `Blocked`, `CompletedPlaceholder`, `AbandonedPlaceholder`).
- `AiState`: AI runtime state (`NotStarted`, `WaitingForProvider`, `Streaming`, `AwaitingClient`, `Completed`, `FailedRecoverable`, `Blocked`).
- `StartedUtc`, `LastActivityUtc`, `UpdatedUtc`: list ordering and online row activity.

**New fields planned**:
- `BotControlState` (`byte`, default `1`): `Active = 1`, `Paused = 2`.
- `BotPausedUtc` (`DateTime?`): when bot was most recently paused.
- `BotPausedByUserId` (`nvarchar(450)?`): Identity user id that paused bot.
- `BotResumedUtc` (`DateTime?`): when bot was most recently resumed.
- `BotResumedByUserId` (`nvarchar(450)?`): Identity user id that resumed bot.

**Validation/constraints**:
- `BotControlState` must be in `(1, 2)`.
- If `BotControlState = Paused`, `BotPausedUtc` and `BotPausedByUserId` must be present.
- `BotResumedUtc/BotResumedByUserId` may be null for never-resumed sessions.
- `Status` remains lifecycle source of truth; pause is only valid for active sessions.

**State transitions**:
- `Active` -> `Paused`: owner clicks `Pause bot`; if an AI response is already streaming, it may finish.
- `Paused` -> `Active`: owner clicks `Resume bot`; future client messages can trigger AI again.
- `Paused` + new client message: append client message, update activity, do not start new AI run.
- Completed/Blocked/Abandoned: pause/resume/manual operator send rejected.

### ChatMessage

Represents immutable transcript item.

**Existing key fields used**:
- `Id`, `ChatSessionId`, `SenderRole`, `SequenceNumber`, `Body`, `Status`, `CreatedUtc`, `AiRunId`.

**New/changed fields planned**:
- Extend `SenderRole` enum/check constraint: `Operator = 4`.

**Validation/constraints**:
- `Body` required and non-blank.
- `SequenceNumber` unique per session.
- Operator message max length uses existing DB-backed `ChatMessage.MaxLength` unless future owner decision creates a separate DB-managed limit.
- Operator messages do not get edit/delete controls.

**Ordering**:
- Transcript order is `SequenceNumber`, then `CreatedUtc` for display fallback.
- Service layer owns sequence allocation and handles race/conflict.

### ChatSessionAiRun

Represents an AI provider attempt.

**FB-011 behavior**:
- No new fields required.
- While `BotControlState = Paused`, new client messages must not create new `ChatSessionAiRun`.
- If an AI run already started before pause, it may complete normally.

## New Application DTO/View Models

### ChatSessionOperatorStateViewModel

Used by Details page and online state updates.

**Fields**:
- `SessionId`
- `SessionLabel`
- `CanPause`
- `CanResume`
- `CanSendOperatorMessage`
- `BotControlStateLabel`
- `BotControlStateCssClass`
- `SafeStatusMessage`

### OperatorMessageInputViewModel

Posted from embedded operator controls.

**Fields**:
- `SessionId` (route or hidden field)
- `Body` (required, trimmed, max existing message length)

**Validation**:
- Authenticated owner only.
- Session must be active and paused.
- Empty/too-long body rejected.
- Direct POST without paused state rejected without transcript change.

### ChatSessionOnlineRowDto

SignalR payload for `Sessions` list row updates.

**Fields**:
- `SessionId`
- `SessionLabel`
- `TemplateTitle`
- `LinkDisplayName`
- `StatusLabel`
- `StatusCssClass`
- `BotControlStateLabel`
- `BotControlStateCssClass`
- `LastActivityUtc`
- `MessageCount`
- `AttachmentCount`
- `CollectedFieldsCount`
- `RequiredFieldsCount`
- `DetailUrl`

**Authorization**:
- Created only after owner filter.
- Sent only to owner group for `OwnerUserId`.

### ChatSessionTranscriptMessageDto

SignalR payload for detail transcript update.

**Fields**:
- `SessionId`
- `MessageId`
- `SenderRole` (`client`, `assistant`, `system`, `operator`)
- `SenderRoleLabel`
- `SenderRoleCssClass`
- `SequenceNumber`
- `Body`
- `StatusLabel`
- `CreatedUtc`

**Privacy/logging**:
- Body is sent to authorized browser clients only.
- Body must not be logged.

### ChatClientTranscriptMessageDto

SignalR payload for the already-open ChatWebApp client transcript.

**Fields**:
- `SessionId`
- `MessageId`
- `SenderRole` (`operator` for FB-011 live delivery)
- `SenderRoleLabel`
- `SenderRoleCssClass`
- `SequenceNumber`
- `Body`
- `CreatedUtc`

**Authorization**:
- Created only after ChatWebApp re-reads the message from MS SQL.
- Sent only to a client session group after existing public session-token validation.
- Request/notification logs must not include `Body`, session token, shared secret or signature.

## SignalR Groups

### Owner Group

**Purpose**: Online `Sessions` list updates for all sessions owned by current user.

**Membership**:
- Authenticated Portal user joins server-derived group after connection.
- Group name is server-only; client does not provide owner id.

**Events**:
- `sessionUpserted`
- `sessionStateChanged`
- `reconnectRequired` if client should refresh snapshot.

### Session Group

**Purpose**: Online detail transcript/operator state updates for one owned session.

**Membership**:
- User requests subscription by session id.
- Server validates `ChatSession.OwnerUserId == current user id`.

**Events**:
- `messageAppended`
- `operatorStateChanged`
- `sessionClosedOrUnavailable`

### ChatWebApp Client Session Group

**Purpose**: Online transcript updates for the public client page already open in ChatWebApp.

**Membership**:
- Client requests subscription by session id and existing session token/context from ChatWebApp.
- ChatWebApp validates the session token server-side before adding the connection to a server-derived group.
- Portal users and owner Identity ids are not exposed to this hub.

**Events**:
- `messageAppended`
- `clientRealtimeWarning`

## Database Project Objects

- `Database/dbo/Tables/ChatSessions.sql`
  - Add `BotControlState`, `BotPausedUtc`, `BotPausedByUserId`, `BotResumedUtc`, `BotResumedByUserId`.
  - Add check/default constraints.
  - Consider index `(OwnerUserId, BotControlState, LastActivityUtc DESC)` only if query plan requires it.
- `Database/dbo/Tables/ChatMessages.sql`
  - Update `CK_ChatMessages_SenderRole` to include `4`.
- `Portal/Data/ApplicationDbContext.cs`
  - Add property config and enum conversions.
- `Portal/Models/ChatSessions/ChatSessionModels.cs`
  - Add enum/property changes.

## Backfill

Existing rows:
- `BotControlState = Active`.
- pause/resume audit fields null.
- existing messages keep current sender role.

No data deletion or transcript mutation is planned.
