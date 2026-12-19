# Data Model: Renaming Free Pro Business rates

## Overview

FB-042 does not add tables or EF properties. It changes canonical tariff data and code contracts around existing entities. The central invariant is that `Plan.Id` stays stable while `Plan.Code`/`Plan.Name` move from `Basic`/`Gold` to `Pro`/`Business`.

## Entity: Plan

**Table/model**: `dbo.Plans` / `Portal.Models.Settings.Plan`

**Relevant fields**:

- `Id`: stable identity key. Must not change during rename.
- `Code`: canonical runtime code. After rename allowed active MVP values are `Free`, `Pro`, `Business`.
- `Name`: customer-visible display name. Must match `Code` for MVP tiers.
- `IsActive`: active row flag.
- `IsVisible`: controls plan card visibility.
- `SortOrder`: tier ordering. Existing order remains `Free` = 10, `Pro` = 20, `Business` = 30.

**Validation rules**:

- `Code` remains unique through `UQ_Plans_Code`.
- Before renaming, active/visible `Pro` or `Business` rows are a blocking conflict.
- After rename, active/visible `Basic` or `Gold` rows are invalid current-state data.

**State transition**:

```text
Basic row (Id = X, SortOrder = 20) -> Pro row (Id = X, SortOrder = 20)
Gold row  (Id = Y, SortOrder = 30) -> Business row (Id = Y, SortOrder = 30)
Free row remains unchanged
```

## Entity: PlanLimit

**Table/model**: `dbo.PlanLimits` / `PlanLimit`

**Relevant fields**:

- `PlanId`: references the stable `Plan.Id`.
- `LimitKey`, `NumericValue`, `Unit`, `ListOrder`, `IsActive`.

**Rules**:

- `Pro` inherits all current `Basic` limits because rows continue to point to the same `PlanId`.
- `Business` inherits all current `Gold` limits because rows continue to point to the same `PlanId`.
- No limit values, units, active flags or list order values change in FB-042.

## Entity: PlanCapability

**Table/model**: `dbo.PlanCapabilities` / `PlanCapability`

**Relevant fields**:

- `PlanId`: references the stable `Plan.Id`.
- `CapabilityKey`: examples include `CustomLink`, `DialogExport`, `EventEmailNotifications`, `EventWebhooks`, `SmsSending`. `CustomLink` is the canonical singular key for custom chat links; plural keys such as `CustomLinks` or `CustomChatLinks` are legacy compatibility names only if explicitly retained and tested.
- `IsEnabled`, `IsActive`.

**Rules**:

- `Pro` inherits the current `Basic` capabilities.
- `Business` inherits the current `Gold` capabilities.
- Runtime entitlement logic should prefer this table over plan-name shortcuts.
- Custom-link entitlement should use canonical `CustomLink` capability data and must not rely on a `Gold` plan-code shortcut.
- After rename, fallback dictionaries use `Free`, `Pro`, `Business`; no `Basic`/`Gold` aliases.

## Entity: PlanBillingPrice

**Table/model**: `dbo.PlanBillingPrices` / `PlanBillingPrice`

**Relevant fields**:

- `PlanId`: references the stable `Plan.Id`.
- `ProviderKey`, `ProviderMode`, `PriceLookupKey`, `ProviderPriceId`, `Currency`, `BillingInterval`, `IsActive`.

**Rules**:

- Existing Stripe price mappings remain attached to the same `PlanId`.
- Provider price ids are not changed by FB-042.
- Price display remains equivalent for the middle/top paid tiers; only plan names/codes change.

## Entity: UserPlanAssignment

**Table/model**: `dbo.UserPlanAssignments` / `UserPlanAssignment`

**Relevant fields**:

- `UserId`, `PlanId`, `IsActive`, effective dates, audit fields.

**Rules**:

- No assignment row is recreated solely for rename.
- Current assignments resolve to renamed plans through `PlanId`.
- After DB sync, an active assignment joined to a plan with `Code` `Basic` or `Gold` indicates seed/backfill failure.

## Entity: BillingCheckoutIntent and BillingSubscription

**Tables/models**: `dbo.BillingCheckoutIntents`, `dbo.BillingSubscriptions`

**Relevant fields**:

- `CurrentPlanId`, `TargetPlanId`, `PlanId`: all stay valid because `Plan.Id` stays stable.
- `RequestedTargetPlanCode` or audit/log text, if present in historical records, may contain pre-rename names but must not drive current runtime decisions.

**Rules**:

- New checkout/user-facing messages use `Pro` and `Business`.
- New runtime decisions resolve current plan state by `PlanId`/canonical `Plan.Code`, not by historical text.

## Data Integrity Checks

- Exactly one active visible row each for `Free`, `Pro`, `Business`.
- No active visible `Basic` or `Gold`.
- No duplicate active `PlanLimits` per `(PlanId, LimitKey)`.
- No duplicate active `PlanCapabilities` per `(PlanId, CapabilityKey)`.
- All active `PlanBillingPrices`, `UserPlanAssignments`, `BillingCheckoutIntents` and `BillingSubscriptions` join to existing `Plans`.
- Static code search confirms no active runtime alias path for `Basic`/`Gold`.
