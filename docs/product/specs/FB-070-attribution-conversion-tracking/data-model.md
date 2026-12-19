# Data Model: Attribution and conversion tracking

## AnonymousAttributionState

Runtime value stored in a protected first-party cookie. This is not a database table.

### Fields

| Field | Type | Rules |
|-------|------|-------|
| `Version` | int | Current serializer version; unsupported versions are ignored safely. |
| `FirstTouch` | `AttributionFields` | Captured only from the first non-expired observed attribution touch. |
| `LastTouch` | `AttributionFields` | Updated whenever a later request contains at least one allowlisted attribution parameter. |
| `FirstLandingUrl` | string | Sanitized, max 1024 chars; strip unsafe secret/auth query keys. |
| `FirstReferrer` | string? | Sanitized, max 1024 chars; may be empty. |
| `LastLandingUrl` | string | Sanitized, max 1024 chars; reflects the latest observed attribution touch. |
| `FirstSeenAtUtc` | DateTime | Set when state is first created. |
| `LastSeenAtUtc` | DateTime | Updated on each observed attribution touch. |
| `ExpiresAtUtc` | DateTime | `LastSeenAtUtc + 90 days` by default. |

### Cookie rules

- First-party, server-readable, protected through ASP.NET Core Data Protection.
- HttpOnly, Secure in HTTPS environments, SameSite=Lax.
- Sliding expiration: 90 days after `LastSeenAtUtc`.
- Missing, tampered, expired or unreadable cookie results in empty attribution; user flows continue.
- Cookie content must not include full email, payment details, auth tokens, passwords, Stripe secrets, transcripts or arbitrary query strings.

## AttributionFields

Value object used by anonymous state, account attribution and denormalized conversion event snapshots.

| Field | Type | Max length | Notes |
|-------|------|------------|-------|
| `UtmSource` | string? | 200 | Query key `utm_source`. |
| `UtmMedium` | string? | 200 | Query key `utm_medium`. |
| `UtmCampaign` | string? | 300 | Query key `utm_campaign`; indexed for reporting. |
| `UtmContent` | string? | 300 | Query key `utm_content`. |
| `UtmTerm` | string? | 300 | Query key `utm_term`. |
| `Gclid` | string? | 256 | Query key `gclid`; indexed for reporting. |
| `Gbraid` | string? | 256 | Query key `gbraid`. |
| `Wbraid` | string? | 256 | Query key `wbraid`. |
| `Fbclid` | string? | 256 | Query key `fbclid`. |
| `LandingCta` | string? | 128 | Query key `landing_cta`. |
| `LandingCtaLocation` | string? | 128 | Query key `landing_cta_location`. |

### Validation

- Trim whitespace and reject/strip control characters.
- Preserve case where it may be meaningful for campaign/click IDs; normalize empty/whitespace to null.
- Do not store parameters outside the allowlist.
- Values longer than max length are truncated only after safe normalization; if a value becomes unsafe, store null and log a safe category.

## AccountAttribution

Persistent attribution snapshot bound to the MVP account. For FB-070, `AccountId` equals the Identity owner user id.

### Table

`dbo.AccountAttributions`

### Fields

| Field | Type | Rules |
|-------|------|-------|
| `Id` | bigint identity | Primary key. |
| `AccountId` | nvarchar(450) | Required; equals owner Identity user id in MVP. |
| `UserId` | nvarchar(450) | Required; FK/reference to `AspNetUsers.Id`. |
| `FirstTouch*` | `AttributionFields` columns | Nullable first-touch attribution. |
| `LastTouch*` | `AttributionFields` columns | Nullable last-touch attribution, default attribution model for events/reporting. |
| `FirstLandingUrl` | nvarchar(1024) | Nullable sanitized first landing URL. |
| `FirstReferrer` | nvarchar(1024) | Nullable sanitized first referrer. |
| `LastLandingUrl` | nvarchar(1024) | Nullable sanitized latest attributed landing URL. |
| `FirstSeenAtUtc` | datetime2(7) | Nullable if no attribution was available. |
| `LastSeenAtUtc` | datetime2(7) | Nullable if no attribution was available. |
| `BoundAtUtc` | datetime2(7) | Required; when snapshot was bound to account. |
| `RegistrationMethod` | nvarchar(40) | `EmailPassword`, `GoogleOAuth` or future known method. |
| `CreatedAtUtc` | datetime2(7) | Default `SYSUTCDATETIME()`. |
| `UpdatedAtUtc` | datetime2(7) | Updated on account-level attribution replacement/repair if owner-approved later. |
| `RowVersion` | rowversion | Optimistic concurrency. |

### Relationships and indexes

- FK/reference from `UserId` to `dbo.AspNetUsers(Id)` with no cascade delete.
- Unique index on `AccountId`.
- Index on `LastTouchUtmCampaign`, `LastTouchUtmSource`, `LastTouchGclid`.
- Index on `FirstTouchUtmCampaign`, `FirstTouchUtmSource`.
- Index on `BoundAtUtc` for cohort/reporting queries.

### Lifecycle

1. Anonymous visitor arrives with allowlisted attribution parameters.
2. Middleware updates protected anonymous cookie.
3. Registration creates and accepts Identity user/account.
4. `AccountAttributionService` creates the account row from cookie state, or creates an empty/unknown row if the cookie is missing/expired and the implementation needs a stable account attribution record.
5. Later conversion events copy first/last-touch snapshot from this table into event rows.

## AcquisitionConversionEvent

Authoritative internal conversion/audit event. External systems are downstream destinations.

### Table

`dbo.AcquisitionConversionEvents`

### Fields

| Field | Type | Rules |
|-------|------|-------|
| `Id` | bigint identity | Primary key. |
| `EventId` | nvarchar(200) | Required, globally unique stable dedupe id. |
| `EventName` | nvarchar(80) | Required; one of `account_registered`, `first_chat_template_created`, `subscription_purchased`. |
| `AccountId` | nvarchar(450) | Required; MVP Identity owner user id. |
| `UserId` | nvarchar(450) | Required; Identity user id. |
| `ChatTemplateId` | uniqueidentifier / Guid? | Required for `first_chat_template_created`; matches existing `ChatTemplates.Id`; null otherwise. |
| `SubscriptionId` | int? | Required for `subscription_purchased`; null otherwise. |
| `OccurredAtUtc` | datetime2(7) | Required event time from trusted source. |
| `AttributionModel` | nvarchar(40) | `LastTouch` for default payload/reporting. |
| `EmailDomain` | nvarchar(255)? | Allowed for registration; full email is never stored in payload. |
| `RegistrationMethod` | nvarchar(40)? | Required for `account_registered`. |
| `PlanName` | nvarchar(100)? | Required for `subscription_purchased` if available from billing/plan records. |
| `BillingPeriod` | nvarchar(40)? | Required for `subscription_purchased` if available. |
| `Currency` | char(3)? | Required when `Value` is set; uppercase ISO-like code. |
| `Value` | decimal(18,4)? | Proxy for registration/activation, actual paid amount for purchase. |
| `PayloadJson` | nvarchar(max) | Sanitized event payload summary; no raw email/secrets/payment details. |
| `FirstTouch*` | `AttributionFields` columns | Denormalized snapshot for historical reporting. |
| `LastTouch*` | `AttributionFields` columns | Denormalized snapshot and default reporting dimensions. |
| `FirstLandingUrl` | nvarchar(1024)? | Sanitized snapshot. |
| `FirstReferrer` | nvarchar(1024)? | Sanitized snapshot. |
| `FirstSeenAtUtc` | datetime2(7)? | Snapshot. |
| `LastSeenAtUtc` | datetime2(7)? | Snapshot. |
| `DispatchStatus` | nvarchar(40) | `Pending`, `Disabled`, `PartiallyDispatched`, `Dispatched`, `Failed`, `Exhausted`. |
| `CreatedAtUtc` | datetime2(7) | Default `SYSUTCDATETIME()`. |
| `UpdatedAtUtc` | datetime2(7) | Updated on dispatch status changes. |
| `RowVersion` | rowversion | Optimistic concurrency. |

### Constraints and indexes

- Unique index on `EventId`.
- Unique filtered index on `(EventName, AccountId)` for `EventName = 'account_registered'`.
- Unique filtered index on `(EventName, AccountId)` for `EventName = 'first_chat_template_created'` to guard concurrent first-template races where template ids differ.
- Unique filtered index on `(EventName, SubscriptionId)` for `EventName = 'subscription_purchased' AND SubscriptionId IS NOT NULL`.
- Index on `(EventName, OccurredAtUtc)`.
- Indexes on last-touch `UtmCampaign`, `UtmSource`, `Gclid` for reporting.
- Check constraint for allowed `EventName`.
- Check constraint requiring non-negative `Value` when present.

### Event IDs and values

| EventName | EventId | Value |
|-----------|---------|-------|
| `account_registered` | `account_registered:{account_id}` | Default proxy value `1.00` from DB setting; proxy currency defaults to `USD`; not revenue. |
| `first_chat_template_created` | `first_chat_template_created:{account_id}:{chat_template_id}` | Default proxy value `5.00` from DB setting; proxy currency defaults to `USD`; not revenue. |
| `subscription_purchased` | `subscription_purchased:{subscription_id}` | Actual first paid amount from `BillingPayment.AmountPaidMinor`, converted to major units using currency minor unit rules; never list price/LTV. |

## AcquisitionConversionDispatchAttempt

Destination-specific dispatch and retry audit.

### Table

`dbo.AcquisitionConversionDispatchAttempts`

### Fields

| Field | Type | Rules |
|-------|------|-------|
| `Id` | bigint identity | Primary key. |
| `ConversionEventId` | bigint | Required FK to `AcquisitionConversionEvents.Id`. |
| `DestinationKey` | nvarchar(80) | `GA4`, `ServerSideGtm`, `GoogleAdsDataManager`. |
| `AttemptNumber` | int | Starts at 1 per event/destination. |
| `Status` | nvarchar(40) | `Pending`, `Succeeded`, `FailedRetryable`, `FailedPermanent`, `SkippedDisabled`. |
| `ScheduledAtUtc` | datetime2(7) | When attempt became eligible. |
| `StartedAtUtc` | datetime2(7)? | Set when dispatch starts. |
| `CompletedAtUtc` | datetime2(7)? | Set on terminal attempt result. |
| `NextAttemptAtUtc` | datetime2(7)? | Set for retryable failures. |
| `HttpStatusCode` | int? | Destination response code if applicable. |
| `ProviderRequestId` | nvarchar(200)? | Safe request/trace id returned by provider if available. |
| `FailureCategory` | nvarchar(128)? | Safe category, not raw response body with secrets/PII. |
| `ResponseSummary` | nvarchar(1024)? | Sanitized bounded summary. |
| `PayloadHash` | varbinary(32)? | SHA-256 of sanitized outgoing payload for audit/dedupe diagnostics. |
| `CreatedAtUtc` | datetime2(7) | Default `SYSUTCDATETIME()`. |
| `UpdatedAtUtc` | datetime2(7) | Updated on status changes. |

### Relationships and indexes

- FK to `AcquisitionConversionEvents(Id)` with cascade delete disabled.
- Unique index on `(ConversionEventId, DestinationKey, AttemptNumber)`.
- Index on `(Status, NextAttemptAtUtc, ScheduledAtUtc)` for dispatcher pickup.
- Index on `(DestinationKey, Status, CompletedAtUtc)` for operations.

## ProviderSettings and RuntimeSettings

Use existing DB-backed settings tables. No new EF entity is required unless the implementation adds a typed wrapper class.

### Provider settings

- `AcquisitionConversionTracking.AnonymousAttributionRetentionDays` default `90`
- `AcquisitionConversionTracking.ProxyCurrency` default `USD`
- `AcquisitionConversionTracking.AccountRegisteredProxyValue` default `1.00`
- `AcquisitionConversionTracking.FirstChatTemplateCreatedProxyValue` default `5.00`
- `AcquisitionTracking.GA4.Enabled` default `false`
- `AcquisitionTracking.GA4.MeasurementId` default empty
- `AcquisitionTracking.GA4.ApiSecretReference` default `ConversionTracking__GA4__ApiSecret`
- `AcquisitionTracking.ServerSideGtm.Enabled` default `false`
- `AcquisitionTracking.ServerSideGtm.EndpointUrl` default empty
- `AcquisitionTracking.ServerSideGtm.AuthSecretReference` default `ConversionTracking__ServerSideGtm__AuthHeaderValue`
- `AcquisitionTracking.GoogleAdsDataManager.Enabled` default `false`
- `AcquisitionTracking.GoogleAdsDataManager.OperatingCustomerId` default empty
- `AcquisitionTracking.GoogleAdsDataManager.ConversionCustomerId` default empty
- `AcquisitionTracking.GoogleAdsDataManager.CredentialsSecretReference` default `ConversionTracking__Google__CredentialsJson`
- `AcquisitionTracking.GoogleAdsDataManager.AccountRegisteredConversionAction` default empty
- `AcquisitionTracking.GoogleAdsDataManager.FirstChatTemplateCreatedConversionAction` default empty
- `AcquisitionTracking.GoogleAdsDataManager.SubscriptionPurchasedConversionAction` default empty
- `AcquisitionTracking.GoogleAdsDataManager.EnhancedConversionsHashedEmailEnabled` default `false`

### Rules

- Secret-bearing settings store secret reference names, not secret values.
- Enhanced conversions hashed email support is disabled by default.
- Conversion action identifiers and proxy values are owner/business settings, not C# constants.
- Proxy values are relative optimization weights and must be excluded from revenue measures.

## AcquisitionConversionFunnelByAttribution

Internal report/query or SQL view. No Portal UI is added in FB-070.

### Default grouping

- Attribution model: last-touch.
- Dimensions: `LastTouchUtmSource`, `LastTouchUtmCampaign`, `LastTouchGclid`, optional `LastTouchUtmMedium`.
- Date range: event `OccurredAtUtc`.

### Measures

- `Registrations`: count distinct `account_registered` accounts.
- `FirstChatTemplates`: count distinct `first_chat_template_created` accounts.
- `Subscriptions`: count distinct `subscription_purchased` subscriptions or accounts, with explicit naming.
- `RegistrationToTemplateRate`: `FirstChatTemplates / Registrations`; returns `0` or null by contract when denominator is zero, never NaN/Infinity.
- `TemplateToSubscriptionRate`: `Subscriptions / FirstChatTemplates`; returns `0` or null by contract when denominator is zero.
- `Revenue`: sum `subscription_purchased.Value` grouped by `Currency`; proxy events are excluded from revenue.

### Secondary analysis

The query/view keeps first-touch dimensions selectable:

- `FirstTouchUtmSource`
- `FirstTouchUtmCampaign`
- `FirstTouchGclid`
- `FirstSeenAtUtc`

## State transitions

### Anonymous attribution

```text
NoState
  -> Captured(first touch, last touch)
  -> Updated(last touch only, first touch preserved)
  -> Expired(LastSeenAtUtc older than retention)
  -> BoundToAccount
```

### Conversion event

```text
NotCreated
  -> Pending(internal event persisted)
  -> Disabled(no destinations enabled)
  -> PartiallyDispatched(one or more destinations succeeded, others retry/fail)
  -> Dispatched(all enabled destinations succeeded)
  -> Failed(retryable failures remain)
  -> Exhausted(no retry budget remains)
```

### Dispatch attempt

```text
Pending
  -> Succeeded
  -> FailedRetryable -> Pending(next scheduled attempt)
  -> FailedPermanent
  -> SkippedDisabled
```

## EF Core mapping notes

- Add acquisition models under `Portal/Models/Acquisition`.
- Add `DbSet<AccountAttribution>`, `DbSet<AcquisitionConversionEvent>` and `DbSet<AcquisitionConversionDispatchAttempt>` to `ApplicationDbContext`.
- Fluent configuration must mirror SQL max lengths, indexes, filtered unique constraints, enum/string conversions, rowversion and no-cascade relationships.
- Do not add EF migrations.

## Database project notes

- Add table definitions under `Database/dbo/Tables`.
- Add report view/query object under `Database/dbo/Views` if the project already includes views; otherwise provide a versioned SQL script under the feature docs and document why it is not a DACPAC object.
- Update `Database/Database.sqlproj` with only application schema objects.
- Update post-deployment seed for provider/runtime settings without overwriting active owner-managed values.
- Do not add SQL users/logins/server principals/role memberships.
