# Contract: Webhook Dispatch And Delivery

## Inputs

Webhook dispatcher accepts an `EventNotificationOccurrence` from the shared FB-012 event source:

- `EventKey`
- `OccurrenceKey`
- `OwnerUserId`
- `ChatTemplateId`
- `ChatSessionId`
- optional `AttachmentId`
- optional `SourceId`
- `OccurredUtc`
- optional `FailureCategory`

## Processing Steps

1. Load active `NotificationEventType`.
2. Verify owner/template relation and non-archived template state.
3. Check plan capability `EventWebhooks`.
4. Load enabled webhook setting for `(ChatTemplateId, EventType, Webhook)`.
5. Load active template-level webhook endpoints.
6. Build shared payload dictionary.
7. Render JSON POST body template.
8. Validate rendered JSON and max payload size.
9. Resolve and validate endpoint URL against SSRF rules.
10. Apply HMAC signature headers.
11. Apply configured static custom headers.
12. Enforce duplicate guard `(EventTypeId, OccurrenceKey, Webhook, EndpointId)`.
13. Send JSON POST via webhook HTTP adapter.
14. Persist `EventNotificationDeliveryAttempt`.
15. Schedule retry for retryable failures.
16. Log business/technical result without secrets or PII.

## Event Sources

All shared catalog events are in scope:

- `ChatStarted`: session creation flow.
- `ChatCompleted`: completion flow from AI/session runtime.
- `ChatAbandoned`: `ChatEvents.AbandonedTimeoutHours` inactivity source from FB-012.
- `AttachmentUploaded`: successful attachment upload flow.
- `OperatorAttentionNeeded`: operator attention/handoff/error flow.
- `ChatFailed`: safe failure category from AI/session failure flow.

## Request Shape

Method: `POST`

Required headers:

- `Content-Type: application/json`
- `X-Product.Name-Event: <EventKey>`
- `X-Product.Name-Timestamp: <UTC timestamp>`
- `X-Product.Name-Signature: <HMAC signature>`
- configured static custom headers, excluding blocked header names

Body: rendered JSON object from the user-configured event body template.

## Signature

Recommended signing base:

```text
{timestamp}.{eventKey}.{occurrenceKey}.{body}
```

Signature algorithm: HMAC SHA-256 using the protected per-endpoint secret.

Exact header names and encoding are implementation details but must be stable and documented in UI/help text.

The Webhooks tab help must show the stable receiver-facing header names used by Portal, including `X-Product.Name-Event`, `X-Product.Name-Timestamp` and `X-Product.Name-Signature`, plus guidance that configured static custom headers are sent as stored but raw values are not redisplayed.

## Statuses

Webhook delivery maps to shared delivery attempt status categories:

- `Pending`
- `ProviderAccepted` / delivered
- `ProviderFailed`
- `ProviderUnavailable`
- `RenderFailed`
- `SkippedCapabilityDisabled`
- `SkippedNoActiveEndpoints`
- `SkippedDuplicate`
- `UnsafeEndpointRejected`
- `RetryScheduled`

Default retry policy: 3 retry attempts after the initial send, using delays of 60, 300 and 900 seconds unless DB-backed settings are changed.
- `RetryExhausted`

## Retry Rules

- Retry only transient failures: timeout, DNS/TLS transient category, network unavailable, HTTP 408, 429 and 5xx.
- Do not retry validation failures, unsafe URL rejection, disabled endpoint, disabled entitlement, unsupported placeholders or non-retryable 4xx.
- Retry count and next retry time are persisted.
- Max attempts and delay profile are DB-backed runtime settings.
- Client chat flow must not fail because webhook delivery fails.

## Idempotency

The dispatcher must not POST the same non-test event occurrence to the same endpoint more than once after a successful delivery. Test sends are marked `IsTest = 1` and do not suppress real events.

## Test Send

Test send:

- uses a safe sample event payload;
- signs and sends through the same adapter;
- persists a test delivery attempt;
- displays success/failure in the Webhooks tab;
- never uses customer raw PII.
