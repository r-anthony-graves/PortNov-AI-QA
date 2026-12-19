# Data Model: FB-013 Webhooks on Chat Template Events

## Existing Shared Entities

### NotificationEventType

Database table: `dbo.NotificationEventTypes`

Purpose: shared catalog for FB-012 email and FB-013 webhook event channels.

FB-013 uses existing canonical event keys:

- `ChatStarted`
- `ChatCompleted`
- `ChatAbandoned`
- `AttachmentUploaded`
- `OperatorAttentionNeeded`
- `ChatFailed`

Validation:

- Event keys remain immutable.
- All six catalog events must be active for webhook configuration.

### ChatTemplateEventNotificationSetting

Database table: `dbo.ChatTemplateEventNotificationSettings`

Purpose: per-template, per-event, per-channel configuration.

FB-013 changes:

- Extend `Channel` allowed values from `Email = 1` to `Email = 1`, `Webhook = 2`.
- For `Webhook`, `BodyTemplate` stores the JSON POST body template.
- `SubjectTemplate` is email-only and must become nullable or conditionally required only when `Channel = Email`.

Relationships and indexes:

- Unique setting by `(ChatTemplateId, EventTypeId, Channel)`.
- FK to `ChatTemplates`, `AspNetUsers`, `NotificationEventTypes`.
- Existing email rows remain valid.

Validation:

- Owner must own `ChatTemplate`.
- Webhook `BodyTemplate` is required when enabled.
- Webhook body must be valid JSON template after placeholder validation rules.
- Placeholders must be in the shared event payload dictionary.

## EventWebhookEndpoint

Database table: `dbo.EventWebhookEndpoints`

Purpose: template-level outbound webhook destination.

Fields:

- `Id` `uniqueidentifier` primary key.
- `OwnerUserId` `nvarchar(450)` required, FK to `AspNetUsers`.
- `ChatTemplateId` `uniqueidentifier` required, FK to `ChatTemplates`.
- `DisplayName` `nvarchar(160)` required.
- `EndpointUrl` `nvarchar(1000)` required, protected from raw logging.
- `EndpointUrlNormalized` `nvarchar(1000)` required for duplicate checks.
- `EndpointHostMasked` `nvarchar(300)` required for safe UI display.
- `HmacSecretProtected` `nvarchar(max)` required.
- `HmacSecretPreview` `nvarchar(80)` nullable, masked display only.
- `HmacSecretUpdatedUtc` nullable.
- `Status` `tinyint` required: `Active = 1`, `Disabled = 2`, `Deleted = 3`.
- `CreatedUtc`, `UpdatedUtc`.
- `DisabledUtc`, `DeletedUtc` nullable.

Relationships and indexes:

- FK to `AspNetUsers`, restrict delete.
- FK to `ChatTemplates`, restrict delete.
- Unique filtered index for active non-deleted `(ChatTemplateId, EndpointUrlNormalized)`.
- Index `(OwnerUserId, ChatTemplateId, Status)`.

Validation:

- URL must be HTTPS by default.
- URL must not resolve to private/reserved/internal network targets for production delivery.
- Display name required and trimmed.
- Raw HMAC secret never displayed after save.

State transitions:

```text
Active
├── Disabled
└── Deleted

Disabled
├── Active
└── Deleted
```

## EventWebhookEndpointHeader

Database table: `dbo.EventWebhookEndpointHeaders`

Purpose: protected static custom headers for a webhook endpoint.

Fields:

- `Id` `uniqueidentifier` primary key.
- `WebhookEndpointId` `uniqueidentifier` required, FK to `EventWebhookEndpoints`.
- `HeaderName` `nvarchar(120)` required.
- `HeaderValueProtected` `nvarchar(max)` required.
- `HeaderValuePreview` `nvarchar(120)` nullable, masked display only.
- `IsEnabled` `bit` required.
- `CreatedUtc`, `UpdatedUtc`.
- `DeletedUtc` nullable.

Relationships and indexes:

- FK to endpoint, restrict delete.
- Unique filtered index for active `(WebhookEndpointId, HeaderName)`.

Validation:

- Header names must be valid HTTP header names.
- Block hop-by-hop or unsafe headers such as `Host`, `Content-Length`, `Transfer-Encoding`, `Connection`.
- Raw header values never appear in logs, delivery previews or UI after save.

## EventNotificationDeliveryAttempt Extensions

Database table: `dbo.EventNotificationDeliveryAttempts`

Purpose: auditable record of email or webhook delivery attempts.

FB-013 changes:

- Add nullable `WebhookEndpointId` FK to `EventWebhookEndpoints`.
- Make `RecipientId` nullable for webhook attempts.
- Extend `Channel` allowed values to include `Webhook = 2`.
- Add retry/test fields:
  - `AttemptNumber` `int` required, default `1`.
  - `MaxAttempts` `int` required.
  - `NextRetryUtc` nullable.
  - `IsTest` `bit` required, default `0`.
  - `HttpStatusCode` `int` nullable.
  - `ResponsePreview` `nvarchar(500)` nullable, safe/truncated.
  - `RequestSignatureId` or `SignaturePreview` `nvarchar(120)` nullable, safe metadata only.

Status values:

- Keep existing `Pending`, `ProviderAccepted`, `ProviderFailed`, `SkippedCapabilityDisabled`, `SkippedDuplicate`, `RenderFailed`, `ProviderUnavailable`.
- Add or map webhook-specific states: `RetryScheduled`, `RetryExhausted`, `SkippedNoActiveEndpoints`, `UnsafeEndpointRejected`, `TestDelivered`, `TestFailed`.

Relationships and indexes:

- Email attempts require `RecipientId` and no `WebhookEndpointId`.
- Webhook attempts require `WebhookEndpointId` and no `RecipientId`.
- Existing email duplicate guard remains for `(EventTypeId, EventOccurrenceKey, Channel, RecipientId)`.
- Add filtered webhook duplicate guard `(EventTypeId, EventOccurrenceKey, Channel, WebhookEndpointId)` for non-test successful deliveries.
- Index `(WebhookEndpointId, CreatedUtc DESC)`.
- Index `(Status, NextRetryUtc)` for retry processing.

Validation:

- Duplicate successful webhook POST to the same endpoint/event occurrence is suppressed.
- Test attempts are marked with `IsTest = 1` and are not used to suppress real runtime events.

## Existing Entities Used

- `ChatTemplate`: owner and editor context.
- `ChatSession`: session event source, status, timestamps and owner scope.
- `ChatSessionAttachment`: attachment event source.
- `ChatSessionStructuredDataState`: `BusinessDataJson` source for `{{session.collectedDataJson}}` and `{{data.fieldName}}`.
- `PlanCapability`: add `EventWebhooks`.
- `RuntimeSetting`: add webhook retry and limit defaults.

## Runtime Settings

Recommended DB-backed settings:

- `WebhookEvents.MaxEndpointsPerTemplate`, default `5`.
- `WebhookEvents.MaxCustomHeadersPerEndpoint`, default `5`.
- `WebhookEvents.MaxPayloadBytes`, default `32768`.
- `WebhookEvents.MaxRetryAttempts`, default `3` retry attempts after the initial send.
- `WebhookEvents.RetryDelaySeconds`, default `60,300,900`, mapped to retry attempts 1, 2 and 3.
- Reuse `ChatEvents.AbandonedTimeoutHours` for `ChatAbandoned`.

## Placeholder Payload

FB-013 uses the FB-012 shared payload dictionary:

- `event.name`
- `event.key`
- `event.occurredUtc`
- `chat.title`
- `session.id`
- `session.status`
- `session.startedUtc`
- `session.completedUtc`
- `session.lastActivityUtc`
- `session.ownerPortalUrl`
- `session.collectedDataJson`
- `attachment.id`
- `attachment.fileName`
- `attachment.contentType`
- `failure.category`
- `data.fieldName` for top-level values in collected business JSON

Webhook JSON body templates render placeholders into valid JSON values. Missing dynamic values render as empty string or safe null/empty fallback according to renderer rules.

## View Models

`ChatTemplateWebhooksTabViewModel`:

- `ChatTemplateId`
- `CanEditWebhooks`
- `CapabilityEnabled`
- `DisabledReason`
- endpoint rows
- event rows
- recent attempt rows
- placeholder help

`EventWebhookEndpointViewModel`:

- `EndpointId`
- `DisplayName`
- `EndpointHostMasked`
- `Status`
- `EnabledEventsCount`
- `LastDeliveryStatus`
- `LastAttemptUtc`
- `RetryCount`
- `HmacSecretPreview`
- custom header previews

`EventWebhookEndpointInputModel`:

- `ChatTemplateId`
- `DisplayName`
- `EndpointUrl`
- `Enabled`
- `HmacSecret`
- custom header name/value rows

`EventWebhookSettingInputModel`:

- `EventTypeId`
- `IsEnabled`
- `BodyTemplate`

`EventWebhookDeliveryAttemptViewModel`:

- `AttemptId`
- `EventKey`
- `EndpointId`
- `EndpointDisplayName`
- `Status`
- `StatusCssClass`
- `AttemptNumber`
- `NextRetryUtc`
- `HttpStatusCode`
- `FailureReasonCategory`
- `IsTest`
- `CreatedUtc`

## Logging Boundaries

Log allowed:

- owner user id, chat template id, session id, event type, event occurrence key hash or safe key, endpoint id, attempt id, HTTP status code, provider category, retry attempt number, failure category.

Do not log:

- raw endpoint URL with path/query, raw HMAC secret, raw custom header values, full rendered JSON payload, full response body, full collected data JSON, public chat link passwords.
