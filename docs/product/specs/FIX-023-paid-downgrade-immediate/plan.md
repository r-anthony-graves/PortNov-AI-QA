# Implementation plan: Paid downgrade applies immediately

** Branch**: `FIX-023-paid-downgrade-immediate` | **Date**: 2026-05-24 | ** Specification**: `specs/FIX-023-paid-downgrade-immediate/spec.md`
**Input data**: specification from `specs/FIX-023-paid-downgrade-immediate/spec.md`

## Summary

Sync Portal lifecycle with Stripe: paid-to-paid downgrade Gold -> Basic should go through the providerSubscription change: Basic; only paid-to-Free remains period-end scheduledcancellation.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Stripe module
**Warehouse**: MS SQL via EF Core; schema changes not planned
**Testing**: xUnit `Portal.Tests`, Playwright `Portal.UiTests` via `UiBrowserLauncher`
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: No special requirements
**Limitations**: Free -> paid checkout, paid upgrade, auth/antiforgery, webhook signature/idempotency, Database schema
**Scale/volume**: billing checkout intent timing, Stripe subscription change mapping, catalog blocking/display tests, Subscription UI trace

## Constitutional review

- **Architecture of MVC/Razor**: PASS - changes existing billing service/UI tests.
- **BRD Product.Name counted**: PASS - self-service subscription billing.
- **Feature Backlog item selected**: PASS - `FB-030`, `FB-029`, related future `FB-033`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-023`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-023-paid-downgrade-immediate`.
- **Dedicated git branch created for bugfix**: PASS - branch created before backlog/spec/tests/code changes.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-023): paid-downgrade-immediate`.
- **MVP/US market/out-of-scope checked**: PASS - core subscription management.
- **UI/navigation agreed to plan**: PASS - no new navigation, existing Subscription UI semantics.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - existing confirmation dialog/notifications.
- **UILib examples reviewed for UI/navigation**: PASS - reuse FIX-022 references `UILib/ecommerce_payments.html`, `UILib/buttons.html`, `UILib/badges_labels.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-023-paid-downgrade-immediate.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - planned before production code changes.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - no secrets/config/schema expected.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema change.
- **Business settings/tariffs are stored in the database**: PASS - existing plan prices.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - reuse existing logs, verify no new unsafe logs.
- **Runtime service debug panel applied correctly**: PASS - no new debug persistence.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-023-paid-downgrade-immediate/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Services/Billing/
Portal/Models/Billing/
Portal/Views/BillingPlans/
Portal.Tests/Billing/
Portal.UiTests/
```

**Decision on structure**: amend only billing services/view model tests and Subscription UI trace; no controllers/schema/config changes expected.

## Phase 0: Research

- Inspect `BillingCheckoutIntentService.DetermineApplyTiming`, Stripe subscription change service and webhook application path.
- Inspect current FIX-020/FIX-021/FIX-022 billing tests for reusable helpers and expected semantics.
- Confirm there is no need for new enum values/schema.

## Phase 1: Design

**Data model**: existing `BillingCheckoutIntent.ChangeKind=PaidDowngrade`, `ApplyTiming=AfterProviderConfirmation` or equivalent immediate-provider timing; `PaidToFreeDowngrade` remains `PeriodEnd` and `ScheduledDowngrade`.

**Contracts**: existing `POST /Billing/Plans/Start` and webhook confirmation path; no route changes.

**Quick start/checkout**: see `quickstart.md`; mandatory pre/post UI trace and backend regression.

**Backlog closeout**: update `docs/Bug-Backlog.md` only after checks.

**Agent context**: update `AGENTS.md` plan path to `specs/FIX-023-paid-downgrade-immediate/plan.md`.

## Tracking complexity

No constitution violations.
