# Contract: Quota Service

## Purpose

Internal application contract for tariff/quota enforcement in `Portal` and future `ChatWebApp` integration. The contract is not a public HTTP API in FB-004.

## Service Interface

```csharp
public interface IQuotaService
{
    Task<QuotaDecision> CheckAsync(
        string userId,
        string quotaKey,
        int requestedQuantity = 1,
        DateTime? occurredAtUtc = null,
        CancellationToken cancellationToken = default);

    Task<QuotaConsumeResult> ConsumeAsync(
        string userId,
        string quotaKey,
        int quantity,
        string sourceType,
        string? sourceId = null,
        DateTime? occurredAtUtc = null,
        CancellationToken cancellationToken = default);

    Task<UserPlanAssignmentResult> AssignPlanAsync(
        string userId,
        string planCode,
        string? assignedByUserId,
        string reason,
        DateTime? effectiveFromUtc = null,
        CancellationToken cancellationToken = default);

    Task<QuotaAdjustmentResult> ResetUsageAsync(
        string userId,
        string quotaKey,
        DateTime periodStartUtc,
        DateTime periodEndUtc,
        string createdByUserId,
        string reason,
        CancellationToken cancellationToken = default);

    Task<QuotaAdjustmentResult> ApplyTemporaryOverrideAsync(
        string userId,
        string quotaKey,
        DateTime periodStartUtc,
        DateTime periodEndUtc,
        int overrideLimit,
        DateTime expiresAtUtc,
        string createdByUserId,
        string reason,
        CancellationToken cancellationToken = default);
}
```

## Decision Rules

- `CheckAsync` never consumes quota.
- `ConsumeAsync` must perform check and consume transactionally.
- `requestedQuantity` and `quantity` must be positive.
- Missing effective user assignment is a configuration/backfill error.
- Missing active plan limit/capability for a checked quota is a configuration error.
- Deactivated plans remain valid for existing assignments until explicit reassignment.
- Temporary override affects effective limit only while active and not expired.
- Reset usage affects calculated counter, not historical events.

## Quota Keys

Initial keys:

- `MonthlyMessages`
- `MonthlyChatLinkSends`
- `MonthlySmsMessages`
- `ActiveChats`
- `Attachments`
- `CampaignContacts`
- `CampaignParallelThreads`

Quota service must not hardcode plan names, but it may validate known quota keys from a central code list that matches Database reference data.

`MonthlyMessages` is the monthly quota for messages inside an opened chat session, including client messages, assistant/operator/system replies, and accepted attachments. Sending a chat link from Portal is tracked separately by `MonthlyChatLinkSends` with source type `ChatLinkSend`.

SMS delivery uses two controls: `SmsSending` remains the plan capability gate, and accepted/submitted SMS sends additionally consume `MonthlySmsMessages` with source type `SmsSend`. An SMS chat-link send also consumes `MonthlyChatLinkSends`; it must not consume `MonthlyMessages`.

## Result Semantics

### QuotaDecision

- `IsAllowed = true`: operation may proceed.
- `IsAllowed = false`: operation must not proceed; caller displays or maps `BlockReason`.
- `BlockReason = LimitReached`: user exceeded quota.
- `BlockReason = CapabilityDisabled`: plan does not include capability.
- `BlockReason = ConfigurationError`: system configuration is invalid; user-facing message should be generic.
- `BlockReason = ConcurrencyConflict`: retry-safe conflict, logged for diagnostics.

## Logging Requirements

Log through Serilog:

- allowed/blocked decision
- successful consume
- plan assignment
- reset usage
- temporary override apply/expire/deactivate
- configuration error
- concurrency conflict

Logs must include internal ids and quota keys but not secrets, tokens, full chat transcripts, raw end-client PII or SQL-template parameter values containing emails.

## Error Handling

- Validation errors return typed failures or throw domain validation exceptions before database writes.
- Configuration errors are logged and surfaced as safe user-facing failure messages by callers.
- Concurrency conflicts must not over-consume quota.
