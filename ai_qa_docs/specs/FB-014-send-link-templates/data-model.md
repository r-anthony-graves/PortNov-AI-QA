# Data Model: FB-014 Sending Links to Customers

## LinkMessageTemplate

Database table: `dbo.LinkMessageTemplates`

Purpose: owner-managed or system fallback template for sending a chat link by email or SMS.

Fields:

- `Id` `uniqueidentifier` primary key.
- `OwnerUserId` `nvarchar(450)` nullable for system templates; required for user templates; FK to `AspNetUsers` when not null.
- `Scope` `nvarchar(20)` or byte enum: `System`, `User`.
- `Transport` byte/string enum: `Email`, `Sms`.
- `Name` `nvarchar(160)` required.
- `Subject` `nvarchar(200)` nullable; required for `Email`, null for `Sms`.
- `Body` `nvarchar(max)` required; for email this is sanitized HTML, for SMS plain text.
- `BodyFormat` byte/string enum: `Html`, `PlainText`.
- `IsDefault` `bit` required; means active user default for `(OwnerUserId, Transport)` or system fallback default for `(Transport)`.
- `IsActive` `bit` required; soft disable/delete marker.
- `CreatedUtc`, `UpdatedUtc`, `DeletedUtc` timestamps.

Relationships and indexes:

- Optional FK `OwnerUserId -> AspNetUsers.Id`.
- Unique filtered index for one active user default per `(OwnerUserId, Transport)` where `Scope='User'`, `IsDefault=1`, `IsActive=1`, `DeletedUtc IS NULL`.
- Unique filtered index for one active system default per `Transport` where `Scope='System'`, `IsDefault=1`, `IsActive=1`, `DeletedUtc IS NULL`.
- Index `(OwnerUserId, Transport, UpdatedUtc DESC)` for Templates list and send modal lookup.

Validation:

- User templates require `OwnerUserId`.
- Email templates require non-empty `Subject`, `BodyFormat=Html`, body containing `{{link_url}}`, and safe HTML allowlist sanitization on save.
- SMS templates require `Subject IS NULL`, `BodyFormat=PlainText`, body containing `{{link_url}}`.
- Name max 160; subject max 200; SMS rendered body must respect DB-backed transport/system limit.
- Current user default cannot be deleted unless another active user default for the same transport exists or is assigned in the same operation.

Lifecycle:

1. System fallback seed exists for `Email` and `Sms`.
2. User creates a template.
3. User may set it as default, atomically clearing previous user default for same transport.
4. User may edit template; email body is re-sanitized on save.
5. User may delete non-default templates; current default delete is blocked until replacement.

## LinkSendAttempt

Database table: `dbo.LinkSendAttempts`

Purpose: auditable record for one user-submitted link send attempt to one recipient.

Fields:

- `Id` `uniqueidentifier` primary key.
- `OwnerUserId` `nvarchar(450)` required; FK to `AspNetUsers`.
- `ChatTemplateId` `uniqueidentifier` required; FK to `ChatTemplates`.
- `ChatLinkId` `uniqueidentifier` required; FK to `ChatLinks`.
- `TemplateId` `uniqueidentifier` required; FK to `LinkMessageTemplates`.
- `Transport` enum: `Email`, `Sms`.
- `RecipientNormalized` `nvarchar(320)` for email or `nvarchar(32)` for phone; full normalized value selected by owner.
- `RecipientMasked` `nvarchar(320)` safe display value.
- `RenderedSubject` `nvarchar(200)` nullable; required for email.
- `RenderedBodyPreview` optional safe/truncated diagnostic value if implemented; must not be logged raw.
- `Status` enum: `Pending`, `ProviderAccepted`, `ProviderFailed`, `QuotaBlocked`, `ValidationFailed`, `TransportDisabled`.
- `FailureReasonCategory` `nvarchar(80)` nullable.
- `ProviderKey` `nvarchar(100)` nullable: `SmtpEmail`, `TwilioSms`, `LocalTest`.
- `ProviderMessageId` `nvarchar(200)` nullable; no secrets.
- `QuotaUsageEventId` `int` nullable; FK to `QuotaUsageEvents` after successful consume.
- `CreatedUtc`, `SubmittedUtc`, `CompletedUtc`, `UpdatedUtc`.

Relationships and indexes:

- FK to user, chat template, chat link, template, optional quota usage event.
- Index `(OwnerUserId, CreatedUtc DESC)` for history.
- Index `(ChatLinkId, CreatedUtc DESC)` for optional per-link last send/status.
- Optional idempotency unique index if implementation stores `ClientRequestId` from form.

Validation:

- `OwnerUserId` must own both `ChatTemplate` and `ChatLink`.
- `Template.Transport` must match requested transport.
- `RecipientNormalized` must be valid email or US-compatible normalized/E.164-like phone based on transport.
- Provider secrets are never stored here.

State transitions:

```text
Pending
├── ValidationFailed
├── TransportDisabled
├── QuotaBlocked
├── ProviderFailed
└── ProviderAccepted
```

Only `ProviderAccepted` leads to quota consumption for `QuotaKeys.MonthlyMessages`.

## ProviderSettings / Runtime Settings

Existing table: `dbo.ProviderSettings`

Planned provider keys/settings:

- `SmtpEmail.Enabled` boolean.
- `SmtpEmail.Host` string/url.
- `SmtpEmail.Port` number.
- `SmtpEmail.EnableSsl` boolean.
- `SmtpEmail.FromAddress` string.
- `SmtpEmail.UsernameSecret` secret reference.
- `SmtpEmail.PasswordSecret` secret reference.
- `TwilioSms.Enabled` boolean.
- `TwilioSms.AccountSidSecret` secret reference.
- `TwilioSms.AuthTokenSecret` secret reference.
- `TwilioSms.FromNumber` string.
- `LinkDelivery.Mode` or runtime equivalent: `External` vs `LocalTest`, if not represented solely by environment.

Actual secret values are read from environment/user secrets/secret store through referenced names, not stored in DB source files.

## Existing Entities Used

- `ChatLink`: provides `PublicUrl`, ownership, active state, password flag and limit state for selected link.
- `ChatTemplate`: provides title and ownership.
- `PlanCapability`: gates SMS capability, BRD baseline Free disabled, Basic/Gold enabled when provider configured.
- `QuotaUsageCounter` and `QuotaUsageEvent`: count successful sends against `MonthlyMessages`.

## View Models

`TemplatesIndexViewModel`:

- Email templates list.
- SMS templates list.
- System fallback default display per transport.

`LinkMessageTemplateFormViewModel`:

- `Id`, `Transport`, `Name`, `Subject`, `Body`, `IsDefault`.
- Validation summary and field errors.

`SendLinkModalViewModel`:

- `ChatTemplateId`, `ChatLinkId`, `PublicUrl`, `LinkStatus`.
- `Transport`, `Recipient`, `TemplateId`.
- Available templates by transport.
- Effective default template ids.
- Rendered preview.
- Transport disabled/quota warning flags.

## Logging Boundaries

Log allowed:

- user id, template id, link id, transport, status, provider key, failure category, quota block reason.

Do not log:

- raw recipient, full rendered body, provider secrets, SMTP/Twilio credentials, link password.
