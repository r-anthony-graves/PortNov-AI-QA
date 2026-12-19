# Data Model: FB-012 Email Notifications for Chat Template Events

## NotificationEventType

Database table: `dbo.NotificationEventTypes`

Purpose: shared catalog for FB-012 email and FB-013 webhook event channels.

Fields:

- `Id` `int` primary key.
- `EventKey` `nvarchar(80)` required, unique. Canonical values: `ChatStarted`, `ChatCompleted`, `ChatAbandoned`, `AttachmentUploaded`, `OperatorAttentionNeeded`, `ChatFailed`.
- `DisplayName` `nvarchar(160)` required.
- `Description` `nvarchar(500)` nullable.
- `OccurrenceScope` `nvarchar(40)` required: `Session` or `Attachment`.
- `IsActive` `bit` required.
- `SortOrder` `int` required.
- `CreatedUtc`, `UpdatedUtc`.

Validation:

- `EventKey` is immutable after seed.
- All six catalog events are seeded and active in FB-012.

## ChatTemplateEventNotificationSetting

Database table: `dbo.ChatTemplateEventNotificationSettings`

Purpose: per-template, per-event, per-channel email configuration.

Fields:

- `Id` `uniqueidentifier` primary key.
- `OwnerUserId` `nvarchar(450)` required, FK to `AspNetUsers`.
- `ChatTemplateId` `uniqueidentifier` required, FK to `ChatTemplates`.
- `EventTypeId` `int` required, FK to `NotificationEventTypes`.
- `Channel` `tinyint` required, FB-012 value: `Email = 1`.
- `IsEnabled` `bit` required.
- `SubjectTemplate` `nvarchar(200)` required.
- `BodyTemplate` `nvarchar(max)` required, sanitized HTML/plain HTML subset.
- `CreatedUtc`, `UpdatedUtc`, `DisabledUtc` nullable.

Relationships and indexes:

- FK to `ChatTemplates`, restrict delete.
- Unique active setting by `(ChatTemplateId, EventTypeId, Channel)`.
- Index `(OwnerUserId, ChatTemplateId, IsEnabled)`.

Validation:

- Owner must own `ChatTemplate`.
- Subject/body are required when enabled.
- Placeholders must be in the shared event payload dictionary.
- Body is sanitized against unsafe HTML/script content.

## EventNotificationRecipient

Database table: `dbo.EventNotificationRecipients`

Purpose: template-level confirmed or pending email recipient list.

Fields:

- `Id` `uniqueidentifier` primary key.
- `OwnerUserId` `nvarchar(450)` required, FK to `AspNetUsers`.
- `ChatTemplateId` `uniqueidentifier` required, FK to `ChatTemplates`.
- `EmailNormalized` `nvarchar(320)` required.
- `EmailMasked` `nvarchar(320)` required.
- `Status` `tinyint` required: `PendingConfirmation = 1`, `Confirmed = 2`, `Disabled = 3`, `Deleted = 4`.
- `ConfirmedUtc` nullable.
- `DisabledUtc` nullable.
- `DeletedUtc` nullable.
- `CreatedUtc`, `UpdatedUtc`.

Relationships and indexes:

- FK to `ChatTemplates`, restrict delete.
- Unique filtered index for active non-deleted `(ChatTemplateId, EmailNormalized)`.
- Index `(OwnerUserId, ChatTemplateId, Status)`.

Validation:

- Email is normalized case-insensitively.
- Only `Confirmed` recipients receive event notifications.
- Disabling/removing a recipient does not delete historical delivery attempts.

State transitions:

```text
PendingConfirmation
├── Confirmed
├── Deleted
└── Disabled

Confirmed
├── Disabled
└── Deleted

Disabled
└── Deleted
```

## EventNotificationConfirmationCode

Database table: `dbo.EventNotificationConfirmationCodes`

Purpose: one-time code verification for recipient subscription.

Fields:

- `Id` `uniqueidentifier` primary key.
- `RecipientId` `uniqueidentifier` required, FK to `EventNotificationRecipients`.
- `CodeHash` `nvarchar(256)` required.
- `ExpiresUtc` required.
- `AttemptCount` `int` required.
- `MaxAttempts` `int` required.
- `ConsumedUtc` nullable.
- `InvalidatedUtc` nullable.
- `CreatedUtc`, `UpdatedUtc`.

Relationships and indexes:

- FK to recipient, cascade/restrict according to implementation choice; preserve audit until recipient hard-delete is explicitly out of scope.
- Index `(RecipientId, ExpiresUtc)`.
- Optional filtered unique index for one active unconsumed code per recipient.

Validation:

- Raw code is never stored.
- Resend invalidates existing active codes for the recipient.
- Expired, consumed or invalidated code cannot confirm recipient.

## EventNotificationDeliveryAttempt

Database table: `dbo.EventNotificationDeliveryAttempts`

Purpose: auditable record of an attempted email delivery for one event occurrence and one recipient.

Fields:

- `Id` `uniqueidentifier` primary key.
- `OwnerUserId` `nvarchar(450)` required.
- `ChatTemplateId` `uniqueidentifier` required.
- `ChatSessionId` `uniqueidentifier` required.
- `AttachmentId` `uniqueidentifier` nullable for `AttachmentUploaded`.
- `EventTypeId` `int` required.
- `EventOccurrenceKey` `nvarchar(160)` required.
- `Channel` `tinyint` required: `Email = 1`.
- `RecipientId` `uniqueidentifier` required.
- `SettingId` `uniqueidentifier` required.
- `SubjectRendered` `nvarchar(200)` nullable.
- `BodyPreview` `nvarchar(500)` nullable, safe/truncated.
- `Status` `tinyint` required: `Pending = 1`, `ProviderAccepted = 2`, `ProviderFailed = 3`, `SkippedNoConfirmedRecipients = 4`, `SkippedCapabilityDisabled = 5`, `SkippedDuplicate = 6`, `RenderFailed = 7`, `ProviderUnavailable = 8`.
- `FailureReasonCategory` `nvarchar(80)` nullable.
- `ProviderKey` `nvarchar(100)` nullable.
- `ProviderMessageId` `nvarchar(200)` nullable.
- `CreatedUtc`, `SubmittedUtc`, `CompletedUtc`, `UpdatedUtc`.

Relationships and indexes:

- FK to user, chat template, chat session, optional attachment, event type, recipient and setting.
- Unique index `(EventTypeId, EventOccurrenceKey, Channel, RecipientId)` to suppress duplicate sends.
- Index `(OwnerUserId, CreatedUtc DESC)`.
- Index `(ChatTemplateId, EventTypeId, CreatedUtc DESC)`.

Validation:

- `Recipient.Status` must be `Confirmed` before provider delivery.
- `EventOccurrenceKey` examples:
  - `session:{sessionId}:started`
  - `session:{sessionId}:completed`
  - `session:{sessionId}:abandoned`
  - `session:{sessionId}:operator-attention:{sourceId}`
  - `session:{sessionId}:failed`
  - `session:{sessionId}:attachment:{attachmentId}`

## Existing Entities Used

- `ChatTemplate`: owner and editor context.
- `ChatSession`: session event source, status, AI state, timestamps and owner scope.
- `ChatSessionAttachment`: attachment upload event source.
- `ChatSessionStructuredDataState`: `BusinessDataJson` source for `{{session.collectedDataJson}}` and `{{data.fieldName}}`.
- `PlanCapability`: `EventEmailNotifications`.
- `RuntimeSetting`: `ScopeKey = ChatEvents`, `SettingKey = AbandonedTimeoutHours`, `Value = 1`.
- Existing email/local-test delivery provider from FB-014 may be adapted for event email sending.

## Placeholder Payload

The event payload dictionary contains:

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

Missing values render as empty string or safe fallback text. Raw collected JSON is allowed in email body only because owner configures the template and recipient confirms address ownership.

## View Models

`ChatTemplateEventsTabViewModel`:

- `ChatTemplateId`
- `CanEditEvents`
- `CapabilityEnabled`
- event rows
- template-level recipient rows
- validation and notification state

`EventNotificationSettingViewModel`:

- `EventKey`
- `DisplayName`
- `Description`
- `IsEnabled`
- `SubjectTemplate`
- `BodyTemplate`
- `PlaceholderHelp`

`EventNotificationRecipientViewModel`:

- `RecipientId`
- `EmailMasked`
- `Status`
- `ConfirmedUtc`
- `PendingCodeExpiresUtc`

`AddEventRecipientViewModel`:

- `ChatTemplateId`
- `Email`

`ConfirmEventRecipientViewModel`:

- `RecipientId`
- `Code`

## Logging Boundaries

Log allowed:

- owner user id, chat template id, session id, event type, event occurrence key hash or safe key, recipient id, status, provider key, failure category.

Do not log:

- raw recipient email, raw confirmation code, full rendered body, full collected data JSON, SMTP/provider secrets, public chat link passwords.
