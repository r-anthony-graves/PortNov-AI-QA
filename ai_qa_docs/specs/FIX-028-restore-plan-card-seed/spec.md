# Bugfix specification: FIX-028 Restore plan card seed data

**Feature Branch**: `FIX-028-restore-plan-card-seed`  
**Created.**: 2026-06-03  
**Status**: Draft  
**Input description**: Fare cards are broken: limits are not displayed and checkout is not working; Debug Panel shows ConfigurationDisabled, checkoutEnabled False.

## Purpose and boundaries

- **Purpose of the user script**: return correct `Subscription` cards: full list of limits/capabilities on the current tarifftable, `$0` for Free, color large card titles and available checkout with already configured Stripe provider.
- **Outside the region**: Stripe lifecycle, external checkout flow, sidebar/topbar and general Portal layout.
- **User roles affected**: Authorized Portal user with access to `Subscription`.
- **BRD compliance**: `docs/Product.Name-BRD.md`, rates and self-service subscription.
- **backlog correspondence**: associated with `FB-042`, `FB-030`, `FB-041`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-028`, status open.
- **Git workflow**: Dedicated branch `FIX-028-restore-plan-card-seed` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: The MVP billing/subscription flow is restored.

## Current defect

- **Observable behavior**: `Subscription` does not show a complete list of limits; checkout disabled, Debug Panel: `failureCategory=ConfigurationDisabled`, `checkoutEnabled=False`.
- **Expected behaviour**: cards ZZXPH0ZZ/ZZXPH1ZZ/ZZXPH2ZZ show requested limits/capabilities matrix, Free price renders as `$0`, cardtitles are larger and color-coded (`Free` red, `Pro` yellow, `Business` green); if Stripe checkout has been configured,Post-deploy seed and UI tests do not disable it.
- **Reproducibility**: FB-042 UI seeded against shared dev/test DB.
- **Influence on the user/business**: blocker of purchase / change of tariff and degradation of the tariff matrix.
- **Probable area of failure**: destructive test seed in `Portal.UiTests/FB-042-rename-plan-tiers.cs` and provider settings overwrite in `Database/dbo/PostDeployment/SeedSettings.sql`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-028-restore-plan-card-seed.cs`, filter `FullyQualifiedName~FIX_028_restore_plan_card_seed`, expected fail before implementation on destructive seed/static diagnostics.

## UI, navigation and coordination

- **Pages affected**: `Portal/Views/BillingPlans/Index.cshtml` card matrix and scoped card header styling.
- **Shapes affected**: existing subscription checkout forms only; no form markup changes planned.
- **Affected tables/lists**: billing plan cards and limit lists.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: repair seed/test data plus scoped Subscription card display changes requested by owner.
- **UILib reference examples**: `UILib/ecommerce_payments.html`, `UILib/widgets.html`, `UILib/buttons.html`.
- **Component style**: existing INSPINIA ibox/Bootstrap/Font Awesome cards preserved.
- **Portal UI Conventions**: confirmation dialog and notifications unchanged.

## User scenarios and verification

### User history 1 - Subscription cards recover (Priority: P1)

The user opens `Subscription` and sees the full tariff catalog with limits, while checkout availability follows the existing provider configuration.

**Why is this a priority?**: broken checkout blocks paid subscriptions.

**Independent verification**: `Portal.UiTests` FIX-028 diagnostics and FB-042 UI regression pass.

**Acceptance scenarios**:

1. **Dano.** configured Stripe checkout, ** when** executed post-deploy seed, **then** existing ZZXPH0ZZ/ZZXPH1ZZ values are not reset to `false`.
2. **Dano.** Canonical ZZXPH0ZZ/ZZXPH1ZZ/ZZXPH2ZZ plans, when** user opens `Subscription`, then** plan cards include the canonical limits matrix.

## Requirements

### Functional requirements

- **FR-001**: FB-042 UI seed MUST seed full canonical limit matrix and capability matrix for `Free`, `Pro`, `Business`.
- **FR-002**: FB-042 UI seed MUST NOT overwrite operational `StripeBilling` provider settings.
- **FR-003**: FB-042 UI seed MUST NOT overwrite existing active Stripe `PlanBillingPrices` provider price ids.
- **FR-004**: Post-deploy provider settings seed MUST NOT overwrite existing active provider setting values.
- **FR-005: Post-deploy plan rename conflict detection MUST fail fast only for active visible conflicting paid planrows; hidden legacy rows from bad local seed must not block canonical limit repair.
- **FR-006**: Subscription cards MUST render Free price as `$0`, render requested capabilities in table order, anddisplay plan titles with larger colored headsers: Free red, Pro yellow, Business green.

### Authorization and security

- **AUTH-001**: No authorization changes.
- **AUTH-002**: No new POST actions.
- **AUTH-003**: Existing Identity login in UI tests remains unchanged.

### Data and models

- **Substances**: `Plans`, `PlanLimits`, `PlanCapabilities`, `PlanBillingPrices`, `ProviderSettings`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL through EF Core/Database seed.
- **Business settings/tariffs/limits**: repair canonical tariff seed behavior.
- **File configuration**: No new config/secrets.

### Database and Database Project

- **Affected Database Project Objects**: `Database/dbo/PostDeployment/SeedSettings.sql`.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: seed logic only; no schema.
- **Risks of deleting/changing existing data**: provider values must be preserved; test seed must avoid destructive writes.
- **Remote target database for sync**: same DB sync process as FB-042.
- **Checking plan after schema sync**: verify provider settings values remain configured, canonical plan limits/capabilities exist.

## Observations and errors

- **Logated events**: no new runtime logs.
- **Runtime service debug panel**: used as user-visible symptom; no new debug panel storage.
- **User errors**: existing checkout unavailable message remains, but should no longer be caused by seed reset.
- **Developer/operational errors**: conflict messages remain sanitized.

## Criteria for success

- **SC-001**: FIX-028 UI diagnostics fail before fix and pass after fix.
- **SC-002**: FB-042 UI regression passes without mutating Stripe provider settings.
- **SC-003**: Backend seed tests confirm full limit matrix and provider value preservation.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`, `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB042"|FIX028|PlanRenameSeed" -p:StaticWebAssetsEnabled=false`.
- **UI checks**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_028_restore_plan_card_seed`; rerun `FullyQualifiedName~FB_042_rename_plan_tiers`.
- **Pre-fix UI Verification for Bugfix**: expected fail on destructive FB-042 seed source diagnostics.
- **Post-fix UI Verification for Bugfix**: same filter passes.
- **Git branch/commit for bugfix**: final commit on `FIX-028-restore-plan-card-seed`.
- **Launching UI tests**: standard `/Chats` readiness and compose flow.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: provider values preserved; canonical limits/capabilities seeded.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Existing checkout configuration is already valid in the affected environment and was reset by seed/test data.
- Correct repair is to prevent destructive seed behavior; not to force checkout on in every environment.
