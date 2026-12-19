# Implementation Plan: Billing Foundation and Payment Provider

** Branch**: `FB-029-billing-foundation` | **Date**: 2026-05-19 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FB-029-billing-foundation/spec.md`

## Summary

FB-029 adds a billing foundation on top of existing tariffs and `UserPlanAssignments`: internal normalized billing recordsZZXPH1ZZ/ZZXPH2ZZ, concrete Stripe billing module with DB-backed feature flags/settings, secure Stripe webhook endpoint, idempotency/audit forProvider events, plan-to-Stripe-price mappings and `.env.example` placeholders for Stripe secrets. Generic payment gatewayabstraction is not entered; FB-029 does not change `UserPlanAssignments` and does not implement checkout/customer portal UI flows.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC/controllers, EF Core, Identity, Serilog, existing `ProviderSettings`/`RuntimeSettings`, official Stripe .NET SDK (`Stripe.net`, version resolved during implementation), DotNetEnv/runtime configuration for local secrets  
**Warehouse**: MS SQL via EF Core for billing records, provider events, Stripe flags/settings and plan price mappings; schememanaged by the `Database` project, then synchronized with the remote target database via schema compare/sync; EF migrationsforbidden  
**Testing**: `dotnet test Portal.Tests/Portal.Tests.csproj` for billing services/webhook/configuration; `dotnet build Portal.sln`; UI smoke only if routing/startup is affected  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: Separate numerical performance goals for FB-029 are not yet specified; webhook processing should avoid external long operations and maintain retry-safe/idempotent behavior.  
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow; do not entergeneric multi-provider gateway abstraction; do not change `UserPlanAssignments` to FB-029; do not save raw Stripe payload/card data/secrets;checkout/customer portal flows remain ZZXPH3ZZ/ZZXPH4ZZ  
**Scale/volume**: One concrete Stripe module, one inbound webhook endpoint, 4-5 billing tables, Stripe provider settings/flags seed, focused backend tests, no new UI

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - Add controller endpoint/services/models inside the existing Portal MVC monolith; Razor UI does not change.
- **BRD Product.Name counted**: PASS corresponds to [docs/Product.Name-BRD.md](../../docs/Product.Name-BRD.md) sections 5.0, 6.6, 7, 8, 11.
- **Feature Backlog item selected**: PASS - implements [FB-029] (../../docs/Feature-Backlog.md) from the Billing and Payment section.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch/spec `FB-029-billing-foundation`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - subscription foundation is included in MVP; invoices/tax/direct billing and checkout/customer portal UI outside scope.
- **UI/navigation agreed to plan**: PASS spec detects no UI/navigation changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - UI doesn't change.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - tabs/confirmation dialog/notifications does not change.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE - spec explicitly states that the UI is not included in FB-029.
- **UI tests for UI changes scheduled**: No new UI flows; startup smoke only if routing changes require it.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: NOT APPLICABLE - feature-specific Playwright tests are not scheduled.
- **No accidental complication/distributed components**: PASS - no queue/microservice/background worker; concrete Stripe module only; generic gateway abstraction explicitly rejected.
- **Security/config/data Rules Complied with**: PASS - secrets through runtime env references, DB-backed non-secret settings, signature validation, idempotency, no raw payload persistence.
- **`.env.example` Updated for New Connections/Integrations**: PASS - planned variables: `Billing__Stripe__SecretKey`, `Billing__Stripe__WebhookSecret`; safe placeholders only.
- **Database Project: Source of Truth for Schema**: PASS - all billing schema changes go through `Database/dbo/Tables/*.sql` and `Database.sqlproj`.
- **Business settings/tariffs are stored in the database**: PASS - Stripe flags/settings and plan price mappings are DB-backed.
- **Schema sync with remote target database planned**: PASS - schema compare/sync and post-sync checks in [quickstart.md](./quickstart.md).
- **EF Core Models and Database Project aligned**: PASS - plan requires matching `Portal/Models/Billing`, `ApplicationDbContext`, and `Database` objects.
- **Logging and error handling planned**: PASS - Serilog event categories and safe diagnostics captured in spec/research/contracts.
- **Tests/tests added or scheduled**: PASS - focused `Portal.Tests` coverage for config, webhook, status mapping, idempotency, provider mode and no assignment mutation.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FB-029-billing-foundation/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── billing-service-contract.md
│   ├── stripe-configuration-contract.md
│   └── stripe-webhook-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── BillingWebhooksController.cs        # inbound Stripe webhook endpoint
├── Data/
│   └── ApplicationDbContext.cs             # DbSet + model mapping
├── Models/
│   └── Billing/
│       └── BillingModels.cs                # EF/runtime billing entities and enums
├── Services/
│   └── Billing/
│       ├── BillingLogEvents.cs
│       ├── BillingStatusMapper.cs
│       ├── BillingStatusReader.cs
│       ├── StripeBillingConfiguration.cs
│       ├── StripeBillingConfigurationValidator.cs
│       └── StripeWebhookProcessor.cs
└── .env.example                            # Stripe placeholders

Portal.Tests/
└── Billing/
    ├── BillingStatusMappingTests.cs
    ├── StripeBillingConfigurationTests.cs
    └── StripeWebhookProcessorTests.cs

Database/
├── Database.sqlproj
├── dbo/Tables/
│   ├── BillingCustomers.sql
│   ├── BillingSubscriptions.sql
│   ├── BillingPayments.sql
│   ├── BillingProviderEvents.sql
│   └── PlanBillingPrices.sql
└── dbo/PostDeployment/SeedSettings.sql     # Stripe flags/settings seed
```

**Decision on structure**: create a separate area of `Portal/Services/Billing` and `Portal/Models/Billing` because the Stripe foundation does not belong to the Stripe Foundation.existing quotas/settings/event-notification services. Inbound webhook controller remains thin and delegates validation/mapping/persistence to services. `Database`ZZreceives only dbo tables/reference seed; EF migrations are not used. UI directories are not affected.

## Phase 0: Research

- Concrete Stripe module vs generic gateway -> resolved in [research.md](./research.md): use concrete Stripe module with normalized Portal billing records.
- Stripe feature flags/settings placement -> resolved in [research.md](./research.md): use DB-backed `ProviderSettings` and env secret references.
- ProviderMode test/live separation -> resolved in [research.md](./research.md): persist `ProviderMode` and include it in uniqueness/idempotency.
- Supported Stripe events and unsupported handling -> resolved in [research.md](./research.md): map six supported events, store valid unsupported events as ignored.
- `UserPlanAssignments` boundary -> resolved in [research.md](./research.md): FB-029 never mutates tariff assignments.
- Webhook endpoint/security response policy -> resolved in [contracts/stripe-webhook-contract.md](./contracts/stripe-webhook-contract.md): raw body only transiently used for signature verification; no raw payload persistence.
- Database/schema and remote sync -> resolved in [quickstart.md](./quickstart.md): Database project tables, schema compare, post-sync verification.

## Phase 1: Design

**Data model**: [data-model.md](./data-model.md) defines `BillingCustomer`, `BillingSubscription`, `BillingPayment`, `BillingProviderEvent`, `PlanBillingPrice`, normalized statuses, `ProviderMode`, uniqueness and state transitions.

**Contracts**: [billing-service-contract.md](./contracts/billing-service-contract.md) covers internal service boundaries without generic gateway abstraction; [stripe-configuration-contract.md](./contracts/stripe-configuration-contract.md) covers DB-backed flags/settings and env references; [stripe-webhook-contract.md](./contracts/stripe-webhook-contract.md) covers inbound webhook route, supported event mapping, idempotency and responses.

**Quick start/checkout**: [quickstart.md](./quickstart.md) documents build/test commands, `.env.example` checks, Stripe placeholders, backend tests, schema compare/sync checks, post-sync SQL verification and UI smoke conditions.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-029-billing-foundation/plan.md`.

## Review of the Constitution after Design

- **Architecture of MVC/Razor**: PASS - design keeps MVC/controller/service boundaries and no UI surface.
- **BRD/Backlog/MVP alignment**: PASS - artifacts stay scoped to FB-029 foundation and Stripe concrete module.
- **UI/navigation/UILib**: NOT APPLICABLE - no UI changes; FB-030/FB-031 will handle UI decisions separately.
- **Security/config/data**: PASS - env placeholders, DB-backed flags, webhook signature validation, idempotency and no raw payload persistence specified.
- **Database workflow**: PASS - Database project objects, schema diff, sync risks and post-sync checks specified.
- **Testing/observability**: PASS - backend tests and Serilog-safe event categories specified.

## Tracking complexity

> Fill in only if there are violations of constitutional review that have been explicitly agreed upon.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
