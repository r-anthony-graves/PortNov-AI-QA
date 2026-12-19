# Implementation plan: Stripe checkout finalization

** Branch**: `FIX-012-stripe-checkout-finalization` | **Date**: 2026-05-21 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FIX-012-stripe-checkout-finalization/spec.md`

## Summary

After a successful Stripe checkout, the Portal may remain with pending checkout intent if `invoice.paid` is not processed.Correction: make idempotent finalization also on `checkout.session.completed` only when the Stripe session has `payment_status=paid` or `no_payment_required`;The `customer.subscription.created/updated(active)` does not grant access by itself.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Stripe.NET, xUnit, Playwright  
**Warehouse**: MS SQL via EF Core; no schema changes required  
**Testing**: `Portal.Tests` for webhook/assignment logic, `Portal.UiTests` for `/Billing/Plans` state after webhook finalization  
**Target platform**: ASP.NET Core MVC Portal  
**Type of project**: modular monolith  
**Productivity objectives**: Webhook path remains single intent lookup + assignment service; no background jobs  
**Limitations**: Do not change the Stripe price/product setup, do not add EF migrations, do not change the billing UI layout  
**Scale/volume**: scoped backend bugfix `StripeWebhookProcessor` + tests/docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - UI remains Razor, fix in service layer.
- **BRD Product.Name counted**: PASS - paid subscription access for MVP.
- **Feature Backlog item selected**: PASS - `FB-030`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-012`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-012-stripe-checkout-finalization`.
- **Dedicated git branch created for bugfix**: PASS is the current branch of `FIX-012-stripe-checkout-finalization`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-012): stripe-checkout-finalization`, stage only fix files.
- **MVP/US market/out-of-scope checked**: PASS - checkout monetization blocker.
- **UI/navigation agreed to plan**: PASS - UI doesn't change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS views don't change.
- **Portal UI Conventions Complied with**: PASS - existing notifications/confirmation patterns untouched.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE - no UI layout decision.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-012-stripe-checkout-finalization.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - local DB webhook + `/Billing/Plans` assertion expected fail before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter expected pass.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS - reuse assignment service.
- **Security/config/data Rules Complied with**: PASS - existing Stripe signature validation remains.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema diff.
- **Business settings/tariffs are stored in the database**: PASS - existing provider settings/prices.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - existing webhook/provider event logging plus assignment logs.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-012-stripe-checkout-finalization/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Services/Billing/StripeWebhookProcessor.cs
Portal.Tests/Billing/
Portal.UiTests/FIX-012-stripe-checkout-finalization.cs
docs/Bug-Backlog.md
```

**Decision on structure**: The fix is in the billing webhook processor because the defect occurs when the provider confirmation is processed; the UI test checks the observable state on the existing `/Billing/Plans`.

## Phase 0: Research

- `checkout.session.completed` contains `payment_status`; ZZXPH2ZZ/ZZXPH3ZZ is a more stringent confirmation signal than `subscription.active` alone.
- `invoice.paid` applies intent but may be absent, come in an uncomfortable order or not be processed.
- `customer.subscription.created/updated` contains subscription status, metadata and price; active status is not sufficient confirmation to issue a paid plan, especially with async payment methods.
- Scheduled downgrade and unpaid/incomplete checkout sessions shall not apply in this path.

## Phase 1: Design

** Data model**: Existing billing entities; no new tables/columns.

**Contracts**: Existing Stripe webhook event support; internal helper in `StripeWebhookProcessor` finalizes checkout intents from paid checkout session or `invoice.paid`.

**Fast start / checks**: pre-fix UI fail, backend 'FB030|FIX012|StripeWebhookSupportedEvents`, post-fix UI pass, `dotnet build Portal/Portal.csproj`, no schema diff.

**Backlog closeout: Bug Backlog `FIX-012` is closed only after pre/post evidence and commit.

**Agent context**: `AGENTS.md` already indicates the FB-030 plan and bugfix process; no further update is required.

## Tracking complexity

No violations.
