# Implementation Plan: Rate selection and self-service checkout

** Branch**: `FB-030-self-service-checkout` | **Date**: 2026-05-19 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FB-030-self-service-checkout/spec.md`

## Summary

FB-030 adds an authorized `Billing/Plans` page, where the user sees the current Free/Basic/Gold tariff, billing status andYou can choose a new tariff. Switching to a paid fare is done through Stripe-hosted Checkout, and update/downgrade is the existing one.Concrete Stripe billing module without generic gateway abstraction. The `UserPlanAssignments` is changed toInternally normalized billing state: upgrade applies after trusted provider confirmation, downgradeplanned at the end of the current paid period, and downgrade for non-payment is applied immediately when the Portal billingRecords show a lack of sufficient paid entitlement.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Stripe.net `50.3.0`, existing FB-029 billing services (Z`BillingStatusReader`, `PlanBillingPriceReader`, ZZXPH3Z, ZZZ`StripeWebhookProcessor`)  
**Warehouse**: MS SQL via EF Core for business data and billing records; schema managed by `Database` project, then synchronized with remote target database via schema compare/sync; EF migrations prohibited  
**Testing**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB030` for backend/unit-integration checks; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB030` for Playwright UI smoke/regression via `Portal.UiTests/UiBrowserLauncher.cs`; feature-specific UI class/test names must contain `FB030`  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: `GET /Billing/Plans` must not execute Stripe API calls; provider interaction is allowed only in POST action/service for checkout/change. Page render must rely on local DB records FB-029.  
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow; do not addlocal card form, Payment Element, public pricing page, customer portal, invoice/tax flow, generic multi-providerabstraction or background worker  
**Scale/volume**: one new billing plans page, sidebar navigation item, checkout/change controller actions, checkout intenttable, focused billing services, Stripe checkout/subscription-change integration, internal non-payment downgrade evaluation, backend testsOne feature-specific UI test file

## Constitutional review

GATE: passed to Phase 0 research. Re-check after Phase 1 design is also PASS. *

- **Architecture of MVC/Razor**: PASS - feature is implemented through the ASP.NET Core MVC controller, Razor view and existing layout/sidebar.
- **BRD Product.Name counted**: PASS - `docs/Product.Name-BRD.md` sections 8, 10, 11: Free/Basic/Gold, subscription model MVP, Stripe as MVP provider, no direct billing/invoices.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-030: Fare selection and self-service checkout'.
- **Feature Backlog Closeout Planned**: PASS - after successful implementation and checks, update exactly the FB-030 string to `docs/Feature-Backlog.md` from `[ ]` to the final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `specs/FB-030-self-service-checkout`, branch `FB-030-self-service-checkout`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - scoped to B2C MVP Stripe subscription checkout; ZZXPH0ZZ/ZZXPH1ZZ/ZZXPH2ZZ/ZZXPH3ZZ/ZZXPH4ZZ remain out of scope.
- **UI/navigation agreed to plan**: PASS - owner choice `1-A`: standalone `Billing/Plans` page in left menu; owner choice `2-A`: upgrade immediate after provider confirmation, downgrade at period end; owner follow-up: non-payment downgrade applies immediately from internal normalized billing state in FB-030.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - planned `ibox`, Bootstrap grid/buttons, Font Awesome nav/action icons.
- **Portal UI Conventions Complied with**: PASS - `_Layout`, `_Navigation`, `_TopNavbar`, shared confirmation dialog for downgrade/destructive timing, TempData/shared notifications for checkout return/error states.
- **UILib examples reviewed for UI/navigation**: PASS - references: `UILib/ecommerce_products_grid.html`, `UILib/ecommerce_product_list.html`, `UILib/widgets.html`, `UILib/buttons.html`, `UILib/notifications.html`, `UILib/sweetalert.html`; anti-reference: `UILib/ecommerce_payments.html` because local card form is forbidden.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-030-self-service-checkout.cs`; readiness check `GET http://localhost:64921/Chats`; if needed start `docker compose -f Util/docker-compose.yml up --build -d`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature test must use `Portal.UiTests/UiBrowserLauncher.cs`; no direct `playwright.Chromium.LaunchAsync(...)` in feature-specific tests.
- **No accidental complication/distributed components**: PASS - no queue/microservice/worker; concrete Stripe module only.
- **Security/config/data Rules Complied with**: PASS - no secrets, no raw Stripe payload/card data in Portal, no PII in logs, internal normalized billing state gates plan assignment changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - FB-029 already added Stripe secret placeholders; FB-030 uses existing `Billing__Stripe__SecretKey`/`Billing__Stripe__WebhookSecret` and DB-backed price mappings.
- **Database Project: Source of Truth for Schema**: PASS - add `Database/dbo/Tables/BillingCheckoutIntents.sql` and include it in `Database.sqlproj`; no EF migrations.
- **Business settings/tariffs are stored in the database**: PASS - plan cards use `Plans`, limits/capabilities and `PlanBillingPrices`, not hardcoded Stripe price IDs.
- **Schema sync with remote target database planned**: PASS - quickstart requires Database project schema compare/sync and post-sync SQL checks.
- **EF Core Models and Database Project aligned**: PASS - add matching EF entity/configuration/DbSet for `BillingCheckoutIntent`.
- **Logging and error handling planned**: PASS - safe failure categories, TempData notifications, structured Serilog events without secrets/PII.
- **Tests/tests added or scheduled**: PASS - backend service/controller tests, webhook/assignment idempotency tests, UI smoke tests and schema checks.
- **Documentation and specifications in Russian**: PASS - spec/plan/research/data-model/quickstart are Russian.

## Structure of the project

### Documentation of this feature

```text
specs/FB-030-self-service-checkout/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── checklists/
│   └── requirements.md
└── contracts/
    ├── checkout-flow-contract.md
    ├── billing-checkout-service-contract.md
    ├── stripe-checkout-contract.md
    └── ui-contract.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── BillingPlansController.cs
├── Views/
│   ├── BillingPlans/
│   │   └── Index.cshtml
│   └── Shared/
│       └── _Navigation.cshtml
├── Models/
│   └── Billing/
│       ├── BillingModels.cs
│       └── BillingPlanViewModels.cs
├── Services/
│   └── Billing/
│       ├── BillingCheckoutContracts.cs
│       ├── BillingPlanCatalogService.cs
│       ├── BillingCheckoutIntentService.cs
│       ├── BillingPlanAssignmentService.cs
│       ├── BillingEntitlementEvaluationService.cs
│       ├── StripeCheckoutSessionService.cs
│       └── StripeSubscriptionChangeService.cs
├── Data/
│   └── ApplicationDbContext.cs
└── Program.cs

Portal.Tests/
└── Billing/
    ├── BillingCheckoutIntentServiceTests.cs
    ├── BillingPlanAssignmentServiceTests.cs
    ├── BillingEntitlementEvaluationServiceTests.cs
    ├── StripeCheckoutSessionServiceTests.cs
    └── BillingPlansControllerTests.cs

Portal.UiTests/
└── FB-030-self-service-checkout.cs

Database/
├── dbo/Tables/
│   └── BillingCheckoutIntents.sql
└── Database.sqlproj
```

**Decision on structure**: UI remains in the standard MVC/Razor Portal layer. Billing orchestration is added next toFB-029 services in `Portal/Services/Billing` to reuse existing Stripe/config/status readers. `BillingCheckoutIntent` added to `Portal/Models/Billing` and Database projectAs a correlation/audit object between user action, Stripe provider state and `UserPlanAssignments`. New frontend frameworks, genericGateway layers and EF migrations are not included.

## Phase 0: Research

- Stripe-hosted checkout flow, return URL semantics and webhook trust boundary resolved in [research.md](./research.md).
- Upgrade/downgrade timing resolved in [research.md](./research.md): upgrade after trusted provider confirmation; voluntary downgrade scheduled at paid period end; non-payment/no paid entitlement downgrade applies immediately from internal normalized billing state.
- UI/navigation references resolved in [research.md](./research.md): standalone `Billing/Plans`, product-card grid, status widgets, shared notifications/confirmation.
- Database/schema process resolved in [research.md](./research.md) and [quickstart.md](./quickstart.md): Database project source of truth, schema compare/sync, no migrations.
- Security/config rules resolved in [research.md](./research.md): no card fields, no raw payload storage, no hardcoded Stripe price IDs/secrets.

## Phase 1: Design

**Data model**: [data-model.md](./data-model.md) defines `BillingCheckoutIntent`, statuses, relationships to users/plans/billing records/plan assignments, state transitions and validation rules. Existing entities `Plans`, `PlanBillingPrices`, `BillingCustomers`, `BillingSubscriptions`, `BillingPayments`, `BillingProviderEvents`, `UserPlanAssignments` remain canonical; plan rank is read from `Plans.SortOrder`.

**Contracts**: Controller/UI/service/provider contracts are defined in [contracts/checkout-flow-contract.md](./contracts/checkout-flow-contract.md), [contracts/billing-checkout-service-contract.md](./contracts/billing-checkout-service-contract.md), [contracts/stripe-checkout-contract.md](./contracts/stripe-checkout-contract.md) and [contracts/ui-contract.md](./contracts/ui-contract.md).

**Quick start/checkout**: [quickstart.md](./quickstart.md) documents build/test commands, `.env.example` checks, Stripe price/secret scans, UI readiness/compose flow, Playwright command, Database project/schema sync checks and backlog closeout.

**Backlog closeout**: For `FB-030`, after implementation and passing checks update only `docs/Feature-Backlog.md` FB-030 checkbox from `[ ]` to `[x]` before final commit. If any blocker remains, leave `[ ]` and document blocker in final report.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to reference `specs/FB-030-self-service-checkout/plan.md`.

## Tracking complexity

No violation of the constitution. No further agreed complications are required.
