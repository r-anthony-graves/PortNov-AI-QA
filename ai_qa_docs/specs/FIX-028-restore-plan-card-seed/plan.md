# FIX-028 Restore plan card seed data

** Branch**: `FIX-028-restore-plan-card-seed` | **Date**: 2026-06-03 | ** Specification**: `specs/FIX-028-restore-plan-card-seed/spec.md`  
**Input data**: bug report and FB-042 implementation.

## Summary

Stop FB-042 UI tests and post-deploy seed from damaging shared subscription data: preserve existing provider setting values, preserve existing Stripe price ids, seed the full canonical limit/capability matrix, relax rename conflict checks to active visible conflicts, and align visible Subscription cards with the owner-provided tariff table.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Playwright, SQL Server  
**Warehouse**: MS SQL through EF Core and Database post-deploy seed  
**Testing**: xUnit `Portal.Tests`, `Portal.UiTests` with shared `UiBrowserLauncher`  
**Target platform**: ASP.NET Core MVC  
**Type of project**: modular monolith  
**Productivity objectives**: no runtime per-card repair work  
**Limitations**: no schema, no EF migrations, scoped Subscription card UI only
**Scale/volume**: seed/test repair plus scoped card presentation

## Constitutional review

- **Architecture of MVC/Razor**: PASS, scoped Razor view styling only.
- **BRD Product.Name counted**: PASS, restores subscription MVP.
- **Feature Backlog item selected**: NOT APPLICABLE, bugfix linked to FB-042/FB-030/FB-041.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `FIX-028`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-028-restore-plan-card-seed`.
- **Dedicated git branch created for bugfix**: PASS.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-028): restore plan card seed data`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, owner requested scoped Subscription card presentation update.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS, no new UI framework or navigation pattern.
- **UILib examples reviewed for UI/navigation**: PASS, `UILib/ecommerce_payments.html`, `UILib/widgets.html`, `UILib/buttons.html`.
- **UI tests for UI changes scheduled**: PASS, `Portal.UiTests/FIX-028-restore-plan-card-seed.cs` and `Portal.UiTests/FB-042-rename-plan-tiers.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS, no new secrets.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: PASS.
- **Schema sync with remote target database planned**: PASS, no schema diff; seed verification only.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS, existing diagnostics.
- **Runtime service debug panel applied correctly**: PASS, symptom verification only.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-028-restore-plan-card-seed/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code

```text
Database/dbo/PostDeployment/SeedSettings.sql
Portal/Services/Billing/BillingPlanCatalogService.cs
Portal/Services/EventNotifications/EventNotificationCapabilityService.cs
Portal/Views/BillingPlans/Index.cshtml
Portal.UiTests/FB-042-rename-plan-tiers.cs
Portal.UiTests/FIX-028-restore-plan-card-seed.cs
Portal.Tests/Billing/FB030_SelfServiceCheckoutTests.cs
Portal.Tests/Billing/FB042_PlanRenameSeedTests.cs
Portal.Tests/EventNotifications/FIX010_EventEmailCapabilityTests.cs
Portal.Tests/Settings/PlanCapabilityReaderTests.cs
Portal.Tests/Settings/SettingsTestData.cs
```

**Decision on structure**: repair seed behavior at its source, keep card display mapping in billing catalog service, and lock it with backend/static/browser UI tests.

## Phase 0: Research

- Root cause: FB-042 UI seed overwrites operational Stripe settings and price ids; seed only created a partial limits matrix.
- Root cause: post-deploy `ProviderSettings` MERGE overwrites existing values with defaults.
- Root cause: conflict detection blocks hidden legacy rows plus canonical rows, preventing post-deploy seed from repairing full limits.

## Phase 1: Design

**Data model**: no schema/model changes.

**Contracts**:
- Provider setting seed may insert missing defaults, but must not replace existing active `Value`.
- UI tests may insert missing test price rows, but must not overwrite existing provider price ids.
- Canonical tariff seed remains `Free`, `Pro`, `Business`.
- Subscription cards render requested tariff capabilities in owner-provided display order; runtime capability keys remain canonical DB-backed keys.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: Bug Backlog `FIX-028` closes only after pre/post UI trace, backend checks, build, and commit.

**Agent context**: update `AGENTS.md` to reference this plan while active.
