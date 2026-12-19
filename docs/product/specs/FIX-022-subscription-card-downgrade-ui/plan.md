# Subscription card downgrade UI labels and actions

** Branch**: `FIX-022-subscription-card-downgrade-ui` | **Date**: 2026-05-24 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FIX-022-subscription-card-downgrade-ui/spec.md`

## Summary

FIX-022 changes only customer-facing presentation to `/Billing/Plans`: scheduled downgrade/cancel target plan visually receives`Active`, outgoing paid plan receives header warning label `Cancels on <Date>`, Free card loses action button, paid card actionsZZXPH3ZZ/ZZXPH4ZZ. Stripe integration, webhook processing and entitlement timing remain unchanged.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Playwright  
**Warehouse**: MS SQL via EF Core; no schema changes required  
**Testing**: `Portal.Tests/Billing/*FIX022*`; `Portal.UiTests/FIX-022-subscription-card-downgrade-ui.cs` via `UiBrowserLauncher`  
**Target platform**: ASP.NET Core MVC Portal  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: no broad scans; reuse current user-scoped billing intent queries  
**Limitations**: preserve `/Billing/Plans`, antiforgery POST flow, confirmation dialog, Stripe integration, Debug Panel sanitization; no schema/frontend pipeline changes  
**Scale/volume**: scoped billing plan view model/catalog presentation logic, Razor markup/CSS, backend/UI tests, docs

## Constitutional review

GATE: passed to Phase 0 research. Retest after Phase 1 design: PASS. *

- **Architecture of MVC/Razor**: PASS - change stays in billing catalog view model and Razor view.
- **BRD Product.Name counted**: PASS - self-service subscription clarity belongs to MVP billing.
- **Feature Backlog item selected**: PASS - `FB-030`, `FB-029`; account-management visual residual in `FB-031`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md`, item `FIX-022`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-022-subscription-card-downgrade-ui`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-022-subscription-card-downgrade-ui`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-022): subscription-card-downgrade-ui`.
- **MVP/US market/out-of-scope checked**: PASS - no new provider scope.
- **UI/navigation agreed to plan**: PASS - owner specified exact label/action behavior.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - existing confirmation dialog/notifications preserved.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/ecommerce_payments.html`, `UILib/buttons.html`, `UILib/badges_labels.html`, `UILib/notifications.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-022-subscription-card-downgrade-ui.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected fail on old labels/actions.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS - UI test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema.
- **Business settings/tariffs are stored in the database**: PASS - existing data remains.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no new logging required; existing safe diagnostics preserved.
- **Runtime service debug panel applied correctly**: PASS - unchanged.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-022-subscription-card-downgrade-ui/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Models/Billing/BillingPlanViewModels.cs
├── Services/Billing/BillingPlanCatalogService.cs
└── Views/BillingPlans/Index.cshtml

Portal.Tests/
└── Billing/

Portal.UiTests/
└── FIX-022-subscription-card-downgrade-ui.cs
```

**Decision on structure**: provider integration remains untouched; presentation state belongs in catalog service/view model, Razor renders header labels/actions.

## Phase 0: Research

- Existing FIX-021 can already find scheduled period-end date from active scheduled intent.
- Need distinguish actual entitlement/current assignment from display-current target plan for card label only.
- `label label-warning` should replace under-button cancellation text, matching `UILib/badges_labels.html`.
- Equal card height should remain through fixed action area/min-height rather than adding nested cards.

## Phase 1: Design

**Data model**: no schema/model changes; add view-model presentation fields if needed, such as status label/style and whether the action slot is rendered.

**Contracts**:
- Scheduled target plan renders `Active` while outgoing paid plan renders `Cancels on <Date>`.
- Free never renders a button/form.
- Paid cards render `Subscribe` when selectable and `Cancel Subscription` when canceling the user's active paid subscription.
- The POST target remains existing plan id; no provider API behavior changes.

**Quick start/checkout**: [quickstart.md](quickstart.md) records pre-fix UI/backend evidence, backend regression, build, post-fix UI result, no-schema/security checks and final commit hash/blocker.

**Backlog closeout**: Bug Backlog moves to `[x]` only after pre/post trace, backend/build checks, no-schema/security checks and final commit.

**Agent context**: `AGENTS.md` updated between Spec Kit markers to this plan.

## Tracking complexity

No violation of the constitution.
