# Data Model: Basic ChatWebApp client

## ChatSession

Represents one anonymous client interaction started from a public chat link.

| Field | Type | Rules |
|-------|------|-------|
| Id | uniqueidentifier | Primary key |
| ChatLinkId | uniqueidentifier | Required, FK to `ChatLinks.Id` |
| ChatTemplateId | uniqueidentifier | Required, FK to `ChatTemplates.Id` |
| OwnerUserId | nvarchar(450) | Required, denormalized from template/link owner; FK to `AspNetUsers.Id` |
| SessionTokenHash | nvarchar(128) | Required; hash of browser-session token, never store raw token |
| Status | tinyint | Required: Active=1, Blocked=2, CompletedPlaceholder=3, AbandonedPlaceholder=4 |
| PasswordGatePassed | bit | Required; true for unprotected links after session start and protected links after successful gate |
| StartedUtc | datetime2 | Required |
| LastActivityUtc | datetime2 | Required |
| BlockedUtc | datetime2, null | Set when link deactivation or limit rules block further messages |
| BlockReason | nvarchar(80), null | Safe code such as `LinkInactive`, `LimitReached`, `SingleUseConsumed` |
| ClientUserAgentHash | nvarchar(128), null | Optional diagnostics hash, not raw user agent if not needed |
| CreatedUtc | datetime2 | Required |
| UpdatedUtc | datetime2 | Required |

Relationships:

- `ChatSession.ChatLinkId` references `ChatLinks.Id`.
- `ChatSession.ChatTemplateId` references `ChatTemplates.Id`.
- `ChatSession.OwnerUserId` references `AspNetUsers.Id`.
- `ChatSession` has many `ChatMessage`.

Indexes and constraints:

- Unique `(ChatLinkId, SessionTokenHash)` to make refresh idempotent for a browser session.
- Index `(OwnerUserId, LastActivityUtc DESC)` for future Portal dashboard.
- Index `(ChatTemplateId, LastActivityUtc DESC)`.
- Check `Status IN (1,2,3,4)`.
- Check `PasswordGatePassed IN (0,1)`.

## ChatMessage

Represents one persisted transcript item.

| Field | Type | Rules |
|-------|------|-------|
| Id | uniqueidentifier | Primary key |
| ChatSessionId | uniqueidentifier | Required, FK to `ChatSessions.Id` |
| SenderRole | tinyint | Required: Client=1, System=2, AssistantPlaceholder=3 |
| SequenceNumber | int | Required; monotonically increasing inside session |
| Body | nvarchar(max) | Required; trim-preserved message body within max length |
| Status | tinyint | Required: Accepted=1, Rejected=2, SystemGenerated=3 |
| CreatedUtc | datetime2 | Required |
| MetadataJson | nvarchar(max), null | Optional future-safe metadata; no secrets |

Relationships:

- `ChatMessage.ChatSessionId` references `ChatSessions.Id`.

Indexes and constraints:

- Unique `(ChatSessionId, SequenceNumber)`.
- Index `(ChatSessionId, CreatedUtc)`.
- Check `SenderRole IN (1,2,3)`.
- Check `Status IN (1,2,3)`.
- Check `SequenceNumber > 0`.
- Body length enforced by service using database-backed setting; optional SQL check may enforce an upper hard ceiling if chosen.

## SystemLimit settings

FB-007 reuses the existing database-backed settings pattern.

| LimitKey | Default | Purpose |
|----------|---------|---------|
| `ChatMessage.MaxLength` | 2000 | Maximum accepted text message length |
| `ChatSession.MaxMessages` | 100 | Maximum accepted client messages before safe block |

Rules:

- Runtime reads active settings from DB; no business defaults in appsettings.
- If a setting is missing, startup/service should log configuration error and use only a documented emergency fallback if already accepted by project pattern.

## Enums

- `ChatSessionStatus`: Active=1, Blocked=2, CompletedPlaceholder=3, AbandonedPlaceholder=4.
- `ChatMessageSenderRole`: Client=1, System=2, AssistantPlaceholder=3.
- `ChatMessageStatus`: Accepted=1, Rejected=2, SystemGenerated=3.

## State transitions

```text
No Session
  -> PasswordGateRequired (protected link only, no session yet)
  -> Active (unprotected ready link or successful password gate)

Active
  -> Blocked (link deactivated, link limit reached, max messages reached)
  -> CompletedPlaceholder (reserved for FB-008)
  -> AbandonedPlaceholder (reserved for future inactivity handling)
```

Rules:

- `notFound`, `inactive`, `limitReached`, `error` do not create `ChatSession`.
- Protected link failed password attempt does not create `ChatSession`.
- Successful session start increments `ChatLinks.OpenCount` exactly once for a new `(ChatLinkId, SessionTokenHash)` session.
- Refresh/return to the same session does not increment `OpenCount`.
- When link is deactivated after session start, existing messages remain readable but new messages are rejected and session becomes `Blocked`.
- Static acknowledgement can be stored as `SenderRole=System` with `Status=SystemGenerated` so refresh shows the same transcript without recomputing view-only messages.

## Validation

- Password gate password is required for protected links and never logged.
- Message body is required after trimming whitespace.
- Message body length must be `<= ChatMessage.MaxLength`.
- Message submit requires active session, passed password gate if protected, link still active, and message count below limit.
- Message sequence assignment must be atomic enough to avoid duplicate `SequenceNumber` under repeated submit.
- Public UI must not expose owner id, prompt, required fields, password hash, raw session token or exception details.
