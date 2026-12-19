# Subscription retry after failed payment

** Branch**: `FIX-017-subscription-retry-after-failed-payment` | **Date**: 2026-05-24 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FIX-017-subscription-retry-after-failed-payment/spec.md`

## Summary

FIX-017 removes customer-facing tariff selection blocking after retryable failed/canceled/stale free-to-paid checkout attempt.Approach: distinguish retryable free-to-paid intentions from blocking provider changes, do not block cards/catalog for retryablepending, server-side supersede-old retryable intentions with a new attempt and terminalize unpaid checkout sessionwebhook as `Failed`.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Playwright  
**Warehouse**: MS SQL via EF Core; no schema changes required  
**Testing**: `Portal.Tests/Billing/FIX017_SubscriptionRetryAfterFailedPaymentTests.cs`; `Portal.UiTests/FIX-017-subscription-retry-after-failed-payment.cs` via `UiBrowserLauncher`  
**Target platform**: ASP.NET Core MVC Portal  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: Do not add extra DB roundtrips beyond reading/updating active intentions at Start  
**Limitations**: keep existing `/Billing/Plans` route, antiforgery POST flow, Debug Panel sanitization, Stripe provider idempotency; do not add UI ZZXPH1Z worker  
**Scale/volume**: scoped billing retry logic, catalog enabled-state, Stripe unpaid checkout status handling, tests/documentation

## Constitutional review

GATE: passed to Phase 0 research. Retest after Phase 1 design: PASS. *

- **Architecture of MVC/Razor**: PASS - Change remains in the existing MVC ZZXPH0Z
- **BRD Product.Name counted**: PASS - Self-service checkout recovery is included in the subscription MVP.
- **Feature Backlog item selected**: PASS - associated with `FB-030`, `FB-029`, residual lifecycle scope ZZXPH2ZZ/ZZXPH3ZZ.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md`, item `FIX-017`, open to evidence/checks/commit.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-017-subscription-retry-after-failed-payment`.
- **Dedicated git branch created for bugfix**: PASS is the current branch of `FIX-017-subscription-retry-after-failed-payment`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-017): subscription-retry-after-failed-payment`, stage only fix files.
- **MVP/US market/out-of-scope checked**: PASS - checkout retry is MVP; full reconciliation remains out of scope.
- **UI/navigation agreed to plan**: PASS - owner requested existing buttons not be blocked; no new UI.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - existing cards/buttons only.
- **Portal UI Conventions Complied with**: PASS - existing confirmation dialog/notifications kept; no new page-width banners.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/ecommerce_payments.html`, `UILib/buttons.html`, `UILib/notifications.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-017-subscription-retry-after-failed-payment.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected fail before production fix on disabled paid plan action with retryable pending intent.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter expected pass.
- **Playwright browser-launch contract saved**: PASS - UI test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS - no worker/reconciliation UI in this fix.
- **Security/config/data Rules Complied with**: PASS - no secrets/config changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Business settings/tariffs are stored in the database**: PASS - existing provider settings/plan prices remain DB-backed.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE - enum value already exists; no model/schema change.
- **Logging and error handling planned**: PASS - supersede/failure paths keep safe logs.
- **Runtime service debug panel applied correctly**: PASS - existing `Subscription` diagnostic remains sanitized.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-017-subscription-retry-after-failed-payment/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Services/Billing/
│   ├── BillingPlanCatalogService.cs
│   ├── BillingCheckoutIntentService.cs
│   └── StripeWebhookProcessor.cs
└── Views/BillingPlans/Index.cshtml

Portal.Tests/
└── Billing/FIX017_SubscriptionRetryAfterFailedPaymentTests.cs

Portal.UiTests/
└── FIX-017-subscription-retry-after-failed-payment.cs
```

**Decision on structure**: retry/blocking decision belongs in billing services; Razor view should consume `CanStartCheckout`; UI test captures user-facing button state.

## Phase 0: Research

- Current `BillingPlanCatalogService` treats `Created`, `Redirected`, `PendingConfirmation`, `ScheduledDowngrade` as one blocking pending set.
- Current `BillingCheckoutIntentService.StartAsync` also rejects any active intent in the same status set before resolving target plan.
- Current `StripeWebhookProcessor` applies paid checkout but leaves `checkout.session.completed` with `payment_status=unpaid` as non-terminal, so a failed checkout can continue to block.
- `BillingCheckoutIntentStatus.Superseded` already exists and can represent old retry attempts without schema changes.
- Risk: broad unlock could create duplicate checkout sessions and late webhook races. Scope must stay limited to free-to-paid checkout attempts and preserve blocking for scheduled downgrade/non-retryable subscription updates.

## Phase 1: Design

**Data model**: no schema/model changes. Existing `BillingCheckoutIntent.Status = Superseded/Failed` will be used.

**Contracts**:
- Catalog blocking predicate becomes "has non-retryable active billing change", not "has any active intent".
- Start predicate supersedes retryable free-to-paid active intents and blocks non-retryable active intents.
- Unpaid checkout session webhook marks intent `Failed`.

**Quick start/checkout**: [quickstart.md](quickstart.md) records pre-fix UI fail, backend regression, build, post-fix UI pass, no-schema/security checks and final commit hash/blocker.

**Backlog closeout**: Bug Backlog moves to `[x]` only after pre/post UI trace, backend/build checks, no-schema/security checks and final commit.

**Agent context**: `AGENTS.md` updated between Spec Kit markers to this plan.

## Tracking complexity

No violation of the constitution. Late successful webhook from superseded checkout remains documented as `FB-037` recovery/reconciliation scope.
