# Subscription settings UI cleanup

** Branch**: `FIX-013-subscription-settings-ui` | **Date**: 2026-05-22 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FIX-013-subscription-settings-ui/spec.md`

## Summary

Move entry point tariffs from sidebar to `User Settings -> Subscription`, simplify billing page to fare cards, add DB-backed`Plan.IsVisible`, hide all plans except `Free`, `Basic`, `Gold`, and consider `Free` current fallback for usersNo active assignment.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Bootstrap/INSPINIA, Font Awesome, xUnit, Playwright  
**Warehouse**: MS SQL via EF Core; schema source of truth in `Database`, no EF migrations  
**Testing**: `Portal.Tests`, `Portal.UiTests`  
**Target platform**: ASP.NET Core MVC Portal  
**Type of project**: modular monolith  
**Productivity objectives**: catalog query remains small; add one boolean filter  
**Limitations**: Save route `/Billing/Plans`, existing checkout ZZXPH1Z behavior, no new frontend dependencies  
**Scale/volume**: scoped UI/navigation/data-model fix

## Constitutional review

- **Architecture of MVC/Razor**: PASS - changes stay in Razor views/services.
- **BRD Product.Name counted**: PASS - subscription management MVP path.
- **Feature Backlog item selected**: PASS - related `FB-030` and `FB-035`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `FIX-013`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-013-subscription-settings-ui`.
- **Dedicated git branch created for bugfix**: PASS - branch created before docs/tests/code.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-013): subscription-settings-ui`, stage only FIX-013 files.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - user requested User Settings/Subscription explicitly.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - existing confirmation dialog remains.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/profile.html`, `UILib/layouts.html`, `UILib/ecommerce_payments.html`, `UILib/buttons.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-013-subscription-settings-ui.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected failing UI trace before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter expected pass.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: PASS - `Plans.sql` updated.
- **Business settings/tariffs are stored in the database**: PASS - `IsVisible` is DB-backed.
- **Schema sync with remote target database planned**: PASS - add non-null bit with default, then seed/backfill visibility.
- **EF Core Models and Database Project aligned**: PASS planned.
- **Logging and error handling planned**: PASS - existing billing logs remain safe.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-013-subscription-settings-ui/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── tasks.md
```

```text
Portal/Views/Shared/_Navigation.cshtml
Portal/Views/BillingPlans/Index.cshtml
Portal/Services/Billing/BillingPlanCatalogService.cs
Portal/Services/Billing/BillingCheckoutIntentService.cs
Portal/Models/Settings/SettingsModels.cs
Portal/Data/ApplicationDbContext.cs
Database/dbo/Tables/Plans.sql
Database/dbo/PostDeployment/SeedSettings.sql
Portal.Tests/Billing/FB030_SelfServiceCheckoutTests.cs
Portal.UiTests/FIX-013-subscription-settings-ui.cs
```

**Decision on structure**: Navigation/view changes stay in Razor; data visibility is owned by `Plans`; catalog/checkout services enforce visible selectable plans.

## Phase 0: Research

- Existing User Settings dropdown is `_Navigation.cshtml` `.profile-element`; add `Subscription` there.
- Existing billing route can remain `/Billing/Plans`; only labels/page title change.
- `Plan.IsActive` means business row active; `Plan.IsVisible` should be UI/selectability.
- New-user Free current should be catalog fallback, not automatic DB assignment side effect.

## Phase 1: Design

**Data model**: Add `Plan.IsVisible bool = true`; Database column with default; seed/backfill sets only Free/Basic/Gold visible.

**Contracts**: `/Billing/Plans` GET still returns billing catalog page; POST `Start` rejects hidden plans by target query filter.

**Fast start / checks**: pre-fix UI fail, backend 'FB030|FIX013|SettingsDbMapping`, build Portal, post-fix UI pass, schema SQL review.

**Backlog closeout**: Bug Backlog `FIX-013` closes only after evidence and commit.

**Agent context**: Existing `AGENTS.md` already references FB-030 plan and UI conventions; no update required.

## Tracking complexity

No violations.
