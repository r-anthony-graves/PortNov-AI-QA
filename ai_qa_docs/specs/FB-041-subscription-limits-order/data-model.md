# Data Model: Order of Limits in Subscription Card

## Plan

Existing table/model: `dbo.Plans` / `Portal.Models.Settings.Plan`.

### Fields in the context of FB-041

- `Id` - primary key.
- `Code` - canonical plan code: `Free`, `Basic`, `Gold`.
- `Name` - user-facing plan name.
- `IsActive` - active plan flag.
- `IsVisible` - customer-visible plan flag for Subscription catalog.
- `SortOrder` is the order of the fare cards; does not change in FB-041.
- `Limits` - collection of active `PlanLimit` rows loaded for card rendering.
- `Capabilities` is a collection of active `PlanCapability` rows; does not change in FB-041.

### Rules

- Visible cards on `/Billing/Plans` remain ordered by `Plan.SortOrder`, then `Plan.Id`.
- Hidden/non-active plans are not displayed independently of `PlanLimits.ListOrder`.

## PlanLimit

Existing table/model: `dbo.PlanLimits` / `Portal.Models.Settings.PlanLimit`.

### A new field

- `ListOrder` (Z`INT NOT NULL`, default `1000`) is the order of displaying the limit within the Subscription plan card.

### Existing fields

- `Id` - primary key.
- `PlanId` - foreign key to `dbo.Plans`.
- `LimitKey` - canonical quota/limit key, unique among active rows for the same plan.
- `NumericValue` is numeric limit value; does not change in FB-041.
- `Unit` - display unit used by existing formatting path; does not change in FB-041.
- `IsActive` - active row flag.
- `CreatedAtUtc`, `UpdatedAtUtc` - audit timestamps.

### Links

- Several `PlanLimit` rows belong to one `Plan`.
- The existing uniqueness of active rows is maintained: one active `PlanLimit` on the `(PlanId, LimitKey)`.

### Validation and order rules

- `ListOrder` must be non-null. Negative values are not expected for seeded MVP data; implementation should avoid negative seed values through tests.
- Seeded MVP order:
  - `MonthlyMessages` = 1
  - `ActiveChats` = 2
  - `MonthlyChatLinkSends` = 3
  - `MonthlySmsMessages` = 4
  - `CampaignContacts` = 5
  - `CampaignParallelThreads` = 6
- Rows with default/legacy order `1000` render after the six MVP rows.
- Stable fallback for ties: `LimitKey`, then `Id`.
- `ListOrder` does not affect quota enforcement, billing entitlement, usage counting, threshold eligibility or customer visibility.

### Transitions of state

- Post-deploy seed can update `ListOrder` from existing active rows without deactivating or duplicating them.
- Existing rows created before FB-041 receive default `1000` when schema sync applies the new column.

## BillingPlanCardViewModel

Current view model: `Portal.Models.Billing.BillingPlanCardViewModel`.

### Fields of FB-041

- `Limits` - ordered list of `BillingPlanFeatureViewModel`.
- `Capabilities` - unchanged list of included capabilities.
- `ShowAction`, `CanStartCheckout`, `ActionLabel`, `StatusLabel` - unchanged subscription action/state fields.

### Rule.

- `ListOrder` does not need to be exposed in the view model if sorting happens before projection. If exposed for testing, it must not be rendered as visible UI text.

## BillingPlanFeatureViewModel

Existing view model for limit/capability. display string

### Fields

- `Label` - generated from `LimitKey` by existing formatter.
- `Value` - generated from `NumericValue` and `Unit`.

### Rule.

- The label/value format does not change. FB-041 only changes order.

## UsageLimitDisplaySetting

Existing table/model: `dbo.UsageLimitDisplaySettings`

### Rule.

- `UsageLimitDisplaySettings.SortOrder` remains the source of metadata for order and visibility on `/Usage`.
- FB-041 must not reuse or modify this field for Subscription card ordering.
