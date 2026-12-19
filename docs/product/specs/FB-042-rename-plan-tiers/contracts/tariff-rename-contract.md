# Contract: Tariff Rename Free / Pro / Business

## Scope

This contract covers the observable behavior of FB-042 across Database seed/backfill, runtime plan-code handling, Portal UI copy and verification. It does not introduce new public API endpoints.

## Canonical Plan Codes

After FB-042 is applied, current runtime state uses only these canonical MVP plan codes:

| Tier | Canonical Code | Display Name | SortOrder | Inherits From |
|------|----------------|--------------|-----------|---------------|
| Free | `Free` | `Free` | 10 | existing `Free` |
| Middle paid | `Pro` | `Pro` | 20 | existing `Basic` |
| Top paid | `Business` | `Business` | 30 | existing `Gold` |

`Basic` and `Gold` are not runtime aliases after DB rename.

## Database Seed / Backfill Contract

### Preconditions

- Existing target DB may contain `Free`, `Basic`, `Gold`.
- Existing target DB must not contain active/visible `Pro` or `Business`.
- If active/visible `Pro` or `Business` exists before rename, seed/backfill fails fast and does not merge, hide or reassign rows.

### Required Transition

- Update existing `Basic` row to `Code = N'Pro'`, `Name = N'Pro'`, `SortOrder = 20`, `IsActive = 1`, `IsVisible = 1`.
- Update existing `Gold` row to `Code = N'Business'`, `Name = N'Business'`, `SortOrder = 30`, `IsActive = 1`, `IsVisible = 1`.
- Keep `Free` as `Code = N'Free'`, `Name = N'Free'`, `SortOrder = 10`, `IsActive = 1`, `IsVisible = 1`.
- Update `PlanLimits` seed rows to use `Free`, `Pro`, `Business` while preserving existing numeric values and `ListOrder`.
- Update `PlanCapabilities` seed rows to use `Free`, `Pro`, `Business` while preserving current `Basic`/`Gold` capability matrix for `Pro`/`Business`.
- Hide non-canonical plans only after canonical rename conflict checks are passed.

### Postconditions

- Active visible MVP plans are exactly `Free`, `Pro`, `Business`.
- Active visible `Basic`/`Gold` rows do not remain.
- Existing `PlanId` values for renamed middle/top tiers remain the same.
- Re-running seed/backfill is idempotent.

## Runtime Contract

- `SettingsReader.ValidateRequiredBaselineAsync` validates `Free`, `Pro`, `Business`.
- Billing plan catalog displays cards in tier order and uses plan names `Free`, `Pro`, `Business`.
- Free-vs-paid logic may continue to check `Free`; middle/top paid behavior must not check `Basic`/`Gold`.
- `CustomLink`, event notification and dialog export eligibility should resolve from `PlanCapabilities` first. Any fallback map uses `Free`, `Pro`, `Business` only.
- The canonical custom-link capability key is singular `CustomLink`. New Database seed rows and new tests must use `CustomLink`; existing plural `CustomLinks` or `CustomChatLinks` support, if retained by implementation, must be covered as legacy capability-key compatibility and must not create new canonical seed rows or plan-code aliases.
- Active/current plan data containing `Basic` or `Gold` after rename is data/configuration drift and must not be silently accepted as an alias.
- Existing historical audit text may contain `Basic`/`Gold`, but current entitlement, checkout and UI decisions resolve by `PlanId` and canonical current `Plan.Code`.

## UI Contract

### `/Billing/Plans`

- Plan cards show `Free`, `Pro`, `Business`.
- Current/active labels, pending state, confirmation messages and action states continue to work.
- Existing confirmation dialog from Portal UI conventions remains unchanged.
- No new sidebar/topbar/breadcrumb route is introduced.

### Chat Links

- Custom-link help/error copy says `Business plan`.
- Top-tier entitlement comes from the canonical `CustomLink` capability for the current plan.

### Usage / Limits

- Current plan display uses `Free`, `Pro`, `Business`.
- Usage rows, thresholds and quota counters do not change.

## Verification Contract

### Static Search

Remaining `Basic`/`Gold` matches must be classified as one of:

- historical docs/specs/audit text;
- pre-rename fixture that is intentionally updated in the current feature;
- unrelated terminology such as HTTP Basic authentication or user profile `Business Name`.

No active runtime alias path may remain.

### UI Tests

Feature-specific UI tests live in `Portal.UiTests/FB-042-rename-plan-tiers.cs` and use `Portal.UiTests/UiBrowserLauncher.cs`.

Required checks:

- `/Billing/Plans` shows `Free`, `Pro`, `Business` and not `Basic`/`Gold`.
- paid card price/action/confirmation states remain functional.
- custom-link restriction/help text uses `Business plan`.
- usage current-plan display uses canonical names.
- desktop/mobile layouts have no horizontal overflow or text overlap.
