# Implementing Plan: Renaming Free Pro Business tariffs

** Branch**: `FB-042-rename-plan-tiers` | **Date**: 2026-06-03 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FB-042-rename-plan-tiers/spec.md`

## Summary

FB-042 renames the current ZZXPH0ZZ/ZZXPH1ZZ/ZZXPH2ZZ MVP tariff line to ZZXPH3ZZ/ZZXPH4ZZ/ZZXPH5ZZ without changing limits, capabilities, prices, etc.Checkout lifecycle, Stripe price mappings and user assignments. Technical approach: post-deploy seed in`Database` securely renames existing ZZXPH7ZZ/ZZXPH8ZZ for `Basic -> Pro` and `Gold -> Business` while saving `PlanId`, stopswhen pre-existing active/visible ZZXPH12ZZ/runtime/UI/test, then runtime/UI/test code is transferred to canonical codes `Free`, `Pro`, `Business`.After DB rename ZZXPH17ZZ/ZZXPH18ZZ are not supported as runtime aliases; remaining references are permissible only in historical/audit/unrelatedcontexts.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome  
**Warehouse**: MS SQL via EF Core for `Plans`, `PlanLimits`, `PlanCapabilities`, `PlanBillingPrices`, assignments, billing records and userecords; schema remains unchanged and data seed/backfill is managed through `Database/dbo/PostDeployment/SeedSettings.sql`; EF migrations are not used  
**Testing**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB042"|PlanRename|BillingPlanCatalog|SettingsReader|ChatLink|EventNotificationCapability|DialogExportCapability" -p:StaticWebAssetsEnabled=false`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_042_rename_plan_tiers`  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: no new runtime query per plan card beyond existing `Plans`/limits/capabilities/price loading; rename must not add per-request migration/repair work  
**Limitations**: Save route `{controller=Home}/{action=Main}/{id?}`, shared layout/sidebar/topbar, Identity flow, Database-project schema workflow, no new UI/navigation pattern, no runtime alias support for ZZXPH1ZZ/ZZXPH2ZZ after DB rename  
**Scale/volume**: update Database seed/backfill, active BRD/backlog copy, production plan-code checks/copy in billing, chat links, settings baseline and capability fallbacks; update focused backend/UI tests and static search checks; no new schema object and no new admin workflow

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - changes stay in existing MVC/Razor, services, EF models and Database post-deploy seed; no new framework.
- **BRD Product.Name counted**: PASS - `docs/Product.Name-BRD.md` sections 5.0, 5.1, 5.2.2, 5.8.1, 6.6, 8 and 9 are the active tariff/capability context.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-042: Rename of tariffs Free/Basic/Gold'.
- **Feature Backlog Closeout Planned**: PASS - after successful implementation and verification only item `FB-042` will be updated from `[ ]` to `[x]` before final commit; if blocked, it remains open.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch/spec dir `FB-042-rename-plan-tiers`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - tariff names are part of MVP subscription/usage UX; prices, limits, payment lifecycle and post-MVP billing remain out of scope.
- **UI/navigation agreed to plan**: PASS - spec fixes copy/data changes in existing pages without new navigation or UI alternatives.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - existing `ibox`, Bootstrap grid/list, labels and Font Awesome actions remain.
- **Portal UI Conventions Complied with**: PASS - confirmation dialog and notification stack behavior remain unchanged; tabs are not involved.
- **UILib examples reviewed for UI/navigation**: PASS - spec references `UILib/ecommerce_payments.html`, `UILib/widgets.html`, `UILib/buttons.html`, `UILib/badges_labels.html`, `UILib/toast_notifications.html`.
- **UI tests for UI changes scheduled**: PASS - add/update `Portal.UiTests/FB-042-rename-plan-tiers.cs`, readiness `GET http://localhost:64921/Chats`, compose flow if needed.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific UI tests must use `Portal.UiTests/UiBrowserLauncher.cs` and not call `playwright.Chromium.LaunchAsync(...)` directly.
- **No accidental complication/distributed components**: PASS - no microservices, queues, new admin workflow, or frontend pipeline.
- **Security/config/data Rules Complied with**: PASS - tariff business data remains in MS SQL; no secrets or new config.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new connections/integrations/secrets.
- **Database Project: Source of Truth for Schema**: PASS - no schema diff is planned; Database project post-deploy seed remains source of truth for tariff data changes.
- **Business settings/tariffs are stored in the database**: PASS - plan codes/names, limits, capabilities and price mappings remain DB-backed.
- **Schema sync with remote target database planned**: PASS - quickstart includes seed/data verification and conflict checks against the target DB.
- **EF Core Models and Database Project aligned**: PASS - no new EF property/schema object expected; EF code constants align with canonical DB values.
- **Logging and error handling planned**: PASS - pre-existing `Pro`/`Business` and post-rename `Basic`/`Gold` current data are diagnosed as data/config drift without secrets.
- **Runtime service debug panel applied correctly**: PASS - no new debug panel behavior is introduced; existing subscription debug messages must emit renamed plan codes when present.
- **Tests/tests added or scheduled**: PASS - backend, UI, static search and Database seed checks are planned.
- **Documentation and specifications in Russian**: PASS.

**Re-check after Phase 1 design**: PASS - design artifacts preserve the same choices: no schema diff, canonical plan codes `Free`/`Pro`/`Business`, no runtime aliases, existing UI patterns only, DB seed as data source of truth, UI tests through `UiBrowserLauncher`.

## Structure of the project

### Documentation of this feature

```text
specs/FB-042-rename-plan-tiers/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── tariff-rename-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Services/
│   ├── Billing/
│   │   ├── BillingPlanCatalogService.cs
│   │   ├── BillingPlanAssignmentService.cs
│   │   └── BillingCheckoutIntentService.cs
│   ├── ChatLinks/
│   │   └── ChatLinkService.cs
│   ├── DialogExport/
│   │   └── DialogExportCapabilityService.cs
│   ├── EventNotifications/
│   │   └── EventNotificationCapabilityService.cs
│   └── Settings/
│       └── SettingsReader.cs
├── Views/
│   ├── BillingPlans/
│   │   └── Index.cshtml
│   └── Chats/
│       └── _LinksTab.cshtml
└── Models/
    ├── Billing/
    └── Settings/

Database/
└── dbo/
    └── PostDeployment/
        └── SeedSettings.sql

Portal.Tests/
├── Billing/
├── ChatLinks/
├── DialogExport/
├── EventNotifications/
├── Quotas/
└── Settings/

Portal.UiTests/
└── FB-042-rename-plan-tiers.cs

docs/
├── Product.Name-BRD.md
└── Feature-Backlog.md
```

**Decision on structure**: no schema file change is expected. `SeedSettings.sql` owns canonical plan data/backfill. Runtime checks/copy are updated in existing services/views. Tests are adjusted in existing relevant suites, with new feature-specific UI coverage in `Portal.UiTests/FB-042-rename-plan-tiers.cs`. Active BRD/backlog copy is updated; historical specs remain historical unless tests/static search require active references.

## Phase 0: Research

- Canonical rename/backfill strategy -> `research.md`: preserve `PlanId`, fail fast on pre-existing active/visible `Pro`/`Business`, no destructive cleanup.
- Runtime legacy-name behavior -> `research.md`: no `Basic`/`Gold` runtime aliases after DB rename; treat active/current old codes as data drift.
- Entitlement and top-tier behavior -> `research.md`: prefer DB-backed `PlanCapabilities`; remove/replace `Gold` shortcuts and update fallback dictionaries to `Free`/`Pro`/`Business`.
- Billing price/action behavior -> `research.md`: preserve current labels/actions and update plan-code branches to canonical names without changing Stripe price mappings.
- UI/copy contract -> `research.md`: reuse existing Subscription/Chats/Usage UI, update visible copy only, no new navigation.
- Static search/documentation scope -> `research.md`: update active BRD/backlog and runtime UI/code/tests; classify historical/unrelated matches.

## Phase 1: Design

**Data model**: [data-model.md](./data-model.md) documents `Plan`, `PlanLimit`, `PlanCapability`, `PlanBillingPrice`, `UserPlanAssignment`, checkout/subscription references and the `Basic/Gold -> Pro/Business` data transition.

**Contracts**: [contracts/tariff-rename-contract.md](./contracts/tariff-rename-contract.md) defines Database seed/backfill pre/postconditions, runtime canonical plan-code behavior, UI copy expectations and verification queries.

**Quick start/checkout**: [quickstart.md](./quickstart.md) includes build, backend filters, static search, UI readiness/compose flow, feature UI filter, Database seed conflict/post-sync checks and `.env.example`/EF migrations checks.

**Backlog closeout**: after successful implementation and verification update only `FB-042` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If implementation is blocked, keep `[ ]` and document the blocker.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point at `specs/FB-042-rename-plan-tiers/plan.md`.

## Tracking complexity

No violation of the constitution. No additional complexity exceptions are required.
