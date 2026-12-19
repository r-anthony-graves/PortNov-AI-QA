# Contract: FB-040 Quota Runtime

## Purpose

Internal runtime contract for enforcing chat message, chat-link-send and SMS quotas. This contract extends the FB-004 `IQuotaService` contract and is not a public HTTP API.

## Quota Keys

`Portal.Services.Quotas.QuotaKeys` must include:

```csharp
public const string MonthlyMessages = "MonthlyMessages";
public const string MonthlyChatLinkSends = "MonthlyChatLinkSends";
public const string MonthlySmsMessages = "MonthlySmsMessages";
public const string Attachments = "Attachments";
```

`Supported` must include the new keys so check/consume/reset/override do not reject them as validation errors.

## Consume Semantics

### Normal consume

For persisted runtime artifacts:

1. Generate the source entity id before writing.
2. Begin a database transaction on the shared `ApplicationDbContext`.
3. Call quota check/consume with stable `SourceType` and `SourceId`.
4. Save the source entity.
5. Commit once both quota usage and source entity are valid.

If any step fails, rollback must prevent both the source entity and the quota usage from being committed.

### Idempotency

When `SourceId` is not null, repeated consume for the same `(UserId, QuotaKey, SourceType, SourceId)` must not increment `QuotaUsageCounter` twice. The result may return the existing `QuotaUsageEvent.Id`.

### Mandatory AI reply overage

The implementation may extend `IQuotaService` with a narrowly scoped method, for example:

```csharp
Task<QuotaConsumeResult> ConsumeAcceptedOverageAsync(
    string userId,
    string quotaKey,
    int quantity,
    string sourceType,
    string sourceId,
    string overageReason,
    DateTime? occurredAtUtc = null,
    CancellationToken cancellationToken = default);
```

Rules:

- Allowed only for `quotaKey = MonthlyMessages`.
- Allowed only for the mandatory AI reply that completes an already accepted boundary client message.
- Must increment counter and append `QuotaUsageEvent`.
- Must be idempotent by source id.
- Must not be used for client messages, operator messages, attachments, SMS or chat-link-send.

## Runtime Source Types

| Scenario | QuotaKey | SourceType | SourceId |
|----------|----------|------------|----------|
| Client message | `MonthlyMessages` | `ChatClientMessage` | `ChatMessage.Id` |
| AI reply | `MonthlyMessages` | `ChatAssistantMessage` | `ChatMessage.Id` |
| Mandatory AI reply over limit | `MonthlyMessages` | `ChatAssistantMandatoryReply` | `ChatMessage.Id` |
| Operator message | `MonthlyMessages` | `ChatOperatorMessage` | `ChatMessage.Id` |
| Opening/completion/system message | `MonthlyMessages` | `ChatSystemMessage` | `ChatMessage.Id` |
| Attachment upload | `MonthlyMessages` | `ChatAttachment` | `ChatSessionAttachment.Id` |
| Portal sends chat link | `MonthlyChatLinkSends` | `ChatLinkSend` | `LinkSendAttempt.Id` |
| SMS send accepted/submitted | `MonthlySmsMessages` | `SmsSend` | `LinkSendAttempt.Id` or SMS attempt id |

## Chat Session Contract

### Start/open chat

- If a new active session would create an opening/initial assistant message, `MonthlyMessages` must allow that message before session commit.
- If `MonthlyMessages` is already exhausted, runtime must not create an active session or opening/initial message.
- ChatWebApp returns a safe exhausted state/message.

### Client message

- Empty/invalid messages are rejected before quota usage.
- Valid client message requires normal `MonthlyMessages` consume.
- When accepted at the limit boundary, the message may trigger one mandatory AI reply overage.
- After the mandatory AI reply, ChatWebApp must show the service limit exhausted notification and disable further sends.

### AI reply and completion message

- Normal AI replies consume `MonthlyMessages`.
- Completion/system-generated messages also consume `MonthlyMessages`.
- If quota is exhausted and there is no accepted boundary client message requiring closure, no new assistant/system message is saved.

### Operator message

- Operator message in paused bot mode consumes `MonthlyMessages`.
- If quota is exhausted, Portal rejects the action and ChatWebApp clients subscribed to the session must receive/observe the blocked state.

### Attachments

- Check `Attachments` capability first.
- Check/consume `MonthlyMessages` before committing attachment metadata/binary.
- On Free, reject with the existing safe attachment message; no attachment metadata/binary and no usage event.

## Link Send and SMS Contract

### Chat-link send

- Replace `QuotaKeys.MonthlyMessages` usage in `LinkMessageDeliveryService` with `QuotaKeys.MonthlyChatLinkSends`.
- User-facing copy and diagnostics must refer to chat-link-send quota, not open-chat messages.
- Old `SourceType = LinkSend` events under `MonthlyMessages` remain audit history.

### SMS send

- For `Transport = Sms`, check `SmsSending` capability and `MonthlySmsMessages`.
- One accepted/submitted SMS send consumes exactly 1 `MonthlySmsMessages`.
- Carrier segment count does not affect quantity.
- Provider/local validation failures before accepted/submitted state do not consume SMS quota.
- If SMS is sent as a chat-link delivery, successful accepted send consumes both `MonthlyChatLinkSends` and `MonthlySmsMessages`.

## User-Facing Errors

Recommended safe message for ChatWebApp exhaustion:

```text
The service usage limit has been exhausted. New messages are unavailable for this chat.
```

Rules:

- Do not expose quota keys, table names, stack traces, provider secrets, SMS recipient values or transcript contents.
- After exhaustion, message input, Send button and attachment button must be disabled.
- Parallel browser tabs/sessions for the same chat must converge to the same blocked state after server response/realtime update/reload.

## Logging

Use Serilog with sanitized fields:

- user id / session id / message id / attachment id / attempt id;
- quota key and source type;
- allowed/blocked/consumed/overage/idempotent result;
- configuration errors and concurrency conflicts.

Do not log full chat transcript, attachment contents, SMS recipient, provider credentials or rendered message bodies.
