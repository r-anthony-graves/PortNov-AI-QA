# Data Model: Chat and SMS message quotas

## Existing Entities

### PlanLimit

**Appointment**: The numerical tariff limit.

**Keys to FB-040**:

- `MonthlyMessages`: The monthly limit of stored elements of communication within an open chat.
- `MonthlyChatLinkSends`: The monthly limit for sending chat links from Portal.
- `MonthlySmsMessages`: The monthly limit of accepted/submitted SMS sends.

**Baseline values**:

| Plan | MonthlyMessages | MonthlyChatLinkSends | MonthlySmsMessages |
|------|-----------------|----------------------|--------------------|
| Free | 10 | 10 | 0 |
| Basic | 50 | 50 | 50 |
| Gold | 100 | 100 | 200 |

**Rules**:

- Runtime is not hardcode or planned values outside of seed/test data.
- The missing active `PlanLimit` for the checked quota key is configuration error.
- Monthly period: calendar month UTC `[first day 00:00, next month first day 00:00)`.

### PlanCapability

**Keys to FB-040**:

- `Attachments`: Free = disabled, Basic/Gold = enabled.
- `SmsSending`: Free = disabled, Basic/Gold = enabled.

**Rules**:

- Attachment upload first checks capacity `Attachments`, then the flow rate `MonthlyMessages`.
- SMS send first checks capacity `SmsSending`, then quantity limit `MonthlySmsMessages`.
- Historical attachments are not deleted when Free Ability is disabled.

### QuotaUsageCounter

**Appointment**: use aggregate by `(UserId, QuotaKey, PeriodStartUtc, PeriodEndUtc)`.

**Changes to FB-040**:

- New rows appear for `MonthlyChatLinkSends` and `MonthlySmsMessages`.
- `MonthlyMessages.UsedQuantity` may exceed the effective limit only because of agreed mandatory AI responses beyond the limit.

### QuotaUsageEvent

**Appointment**: append-only audit ledger of quota flow.

**Source types FB-040**:

| QuotaKey | SourceType | SourceId |
|----------|------------|----------|
| `MonthlyMessages` | `ChatClientMessage` | `ChatMessage.Id` |
| `MonthlyMessages` | `ChatAssistantMessage` | `ChatMessage.Id` |
| `MonthlyMessages` | `ChatAssistantMandatoryReply` | `ChatMessage.Id` |
| `MonthlyMessages` | `ChatOperatorMessage` | `ChatMessage.Id` |
| `MonthlyMessages` | `ChatSystemMessage` | `ChatMessage.Id` |
| `MonthlyMessages` | `ChatAttachment` | `ChatSessionAttachment.Id` |
| `MonthlyChatLinkSends` | `ChatLinkSend` | `LinkSendAttempt.Id` |
| `MonthlySmsMessages` | `SmsSend` | `LinkSendAttempt.Id` or provider/local SMS attempt id |

**Rules**:

- `Quantity = 1` for each chat message, attachment, chat link send and accepted SMS send.
- For the same non-null source, `(UserId, QuotaKey, SourceType, SourceId)` consume must be idempotent.
- Blocked, invalid, provider-rejected-before-accepted or unsaved actions do not create a usage event.
- Old events with `QuotaKey = MonthlyMessages` and `SourceType = LinkSend` remain audit history.

**Database index recommendation**:

Add filtered unique index if pre-check does not find duplicate source ids:

```sql
CREATE UNIQUE NONCLUSTERED INDEX [UX_QuotaUsageEvents_Source]
    ON [dbo].[QuotaUsageEvents]([UserId] ASC, [QuotaKey] ASC, [SourceType] ASC, [SourceId] ASC)
    WHERE [SourceId] IS NOT NULL;
```

## Runtime Entities

### ChatSession

**FB-040 usage**:

- A new active session is created only if the opening/initial message to be saved at start can be covered by `MonthlyMessages`.
- If `MonthlyMessages` is already depleted before launch, active session and opening/initial message are not created; ChatWebApp receives safe exhausted message.
- Existing session at quota exhaustion is translated into blocked/non-sending state or equivalent persisted state so that all parallel tabs/sessions see the lock.

### ChatMessage

**FB-040 usage**:

- Client, assistant, operator and system-generated transcript messages use `MonthlyMessages`.
- `SourceId` = `ChatMessage.Id`, generated prior to consume/save transaction.
- The last permitted client message may result in one `ChatAssistantMandatoryReply` over the limit.

### ChatSessionAttachment

**FB-040 usage**:

- Upload on Free is blocked by `Attachments`.
- Upload on Basic/Gold requires `MonthlyMessages` and after successfully saving attachment metadata/binary consumes 1 unit.
- `SourceId` = `ChatSessionAttachment.Id`.

### LinkSendAttempt

**FB-040 usage**:

- Email/SMS sending a chat link consumes `MonthlyChatLinkSends`, not `MonthlyMessages`.
- SMS transport additionally checks `SmsSending` and `MonthlySmsMessages`.
- `QuotaUsageEventId` may continue to refer to the main send quota event; if you want to store both event ids for SMS and link-send, this requires a separate minimum schema decision in implementation tasks.

## Seed/Data Changes

`Database/dbo/PostDeployment/SeedSettings.sql` shall:

- add `MonthlyChatLinkSends` for Free=10, Basic=50, Gold=100
- add `MonthlySmsMessages` for Free=0, Basic=50, Gold=200
- Change Free `Attachments` to disabled
- leave Basic/Gold `Attachments` and `SmsSending` enabled.

## Migration/Backfill Policy

- EF migrations are not used.
- Transfer of old `MonthlyMessages` usage from `LinkMessageDeliveryService` is not performed.
- Before remote schema sync, pre-check on duplicate non-null source ids if a unique filtered index is added.
- After sync check the rows in `PlanLimits`, `PlanCapabilities`, the safety of old `QuotaUsageEvents` and no removal attachments.
