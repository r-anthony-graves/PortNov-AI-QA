# Scheduled subscription cancellation blocks plan selection

** Branch**: `FIX-021-subscription-cancel-scheduled` | **Date**: 2026-05-24 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FIX-021-subscription-cancel-scheduled/spec.md`

## Summary

FIX-021 fixes scheduled period-end paid downgrade/cancellation flow: Stripe already plans cancel/change at period end, but PortalYou may leave change as a pending provider confirmation or not show the end date of your current paid plan.Continuation 2026-05-24: Basic -> Free and Gold -> Basic does not show an orange date after processed `customer.subscription.updated`.Webhook metadata points subscription `PlanId` at the target plan. Approach: Reproduce post-webhooktarget-plan state, receive label date from active scheduled intent for the current assignmentpending/blocking rules and standard Stripe paid selection flow.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Stripe.NET, Playwright  
**Warehouse**: MS SQL via EF Core; no schema changes required  
**Testing**: `Portal.Tests/Billing/*FIX021*`; `Portal.UiTests/FIX-021-subscription-cancel-scheduled.cs` via `UiBrowserLauncher`  
**Target platform**: ASP.NET Core MVC Portal  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: no broad scans; reuse existing user/customer/subscription scoped queries  
**Limitations**: preserve `/Billing/Plans`, antiforgery POST flow, Stripe webhook signature/idempotency, Debug Panel sanitization; no schema/frontend pipeline changes  
**Scale/volume**: scoped billing intent/provider state handling, plan card view model/view update, tests, docs, optional external diagnostic trace

## Constitutional review

GATE: passed to Phase 0 research. Retest after Phase 1 design: PASS. *

- **Architecture of MVC/Razor**: PASS - Change remains in existing billing services, view model and Razor view.
- **BRD Product.Name counted**: PASS - self-service downgrade/reactivation is included in the subscription MVP.
- **Feature Backlog item selected**: PASS - `FB-030`, `FB-029`; residual UI/lifecycle in `FB-031`/`FB-033`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md`, item `FIX-021`, open to evidence/checks/commit.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-021-subscription-cancel-scheduled`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-021-subscription-cancel-scheduled`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-021): subscription-cancel-scheduled`, stage only fix files.
- **MVP/US market/out-of-scope checked**: PASS - paid cancellation/reactivation is MVP; full billing account/customer portal remains out of scope.
- **UI/navigation agreed to plan**: PASS - owner specified label text/color/position.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - existing cards/buttons layout is preserved.
- **Portal UI Conventions Complied with**: PASS - existing confirmation dialog and notification stack preserved.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/ecommerce_payments.html`, `UILib/buttons.html`, `UILib/badges_labels.html`, `UILib/notifications.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-021-subscription-cancel-scheduled.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected fail/diagnostic on missing `Cancels on` and blocked Gold selection.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter expected pass after fix/deployment.
- **Playwright browser-launch contract saved**: PASS - UI test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS - no worker/reconciliation UI.
- **Security/config/data Rules Complied with**: PASS - no secrets/config changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Business settings/tariffs are stored in the database**: PASS - existing DB-backed prices/settings remain.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE - no model/schema change.
- **Logging and error handling planned**: PASS - safe debug/provider details only.
- **Runtime service debug panel applied correctly**: PASS - scheduled cancellation must not generate misleading pending debug message; no DB persistence.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-021-subscription-cancel-scheduled/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Models/Billing/
├── Services/Billing/
└── Views/Billing/Plans.cshtml

Portal.Tests/
└── Billing/

Portal.UiTests/
└── FIX-021-subscription-cancel-scheduled.cs
```

**Decision on structure**: scheduled cancellation belongs in billing service/view model state; Razor only renders the provided date and button enabled state.

## Phase 0: Research

- Current provider flow stores Stripe cancel-at-period-end/current-period-end on `BillingSubscription` and leaves a scheduled-downgrade intent pending after provider update.
- Stripe metadata uses target `planId`; webhook can update `BillingSubscription.PlanId` to Free/Basic even though active `UserPlanAssignment` remains Basic/Gold until period end.
- Current plan catalog likely treats any non-terminal pending intent as a blocking billing change, which makes scheduled cancellation indistinguishable from unresolved provider confirmation.
- UI currently renders plan card actions but has no dedicated `Cancels on` label under `Current plan`.
- Risk: allowing all actions during scheduled cancellation could create conflicting paid changes; fix should specifically allow Gold/paid target selection through existing Stripe flow while keeping true pending confirmations protected.
- Platform-test E2E cannot be completed post-fix until owner deploys this branch.

## Phase 1: Design

**Data model**: no schema/model changes; use existing `BillingSubscription` period/cancel fields and existing `BillingCheckoutIntent` `CurrentPlanId`, `TargetPlanId`, `ScheduledApplyAtUtc`, status/change kind.

**Contracts**:
- A paid subscription scheduled to cancel or downgrade at period end remains the current paid plan until the scheduled date.
- The current plan card receives nullable scheduled period-end date and renders `Cancels on <Date>`.
- For post-webhook target-plan subscription state, the current plan card date is resolved from the active scheduled intent tied to the current plan assignment, not from `BillingSubscription.PlanId` alone.
- Scheduled paid-to-Free cancellation is not a blocking `pendingBillingChange` for selecting Gold.
- True pending provider confirmations remain blocking unless existing retry/supersede rules explicitly allow them.

**Quick start/checkout**: [quickstart.md](quickstart.md) records pre-fix backend/UI evidence, backend regression, build, post-fix UI result or deployment blocker, no-schema/security checks and final commit hash/blocker.

**Backlog closeout**: Bug Backlog moves to `[x]` only after pre/post trace, backend/build checks, no-schema/security checks and final commit. If platform-test is not deployed, closeout must explicitly record owner deployment blocker or owner-confirmed external pass.

**Agent context**: `AGENTS.md` updated between Spec Kit markers to this plan.

## Tracking complexity

No violation of the constitution. Full recovery/reconciliation for old stuck provider events remains `FB-037` scope unless owner requests a separate recovery fix.
