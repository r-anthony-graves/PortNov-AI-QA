# Implementation plan: Order of Limits in Subscription Card

** Branch**: `FB-041-subscription-limits-order` | **Date**: 2026-06-02 | ** Specification**: [spec.md](./spec.md)
**Input data**: specification from `specs/FB-041-subscription-limits-order/spec.md`

## Summary

FB-041 adds the order of displaying tariff limits in `Subscription` cards stored in the database: `PlanLimits` appears`ListOrder`, post-deploy seed sets the order of 1..6 for `MonthlyMessages`, `ActiveChats`, `MonthlyChatLinkSends`, `MonthlySmsMessages`, `CampaignContacts`, `CampaignParallelThreads`, and`BillingPlanCatalogService` sorts `Limits` from this field. UI remains the existing `/Billing/Plans` card grid; only changesthe order of rows in the `Limits` block, without changing prices, subscription actions, capabilities or the `Usage & Limits` page.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome
**Warehouse**: MS SQL via EF Core for `Plans`, `PlanLimits`, billing records and provider settings; schema managed`Database` project, then synchronized with remote target database via schema compare/sync; EF migrations are not used
**Testing**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB041|BillingPlanCatalog|SettingsDbMapping|PlanLimit" -p:StaticWebAssetsEnabled=false`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_041_subscription_limits_order`
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: catalog for `Subscription` saves one page load without additional requests for each plan; sorting is performed on the already loaded collection of `Plan.Limits` or in SQL-compatible projection without N+1
**Limitations**: Save route `{controller=Home}/{action=Main}/{id?}`, shared layout/sidebar/topbar, Identity flow existing `/Billing/Plans`, Database-project schema workflow, Stripe billing module behavior and ZZXPH2Z semantics
**Scale/volume**: add column `PlanLimits.ListOrder`, EF mapping/model property, seed/backfill for Free/Basic/Gold, sort limits in `BillingPlanCatalogService`, focused backend/schema/UI tests, quickstart checks; no new UI/admin workflow

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: The change remains in the current `Portal/Models`, `Portal/Data`, `Portal/Services/Billing`, `Portal/Views/BillingPlans` and Database project without the new framework.
- **BRD Product.Name counted**: PASS - `docs/Product.Name-BRD.md` Sections 5.0, 8 and 9 require business setup in the database and understandable user tariff limits.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-041: Order of limits in the Subscription card'.
- **Feature Backlog Closeout Planned**: PASS – After successful implementation and validation, only item `FB-041` will be updated from `[ ]` to `[x]` until final commit; blocker item remains open.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch/spec dir `FB-041-subscription-limits-order`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/region borders checked**: PASS - Rate comparison is part of the subscription management MVP scenario; billing items outside the MVP are not affected.
- **UI/navigation agreed to plan**: PASS spec captures the existing `/Billing/Plans` card list without the new UI/navigation alternatives.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: The existing `ibox`, Bootstrap card grid/list and Font Awesome check icons are retained.
- **Portal UI Conventions Complied with**: PASS - confirmation dialog and notifications remain as in existing Subscription actions; tabs do not apply.
- **UILib examples reviewed for UI/navigation**: PASS - spec refers to `UILib/ecommerce_payments.html`, `UILib/widgets.html`, `UILib/table_basic.html`, `UILib/buttons.html`, `UILib/badges_labels.html`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-041-subscription-limits-order.cs`, readiness `GET http://localhost:64921/Chats`, run through compose if necessary.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS feature UI tests should only use `Portal.UiTests/UiBrowserLauncher.cs`.
- **No accidental complication/distributed components**: PASS - without microservices, queues, external workflow, admin UI and a new frontend pipeline.
- **Security/config/data Rules Complied with**: PASS - the user does not edit `ListOrder`; `/Billing/Plans` remains available only to authenticated users; business ordering is stored in MS SQL.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE – No new connections, secrets and bootstrap config.
- **Database Project: Source of Truth for Schema**: PASS - schema change is performed via `Database/dbo/Tables/PlanLimits.sql` and post-deploy seed.
- **Business settings/tariffs are stored in the database**: `ListOrder` is located in `PlanLimits`, not in JSON/YAML/static code map.
- **Schema sync with remote target database planned**: PASS - quickstart contains schema compare/sync and post-sync verification for `PlanLimits.ListOrder`.
- **EF Core Models and Database Project aligned**: `PlanLimit.ListOrder` must be added to the C# model, `ApplicationDbContext` mapping and SQL project.
- **Logging and error handling planned**: No new mandatory events are required; schema/seed drift is covered by tests and existing sanitized diagnostics.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - Extended debug panel is not used; existing billing diagnostics do not change.
- **Tests/tests added or scheduled**: PASS - backend catalog/schema tests, UI ordering test, build and Database checks scheduled.
- **Documentation and specifications in Russian**: PASS.

**Re-check after Phase 1 design**: PASS - design artifacts retain the same solutions: `PlanLimits.ListOrder`, no new UI/navigation, no new integration/config, Database project as source of truth, UI tests through `UiBrowserLauncher`.

## Structure of the project

### Documentation of this feature

```text
specs/FB-041-subscription-limits-order/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── subscription-limit-order.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Data/
│   └── ApplicationDbContext.cs
├── Models/
│   ├── Settings/
│   │   └── SettingsModels.cs
│   └── Billing/
│       └── BillingPlanViewModels.cs
├── Services/
│   └── Billing/
│       └── BillingPlanCatalogService.cs
└── Views/
    └── BillingPlans/
        └── Index.cshtml

Database/
└── dbo/
    ├── Tables/
    │   └── PlanLimits.sql
    └── PostDeployment/
        └── SeedSettings.sql

Portal.Tests/
├── Billing/
└── Settings/

Portal.UiTests/
└── FB-041-subscription-limits-order.cs
```

**Decision on structure**: persisted order added to existing `PlanLimit` model/table; `BillingPlanCatalogService` sorts limits beforeBy creating `BillingPlanFeatureViewModel`; Razor view changes only if you need test-friendly locator. Database seedUpdates `ListOrder` along with tariff limits. Tests remain close to existing billing/settings/UI tests.

## Phase 0: Research

- `research.md`: Use `PlanLimits.ListOrder`, not `UsageLimitDisplaySettings.SortOrder`.
- Legacy/default order -> `research.md`: default `1000`, seed 1..6 for MVP rows, fallback `LimitKey` then `Id`.
- DB schema and indexing -> `research.md`: add a column through the Database project; a separate index for order is not needed for MVP due to the small set of plan limits.
- UI contract for Subscription -> `research.md`: existing card/list pattern `/Billing/Plans` is saved; UI references are verified.
- Observability/debug panel -> `research.md`: no new user errors and debug panel messages required.

## Phase 1: Design

**Data model**: [data-model.md](./data-model.md) describes the existing `Plan`, updated `PlanLimit.ListOrder`, immutable billing entities and view models.

**Contracts**: [contracts/subscription-limit-order.md](Z./contracts/subscription-limit-order.md) captures UI/service behavior for `/Billing/Plans`, order limit keys, fallback, schema/seed contract and regression expectations.

**Quick start/checkout**: [Zquickstart.md](Z./quickstart.md) includes build, backend tests, UI readiness/compose flow, UI filter, Database schema/seed checks, `.env.example` confirmation of no changes and service debug panel.

**Backlog closeout**: After successful implementation and validation, update only `FB-041` to `docs/Feature-Backlog.md` from `[ ]` to `[x]`until the final commit. If the implementation is blocked, leave `[ ]` and describe the blocker.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point at `specs/FB-041-subscription-limits-order/plan.md`.

## Tracking complexity

No violation of the constitution. No additional complexity exceptions are required.
