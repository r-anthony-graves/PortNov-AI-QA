# Data Model: FB-066 Email Ticket for Technical Support

## Runtime Concept: `SupportTicketDraft`

`SupportTicketDraft` is a server-owned runtime/page-session concept used by the support-chat service while required fields are being collected. It is not persisted until the user has a complete ticket or a rate-limit diagnostic record is needed.

**Fields**:
- `OwnerUserId`: authenticated ASP.NET Core Identity user id.
- `IdentityLogin`: normalized login/email from Identity; user-provided login cannot override it.
- `ProblemDescription`: user-provided description, required, trimmed, max 4000 characters.
- `Criticality`: required normalized enum value `Critical`, `High`, `Medium`, `Low`.
- `ContactMethod`: required enum value `Email` or `Phone`.
- `ContactValue`: required, trimmed, validated against selected method, max 320 characters.
- `CurrentPagePath`: optional sanitized path/title/source summary, max 512 characters.
- `CorrelationId`: generated server-side per ticket flow.
- `IdempotencyKey`: generated server-side per completed submit action/page-session.
- `CreatedUtc`, `UpdatedUtc`: server timestamps.
- `MissingFields`, `InvalidFields`: computed validation state.

**Rules**:
- The server updates the draft from explicit user messages and history; LLM extraction suggestions are treated as untrusted candidates.
- The bot asks at most one targeted follow-up question per turn unless all fields are valid.
- Draft is auto-submitted immediately after the final required field becomes valid.
- MVP has no explicit cancel command; reload/navigation loses unfinished runtime draft.

## Persistent Entity: `SupportTicket`

`SupportTicket` is the durable audit/rate-limit/delivery record. It is owner-scoped and has no read/manage UI in MVP.

**Suggested EF location**:
- `Portal/Models/SupportChat/SupportTicket.cs`
- `Portal/Data/ApplicationDbContext.cs` `DbSet<SupportTicket> SupportTickets`
- Fluent configuration in `OnModelCreating` or local configuration pattern used by surrounding models.

**SQL table**: `Database/dbo/Tables/SupportTickets.sql`

| Column | Type | Required | Notes |
|--------|------|----------|-------|
| `Id` | `UNIQUEIDENTIFIER` | yes | PK, server-generated or `NEWID()` default |
| `OwnerUserId` | `NVARCHAR(450)` | yes | FK to `dbo.AspNetUsers(Id)` |
| `IdentityLogin` | `NVARCHAR(256)` | yes | login/email from authenticated Identity |
| `ProblemDescription` | `NVARCHAR(4000)` | nullable for `RateLimitedRejected` | full ticket description for submitted records |
| `Criticality` | `TINYINT` | nullable for `RateLimitedRejected` | 1 `Critical`, 2 `High`, 3 `Medium`, 4 `Low` |
| `ContactMethod` | `TINYINT` | nullable for `RateLimitedRejected` | 1 `Email`, 2 `Phone` |
| `ContactValue` | `NVARCHAR(320)` | nullable for `RateLimitedRejected` | email/phone contact value |
| `Status` | `TINYINT` | yes | 1 `PendingDelivery`, 2 `Sent`, 3 `DeliveryFailed`, 4 `RateLimitedRejected` |
| `CurrentPagePath` | `NVARCHAR(512)` | no | sanitized path/title summary, no raw HTML |
| `CurrentPageSummary` | `NVARCHAR(1024)` | no | optional sanitized semantic summary, no raw HTML |
| `CorrelationId` | `NVARCHAR(64)` | yes | safe support/debug correlation |
| `IdempotencyKey` | `NVARCHAR(128)` | yes | suppress duplicate completed submit action per owner |
| `TransportKey` | `NVARCHAR(64)` | yes | MVP value `Email`; future transport can add values |
| `RecipientEmail` | `NVARCHAR(320)` | no | support mailbox used for MVP email attempt |
| `ProviderKey` | `NVARCHAR(100)` | no | e.g. `SmtpEmail` or `LocalTest` |
| `ProviderMessageId` | `NVARCHAR(256)` | no | safe provider id/correlation, no secrets |
| `FailureReasonCategory` | `NVARCHAR(128)` | no | safe category such as `ProviderMissing`, `ProviderConfiguration`, `ProviderRejected` |
| `CreatedUtc` | `DATETIME2(7)` | yes | default `SYSUTCDATETIME()` |
| `SubmittedUtc` | `DATETIME2(7)` | no | set before delivery attempt/rate-limit diagnostic |
| `SentUtc` | `DATETIME2(7)` | no | set when provider accepts |
| `FailedUtc` | `DATETIME2(7)` | no | set when provider fails |
| `UpdatedUtc` | `DATETIME2(7)` | yes | update on status transition |

**Constraints/indexes**:
- PK on `Id`.
- FK `OwnerUserId -> AspNetUsers(Id)` with `ON DELETE NO ACTION`.
- Check `Status IN (1,2,3,4)`.
- Check `Criticality IN (1,2,3,4)` when not null.
- Check `ContactMethod IN (1,2)` when not null.
- Check required body/contact fields are present for statuses `PendingDelivery`, `Sent`, `DeliveryFailed`.
- Unique nonclustered index on `(OwnerUserId, IdempotencyKey)`.
- Nonclustered index on `(OwnerUserId, SubmittedUtc DESC, Status)` for rolling 24-hour rate limit.
- Nonclustered index on `(OwnerUserId, CreatedUtc DESC)` for future owner-scoped reads.
- Optional index on `(CorrelationId)` for diagnostics if needed.

## Enums

`SupportTicketCriticality`:
- `Critical = 1`
- `High = 2`
- `Medium = 3`
- `Low = 4`

`SupportTicketContactMethod`:
- `Email = 1`
- `Phone = 2`

`SupportTicketStatus`:
- `PendingDelivery = 1`
- `Sent = 2`
- `DeliveryFailed = 3`
- `RateLimitedRejected = 4`

## Delivery Boundary

`SupportTicketDeliveryRequest`:
- `OwnerUserId`
- `TicketId`
- `CorrelationId`
- `RecipientEmail`
- `Subject`
- `PlainTextBody`
- `TransportKey`

`SupportTicketDeliveryResult`:
- `Accepted`
- `TransportKey`
- `ProviderKey`
- `ProviderMessageId`
- `FailureReasonCategory`
- `SafeUserMessage`

MVP adapter sends `TransportKey = Email` through existing email gateway/provider selection. Future transports should implement the same request/result semantics without changing required user fields or widget placement.

## DB-backed Setting

Seed/update active `ProviderSettings` baseline:

| ProviderKey | SettingKey | ValueType | Value | IsSecretReference |
|-------------|------------|-----------|-------|-------------------|
| `SupportTicket` | `RecipientEmail` | `String` | `artem.oganesyan@gmail.com` | `0` |

The implementation should read it with `ISettingsReader.GetProviderSettingAsync("SupportTicket", "RecipientEmail", optional: false, ...)` or a small typed reader over that method.

## State Transitions

```text
Draft complete
  -> rate limit exceeded
      -> SupportTicket(Status = RateLimitedRejected, no email sent)
  -> within limit
      -> SupportTicket(Status = PendingDelivery, SubmittedUtc set)
      -> provider accepted
          -> Sent, SentUtc set, ProviderKey/ProviderMessageId stored
      -> provider failed/config missing
          -> DeliveryFailed, FailedUtc set, FailureReasonCategory stored
```

## Validation Notes

- Identity login is loaded from authenticated Identity and is never replaced by text typed by the user.
- Email contact validation should use .NET mail-address parsing or an existing project normalizer if appropriate.
- Phone validation should be permissive for US/international numbers, but reject obviously invalid short/random text.
- Criticality synonyms may be accepted in English/Russian, but must normalize to the four canonical values.
- Plain-text email body includes only sanitized current page summary/path, not raw HTML.
- Logs/debug details do not include `ProblemDescription`, full `ContactValue` or `PlainTextBody`.
