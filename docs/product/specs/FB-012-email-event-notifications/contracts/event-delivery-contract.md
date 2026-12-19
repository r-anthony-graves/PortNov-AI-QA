# Contract: Event Notification Dispatch And Delivery

## Inputs

`EventNotificationDispatcher` accepts an event occurrence:

- `EventKey`
- `OccurrenceKey`
- `OwnerUserId`
- `ChatTemplateId`
- `ChatSessionId`
- optional `AttachmentId`
- optional `SourceId`
- `OccurredUtc`

## Processing Steps

1. Load active `NotificationEventType`.
2. Verify owner/template relation.
3. Check plan capability `EventEmailNotifications`.
4. Load enabled email setting for `(ChatTemplateId, EventType, Email)`.
5. Load confirmed template-level recipients.
6. Build shared payload dictionary.
7. Render subject/body per recipient.
8. Enforce duplicate guard `(EventTypeId, OccurrenceKey, Email, RecipientId)`.
9. Send via email delivery provider/local-test adapter.
10. Persist `EventNotificationDeliveryAttempt`.
11. Log business/technical result without PII.

## Event Sources

- `ChatStarted`: session creation flow.
- `ChatCompleted`: completion flow from AI/session runtime.
- `ChatAbandoned`: scanner uses `ChatEvents.AbandonedTimeoutHours`, default 1 hour after `LastActivityUtc` with no completion.
- `AttachmentUploaded`: successful attachment upload flow.
- `OperatorAttentionNeeded`: operator attention/handoff/error flow from FB-011 runtime.
- `ChatFailed`: safe failure category from AI/session failure flow.

## Statuses

- `Pending`
- `ProviderAccepted`
- `ProviderFailed`
- `SkippedNoConfirmedRecipients`
- `SkippedCapabilityDisabled`
- `SkippedDuplicate`
- `RenderFailed`
- `ProviderUnavailable`

## Idempotency

The dispatcher must not send the same event occurrence to the same recipient more than once. If a duplicate is detected after a previous accepted attempt, it records/suppresses as duplicate without provider call.

## Error Handling

- No confirmed recipients: no provider call; diagnostic log only.
- Capability disabled: no provider call; delivery attempt may be persisted as skipped for audit.
- Render failure: no provider call; persist failure category.
- Provider failure: persist provider failure category and safe user/developer diagnostics.
- Client chat flow must not fail because notification delivery fails.

## Logging Boundaries

Log:

- event key, occurrence key, owner id, template id, session id, recipient id, status, provider key, failure category.

Do not log:

- raw recipient email, confirmation code, full body, full collected data JSON, provider secrets.
