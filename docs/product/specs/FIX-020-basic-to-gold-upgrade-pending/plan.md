# Basic to Gold upgrade remains pending

** Branch**: `FIX-020-basic-to-gold-upgrade-pending` | **Date**: 2026-05-24 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FIX-020-basic-to-gold-upgrade-pending/spec.md`

## Summary

FIX-020 fixes paid upgrade Basic -> Gold, which after the Stripe subscription update remains `PendingConfirmation` and blockstariff choice. Approach: play pending `PaidUpgrade`, add backend regression to provider confirmation, thenApply confirmed paid upgrade through existing assignment service without changing schema/UI layout.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Stripe.NET, Playwright  
**Warehouse**: MS SQL via EF Core; no schema changes required  
**Testing**: `Portal.Tests/Billing/FIX020_BasicToGoldUpgradePendingTests.cs`; `Portal.UiTests/FIX-020-basic-to-gold-upgrade-pending.cs` via `UiBrowserLauncher`  
**Target platform**: ASP.NET Core MVC Portal  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: Provider matching should prefer ZZXPH0Z constrained queries  
**Limitations**: preserve `/Billing/Plans`, antiforgery POST flow, Stripe webhook signature/idempotency, Debug Panel sanitization; no schema/frontend pipeline changes  
**Scale/volume**: scoped billing webhook/provider confirmation handling, tests, docs, optional external diagnostic trace

## Constitutional review

GATE: passed to Phase 0 research. Retest after Phase 1 design: PASS. *

- **Architecture of MVC/Razor**: The change remains in the existing services/controller/view model contracts.
- **BRD Product.Name counted**: PASS - Self-service upgrade is included in the subscription MVP.
- **Feature Backlog item selected**: PASS - `FB-030`, `FB-029`; residual lifecycle in `FB-033`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md`, item `FIX-020`, open to evidence/checks/commit.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-020-basic-to-gold-upgrade-pending`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-020-basic-to-gold-upgrade-pending`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-020): basic-to-gold-upgrade-pending`, stage only fix files.
- **MVP/US market/out-of-scope checked**: PASS - paid upgrade is MVP; full reconciliation/customer portal remains out of scope.
- **UI/navigation agreed to plan**: PASS - no new UI; existing `Subscription` flow is preserved.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - plan cards/confirmation/notifications unchanged.
- **Portal UI Conventions Complied with**: PASS - existing confirmation dialog and notification stack preserved.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/ecommerce_payments.html`, `UILib/buttons.html`, `UILib/modal_window.html`, `UILib/notifications.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-020-basic-to-gold-upgrade-pending.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected fail/diagnostic on Basic -> Gold pending state.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter expected pass after fix/deployment.
- **Playwright browser-launch contract saved**: PASS - UI test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS - no worker/reconciliation UI.
- **Security/config/data Rules Complied with**: PASS - no secrets/config changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Business settings/tariffs are stored in the database**: PASS - existing DB-backed prices/settings remain.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE - no model/schema change.
- **Logging and error handling planned**: PASS - safe provider/debug details only.
- **Runtime service debug panel applied correctly**: PASS - existing sanitized diagnostics used; no DB persistence.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-020-basic-to-gold-upgrade-pending/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
└── Services/Billing/
    ├── BillingCheckoutIntentService.cs
    ├── StripeSubscriptionChangeService.cs
    └── StripeWebhookProcessor.cs

Portal.Tests/
└── Billing/FIX020_BasicToGoldUpgradePendingTests.cs

Portal.UiTests/
└── FIX-020-basic-to-gold-upgrade-pending.cs
```

**Decision on structure**: provider confirmation and intent application belong in billing services; Razor view should continue consuming current view model state.

## Phase 0: Research

- Current `BillingCheckoutIntentService.StartAsync` creates `PaidUpgrade` intent and delegates provider update to `IStripeSubscriptionChangeService`.
- Current `StripeSubscriptionChangeService` returns `PendingConfirmation` for immediate paid upgrade after Stripe subscription update.
- Current `StripeWebhookProcessor` applies `checkout.session.completed` and `invoice.paid` intents, but active `customer.subscription.updated` currently only upserts subscription and does not apply paid upgrade.
- Risk: applying any active subscription update could grant wrong plans. Matching must be constrained to non-terminal `PaidUpgrade`/after-provider-confirmation intent with same subscription/user and preferably metadata `checkoutIntentId`/`planId`.
- Platform-test E2E cannot be completed post-fix until owner deploys this branch.

## Phase 1: Design

**Data model**: no schema/model changes. Existing `BillingCheckoutIntent.Status = Confirmed/Applied` and `UserPlanAssignments` are used.

**Contracts**:
- `customer.subscription.updated(active)` may confirm a pending `PaidUpgrade` when metadata/subscription/user match the intent.
- `invoice.paid` continues to apply matching after-provider-confirmation intents and must cover paid upgrade as well as checkout.
- Terminal or scheduled downgrade intents remain ignored by paid-upgrade application.

**Quick start/checkout**: [quickstart.md](quickstart.md) records pre-fix backend/UI evidence, backend regression, build, post-fix UI result or deployment blocker, no-schema/security checks and final commit hash/blocker.

**Backlog closeout**: Bug Backlog moves to `[x]` only after pre/post trace, backend/build checks, no-schema/security checks and final commit. If platform-test is not deployed, closeout must explicitly record owner deployment blocker or owner-confirmed external pass.

**Agent context**: `AGENTS.md` updated between Spec Kit markers to this plan.

## Tracking complexity

No violation of the constitution. Full replay/reconciliation for already-stuck provider events remains `FB-037` scope unless owner requests a separate recovery fix.
