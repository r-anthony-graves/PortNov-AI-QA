# Data Model: Subscription settings UI cleanup

## Plan

Existing table/entity: `dbo.Plans` / `Portal.Models.Settings.Plan`.

New property:

- `IsVisible` (`bit not null`, default `1`): controls whether a plan appears in self-service subscription catalog and can be selected through checkout start.

Existing properties remain unchanged:

- `IsActive`: row is valid business data.
- `SortOrder`: catalog order for visible active plans.

## Backfill

Post-deployment seed sets:

- `Free`, `Basic`, `Gold`: `IsVisible = 1`
- All other plans: `IsVisible = 0`

No rows are deleted. Historical assignments/subscriptions continue to reference their plan rows.

## Read behavior

- Billing catalog: `IsActive && IsVisible`.
- Checkout Start target lookup: `IsActive && IsVisible`.
- Runtime settings/quota services: continue to use `IsActive` because hidden plans may still be historical/admin data.
