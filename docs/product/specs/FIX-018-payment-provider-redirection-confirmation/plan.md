# Payment provider redirection confirmation

** Branch**: `FIX-018-payment-provider-redirection-confirmation` | **Date**: 2026-05-24 | ** Specification**: [spec.md](spec.md)
**Input data**: specification from `specs/FIX-018-payment-provider-redirection-confirmation/spec.md`

## Summary

FIX-018 fills in shared confirmation dialog for free-to-paid subscription checkout and paid upgrade: instead of emptybody or generic `Switch to Gold now?` user will see the title `Payment provider redirection` and clear text about the protected Stripe checkout with a returnPortal.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Playwright
**Warehouse**: MS SQL via EF Core; no schema changes required
**Testing**: `Portal.Tests/Billing/FB030_SelfServiceCheckoutTests.cs`; `Portal.UiTests/FIX-018-payment-provider-redirection-confirmation.cs` via `UiBrowserLauncher`
**Target platform**: ASP.NET Core MVC Portal
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: No additional DB roundtrips; only view model copy fields
**Limitations**: save `/Billing/Plans`, antiforgery POST, shared confirmation dialog, Stripe settings, no new UI framework/dependencies/schema
**Scale/volume**: scoped billing catalog view model + Razor data attributes + tests/docs

## Constitutional review

GATE: passed to Phase 0 research. Retest after Phase 1 design: PASS. *

- **Architecture of MVC/Razor**: PASS - Change remains in existing service/view.
- **BRD Product.Name counted**: PASS corresponds to subscription checkout MVP.
- **Feature Backlog item selected**: PASS is associated with `FB-030` and `FB-029`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE - bugfix.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md`, item `FIX-018`, open to evidence/checks/commit.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-018-payment-provider-redirection-confirmation`.
- **Dedicated git branch created for bugfix**: PASS is the current branch of `FIX-018-payment-provider-redirection-confirmation`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-018): payment-provider-redirection-confirmation`, stage only fix files.
- **MVP/US market/out-of-scope checked**: PASS - paid checkout clarity is included in the MVP; no international/payment expansion.
- **UI/navigation agreed to plan**: PASS - owner specified exact title and copy intent.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - shared modal/action styles remain.
- **Portal UI Conventions Complied with**: PASS - existing confirmation dialog attributes/API used.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/modal_window.html`, `UILib/sweetalert.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-018-payment-provider-redirection-confirmation.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected fail before production fix on empty/free-to-paid dialog.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter expected pass.
- **Playwright browser-launch contract saved**: PASS - UI test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS - no new provider abstraction or JS framework.
- **Security/config/data Rules Complied with**: PASS - no secrets/config/data changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Business settings/tariffs are stored in the database**: PASS - existing DB-backed plans/prices remain unchanged.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no new logging needed; existing billing diagnostics preserved.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-018-payment-provider-redirection-confirmation/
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
└── Billing/FB030_SelfServiceCheckoutTests.cs

Portal.UiTests/
└── FIX-018-payment-provider-redirection-confirmation.cs
```

**Decision on structure**: copy belongs to the billing plan card view model built by catalog service; Razor should only render the prepared confirmation attributes.

## Phase 0: Research

- `BuildConfirmationMessage` returns `null` for `FreeToPaidCheckout`; Razor renders `data-confirm-message=""`, so the delegated click handler opens the modal with empty body.
- `BuildConfirmationMessage` returns `Switch to {planName} now?` for `PaidUpgrade`, so Basic -> Gold still shows generic plan-change copy.
- `data-confirm-title` was hardcoded to `Confirm plan change` in the view, so Stripe redirect flows could not provide their own title.
- Existing shared dialog uses plain text assignment (`.text(...)`), so the new copy is safe as simple text and does not need HTML.
- Paid downgrade copy is currently tested by FB-030 UI test and should remain unchanged.
- Schema/config changes are not needed.

## Phase 1: Design

**Data model**: no database changes. Add/consume view-model copy field for confirmation title if needed.

**Contracts**:
- `FreeToPaidCheckout` and `PaidUpgrade` cards expose `ConfirmationTitle = "Payment provider redirection"`.
- `FreeToPaidCheckout` and `PaidUpgrade` cards expose Stripe redirect body copy.
- Other change kinds keep existing confirmation title/message behavior.
- Shared confirmation dialog remains the only UI confirmation mechanism.

**Quick start/checkout**: [quickstart.md](quickstart.md) records pre-fix UI fail, backend regression, build, post-fix UI pass, no-schema/security checks and final commit hash/blocker.

**Backlog closeout**: Bug Backlog moves to `[x]` only after pre/post UI trace, backend/build checks, no-schema check and final commit.

**Agent context**: `AGENTS.md` updated between Spec Kit markers to this plan.

## Tracking complexity

No violation of the constitution.
