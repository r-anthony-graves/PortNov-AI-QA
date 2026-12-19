# Research: Chat and SMS message quotas

## Solution 1: Use the existing FB-004 quota ledger

**Decision**: do not add new tables for chat/SMS usage; extend `QuotaKeys.Supported`, seed data and runtime source types over ZZXPH1ZZ/ZZXPH2ZZ.

**Rationale**: FB-004 has already given transactional counter, append-only event ledger, UTC monthly periods, reset/temporary override and common `IQuotaService`, which is registered with Portal and ChatWebApp.

**Alternatives considered**:

- Separate counters in ChatWebApp: Rejected because tariffs and business limits should live on in the MS SQL/Database project and be a single source of truth.
- New usage table for SMS: Rejected because the current model already supports quota key/source type/source id.

## Solution 2: Divide the Meaning of Three Monthly Limits

**Decision**:

- `MonthlyMessages` are only saved elements of communication within an open chat.
- `MonthlyChatLinkSends` - sending chat links from Portal.
- `MonthlySmsMessages` - accepted/submitted SMS sends.

**Rationale**: the user term "Messages per month" should correspond to chat transcript, not Portal actionsending a link. SMS carries a separate cost and must have a numerical limit over capacity.

**Alternatives considered**:

- Leave link-send inside `MonthlyMessages`: Rejected due to ambiguity and inconsistency with the new FB-040 scope.
- SMS segments carrier billing: rejected owner clarification; one accepted SMS-sending = 1 unit.

## Solution 3: source idempotency for use events

**Decision**: For all runtime consumes with persisted source use stable `SourceId`: `ChatMessage.Id`, `ChatSessionAttachment.Id`, `LinkSendAttempt.Id`. `ConsumeAsync` should become idempotency-safe for the same `(UserId, QuotaKey, SourceType, SourceId)`.

**Rationale**: streaming/retry, realtime reconnect and parallel chat paths must not create a repeat usage event in one stored object.

*Implementation note**: preferably add filtered unique index to `Database/dbo/Tables/QuotaUsageEvents.sql`:

```sql
CREATE UNIQUE NONCLUSTERED INDEX [UX_QuotaUsageEvents_Source]
    ON [dbo].[QuotaUsageEvents]([UserId], [QuotaKey], [SourceType], [SourceId])
    WHERE [SourceId] IS NOT NULL;
```

Before schema sync, you need a pre-check for doubles.

## Solution 4: Transactional consume around stored chat artifact

**Decision**: For chat messages/attachments generate entity id in advance, check/write quota and save entity in onedatabase transaction through the general `ApplicationDbContext`. A commission is the boundary after which usage is considered to be actually debited.

**Rationale**: the requirement "not to write off for unsuccessful or unsaved actions" is fulfilled by the rollback of the general transaction; quota check remains the server-side until the visible result.

**Alternatives considered**:

- Save message, then separately debit quota: Rejected due to the risk of saved but unaccounted for message at concurrent limit race.
- Write off quota without source id: Rejected due to retry/double consume risk.

## Solution 5: Mandatory AI response beyond limit

**Decision**: add to quota contract limited overage consume only for `MonthlyMessages` and source type mandatory AIreply. It is valid only when the client message has already been received at the limit limit limit, does not apply to client/operator/attachment/SMS and is obliged to create a client message.use event/counter increment.

**Rationale**: the product owner has selected UX, where the last received client message must receive the correct AI response andnotification and further shipment is blocked. This preserves the integrity of the dialog and makes overage observable in usage.

**Concurrency note: parallel sessions can generate multiple boundary client messages; each has already been received.The message receives no more than one reply/notification AI, and new consumable client/operator/attachment events are blocked after exhaustion.

## Solution 6: no migration for old link-send events

**Decision**: old current-period `QuotaUsageEvents` with `QuotaKey = MonthlyMessages` and `SourceType = LinkSend` do not rewrite or transfer. After FB-040New counters start naturally from scratch: `MonthlyChatLinkSends` does not have old rows, and `MonthlyMessages` post-release counts only new ones.chat source types.

**Rationale**: owner clarification cancelled the transfer; rewriting the audit ledger would have broken history. If necessary, the operating reset/override of FB-004 remains available.

## Decision 7: Free attachments disabled through capability

**Decision**: amend seed/current tariff data: `PlanCapabilities.Attachments` for Free = disabled. Runtime upload also checks `MonthlyMessages` for paid plans before saving attachment metadata/binary.

**Rationale: Capacity is responsible for the availability of the function, and `MonthlyMessages` reflects the consumption of chat artifact. Historical attachments are not removed.

## Solution 8: UI without new navigation

**Decision**: ChatWebApp uses the current inline ZZXPH0ZZ/ZZXPH1ZZ pattern and disabled composer for quota exhaustion. Portal new pages, tabs, sidebar/topbar points do not receive.

**Rationale**: The requirement is limited to runtime block state, not new fare management. UILib review is not required because there is no new layout/navigation pattern.
