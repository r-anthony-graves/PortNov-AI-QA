# Data Model: Usage visibility and limit notifications

## Existing Entities Used

### Plan

- Source: `dbo.Plans`, EF `Plan`
- Used fields: `Id`, `Code`, `Name`, `IsActive`, `IsVisible`, `SortOrder`
- Relationship: one active `UserPlanAssignment` selects the current plan for a user.

### PlanLimit

- Source: `dbo.PlanLimits`, EF `PlanLimit`
- Used fields: `PlanId`, `LimitKey`, `NumericValue`, `Unit`, `IsActive`
- Relationship: visible quantitative usage rows join by `LimitKey` to `UsageLimitDisplaySetting`.
- Validation for usage display: `NumericValue >= 0`; threshold eligible only when `NumericValue > 0` and display setting supports threshold notifications.

### PlanCapability

- Source: `dbo.PlanCapabilities`, EF `PlanCapability`
- Used fields: `PlanId`, `CapabilityKey`, `IsEnabled`, `IsActive`
- Relationship: visible capability rows join by `CapabilityKey` to `UsageLimitDisplaySetting`.
- Threshold subscriptions: not eligible.

### UserPlanAssignment

- Source: `dbo.UserPlanAssignments`, EF `UserPlanAssignment`
- Used fields: `UserId`, `PlanId`, `EffectiveFromUtc`, `EffectiveToUtc`, `IsActive`
- Rule: page reads the current active/effective assignment for authenticated user.

### QuotaUsageCounter

- Source: `dbo.QuotaUsageCounters`, EF `QuotaUsageCounter`
- Used fields: `UserId`, `QuotaKey`, `PeriodStartUtc`, `PeriodEndUtc`, `UsedQuantity`
- Rule: missing current-period counter means `Consumed = 0`.

### QuotaUsageEvent

- Source: `dbo.QuotaUsageEvents`, EF `QuotaUsageEvent`
- Used by evaluator for persisted usage event id/source context when needed for diagnostics.
- Rule: FB-032 does not rewrite or backfill historical events.

## New Entity: UsageLimitDisplaySetting

Purpose: customer-facing display metadata and visibility for quota/capability rows.

Fields:

- `Id` int identity, primary key
- `ItemType` nvarchar(20), required: `Limit` or `Capability`
- `ItemKey` nvarchar(100), required: quota key or capability key
- `DisplayName` nvarchar(160), required
- `Description` nvarchar(500), nullable
- `IsCustomerVisible` bit, required, default `1`
- `SupportsThresholdNotifications` bit, required, default `0`
- `SortOrder` int, required, default `1000`
- `IsActive` bit, required, default `1`
- `CreatedAtUtc` datetime2, required, default `SYSUTCDATETIME()`
- `UpdatedAtUtc` datetime2, required, default `SYSUTCDATETIME()`

Constraints and indexes:

- Check `ItemType IN ('Limit', 'Capability')`
- Unique filtered index on `(ItemType, ItemKey)` where `IsActive = 1`

Seed expectations:

- Seed display rows for `MonthlyMessages`, `MonthlyChatLinkSends`, `MonthlySmsMessages`, `Attachments`, `SmsSending`.
- `SupportsThresholdNotifications = 1` only for `MonthlyMessages`, `MonthlyChatLinkSends`, `MonthlySmsMessages`.
- Existing or missing display setting defaults to customer visible in the service; seeded rows make labels/sort stable.

## New Entity: UsageLimitNotificationSubscription

Purpose: user-level threshold email subscription for one quota key.

Fields:

- `Id` uniqueidentifier, primary key, default `NEWID()`
- `OwnerUserId` nvarchar(450), required, FK to `AspNetUsers.Id`
- `QuotaKey` nvarchar(100), required
- `ThresholdPercent` int, required
- `Status` tinyint, required: `Active = 1`, `Disabled = 2`, `Deleted = 3`
- `CreatedAtUtc` datetime2, required, default `SYSUTCDATETIME()`
- `UpdatedAtUtc` datetime2, required, default `SYSUTCDATETIME()`
- `DisabledAtUtc` datetime2, nullable
- `DeletedAtUtc` datetime2, nullable

Constraints and indexes:

- Check `ThresholdPercent BETWEEN 1 AND 100`
- Check `Status IN (1, 2, 3)`
- Unique filtered index on `(OwnerUserId, QuotaKey)` where `Status = 1`
- Nonclustered index on `(OwnerUserId, Status)`

Validation rules:

- `OwnerUserId` must match current authenticated user for UI POST actions.
- `QuotaKey` must be a visible positive finite quantitative limit with `SupportsThresholdNotifications = 1`.
- Multi-select form creates or updates one row per selected `QuotaKey`.

State transitions:

```text
Missing/Deleted -> Active
Active -> Active (threshold updated)
Active -> Disabled
Disabled -> Active
Disabled -> Deleted (optional cleanup only)
```

## New Entity: UsageLimitNotificationDelivery

Purpose: persistent audit and idempotency record for threshold email delivery.

Fields:

- `Id` uniqueidentifier, primary key, default `NEWID()`
- `SubscriptionId` uniqueidentifier, nullable FK to `UsageLimitNotificationSubscriptions.Id`
- `OwnerUserId` nvarchar(450), required, FK to `AspNetUsers.Id`
- `QuotaKey` nvarchar(100), required
- `ThresholdPercent` int, required
- `PeriodStartUtc` datetime2, required
- `PeriodEndUtc` datetime2, required
- `LimitValue` int, required
- `ConsumedQuantity` int, required
- `PercentUsed` decimal(9,2), required
- `EmailMasked` nvarchar(320), nullable
- `SubjectRendered` nvarchar(200), nullable
- `BodyPreview` nvarchar(500), nullable
- `Status` tinyint, required: `Pending = 1`, `EmailSent = 2`, `EmailFailed = 3`, `SkippedDuplicate = 4`, `SkippedNoConfirmedEmail = 5`, `SkippedEmailNotConfigured = 6`, `SkippedHiddenOrIneligible = 7`
- `FailureReasonCategory` nvarchar(80), nullable
- `CreatedAtUtc` datetime2, required, default `SYSUTCDATETIME()`
- `SubmittedAtUtc` datetime2, nullable
- `CompletedAtUtc` datetime2, nullable
- `UpdatedAtUtc` datetime2, required, default `SYSUTCDATETIME()`

Constraints and indexes:

- Check `ThresholdPercent BETWEEN 1 AND 100`
- Check `PeriodEndUtc > PeriodStartUtc`
- Check `LimitValue > 0`
- Check `ConsumedQuantity >= 0`
- Check `PercentUsed >= 0`
- Unique index on `(OwnerUserId, QuotaKey, ThresholdPercent, PeriodStartUtc, PeriodEndUtc)`
- Nonclustered index on `(OwnerUserId, CreatedAtUtc DESC)`

State transitions:

```text
Pending -> EmailSent
Pending -> EmailFailed
Pending -> SkippedNoConfirmedEmail
Pending -> SkippedEmailNotConfigured
Pending -> SkippedHiddenOrIneligible
Duplicate insert conflict -> no new row, log duplicate suppressed
```

Delivery rules:

- Insert delivery/audit row before sending email.
- If unique constraint already exists, skip sending and log duplicate suppression.
- Email failure updates delivery status and does not rollback quota usage.

## View Models

### UsageOverviewViewModel

- `PlanCode`
- `PlanName`
- `PeriodStartUtc`
- `PeriodEndUtc`
- `Limits`: list of `UsageLimitRowViewModel`
- `Subscriptions`: list of `UsageLimitSubscriptionViewModel`
- `SubscriptionForm`: `UsageLimitSubscriptionFormViewModel`
- `HasConfirmedAccountEmail`
- `AccountEmailMasked`

### UsageLimitRowViewModel

- `ItemType`: `Limit` or `Capability`
- `Key`
- `DisplayName`
- `Description`
- `LimitValue`
- `Unit`
- `ConsumedQuantity`
- `RemainingQuantity`
- `PercentUsed`
- `IsCapabilityEnabled`
- `IsThresholdEligible`
- `CurrentSubscriptionThresholdPercent`
- `StatusLabel`

### UsageLimitSubscriptionFormViewModel

- `SelectedQuotaKeys`: string list
- `ThresholdPercent`: int
- `EligibleQuotaOptions`: list of key/display name/current usage

Validation:

- At least one selected quota key.
- `ThresholdPercent` between 1 and 100.
- Every selected key must be present in `EligibleQuotaOptions`.

## Derived Calculations

- `CurrentPeriod`: `QuotaPeriod.CalendarMonthUtc(DateTime.UtcNow)` for monthly quota keys.
- `ConsumedQuantity`: `QuotaUsageCounters.UsedQuantity` or 0 if no row exists.
- `RemainingQuantity`: `max(0, LimitValue - ConsumedQuantity)`.
- `PercentUsed`: `ConsumedQuantity * 100.0 / LimitValue`; may exceed 100.
- Progress bar visual width: `min(100, PercentUsed)`.

## Data Retention and Backfill

- Existing usage counters/events are not changed.
- Existing plans/limits/capabilities remain active/inactive as-is.
- New display settings are seeded for known keys; absence of a setting row is treated as visible fallback with display name = key and no threshold support.
- Subscription and delivery audit rows are retained unless a later retention policy is introduced.
