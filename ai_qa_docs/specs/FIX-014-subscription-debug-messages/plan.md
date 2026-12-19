# Subscription debug messages cleanup

** Branch**: `FIX-014-subscription-debug-messages` | **Date**: 2026-05-22 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FIX-014-subscription-debug-messages/spec.md`

## Summary

FIX-014 clears customer-facing `Subscription` cards from internal billing/debug messages: removes header label `Checkout required`.Deletes individual help/status lines under action buttons and highlights the current plan with a green border. Technical reasons`pending billing change`, `missing Stripe price mapping` and `checkout unavailable` are output only through the existing runtime-only Service Debug Panel. Stripe webhookprocessing is supplemented with account-scoped sanitized debug messages for events that can be matched to Portal user/account.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Stripe.NET, Serilog, Bootstrap/INSPINIA, Font Awesome, SignalR Service Debug Panel, xUnit, Playwright  
**Warehouse**: existing MS SQL billing data via EF Core; schema changes are not required. Runtime Debug Panel messages remain bounded in-memory via `Portal.Services.Diagnostics` without Database persistence  
**Testing**: `Portal.Tests` for billing catalog/debug sink/webhook diagnostics; `Portal.UiTests/FIX-014-subscription-debug-messages.cs` for pre/post UI trace via `UiBrowserLauncher`  
**Target platform**: ASP.NET Core MVC Portal  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: `Subscription` page remains one catalog read flow without additional DB writers; Debug Panel publishes does not block billing flow and uses the existing bounded runtime store/live SignalR path  
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, existing `/Billing/Plans` route, layout/sidebar/topbar, Identity flow, existing confirmationdialog, Stripe signature validation, Database-project schema workflow; do not add EF migrations, new debug page,raw strip payload storage or frontend pipeline  
**Scale/volume**: scoped bugfix in `BillingPlanCatalogService`, `BillingPlanViewModels`, `BillingPlans/Index.cshtml`, local CSS for cards, `StripeWebhookProcessor`, DI/test helpers and feature-specific backend/UI tests

## Constitutional review

GATE: passed to Phase 0 research. Retest after Phase 1 design: PASS. *

- **Architecture of MVC/Razor**: The changes remain in the existing MVC services/Razor view/static CSS and do not change the route/layout architecture.
- **BRD Product.Name counted**: PASS - supports self-service subscription from `docs/Product.Name-BRD.md` 4.3/5.8 and observability from 5.9/7.
- **Feature Backlog item selected**: PASS - bugfix is associated with `FB-030`, `FB-029` and uses implemented `FB-038`.
- **Feature Backlog Closeout Planned**: Not APPLICABLE is `FIX-014`, Feature Backlog rows are not closed.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md`, item `FIX-014`, open to pre/post trace, tests, build/schema checks and commit.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-014-subscription-debug-messages`.
- **Dedicated git branch created for bugfix**: PASS is the current branch of `FIX-014-subscription-debug-messages`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-014): subscription-debug-messages`, stage only files belonging to `FIX-014`.
- **MVP/US market/out-of-scope checked**: PASS fix improves MVP billing clarity and does not include `FB-031`, `FB-037` or a new checkout flow.
- **UI/navigation agreed to plan**: PASS - spec captures existing `Subscription` page + existing footer Debug Panel, no new tabs/pages/modals.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS card grid remains ZZXPH0ZZ/Bootstrap, actions remain Font Awesome buttons.
- **Portal UI Conventions Complied with**: PASS - existing confirmation dialog remains; notifications intentionally not used for internal debug messages; tabs are not applicable.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/ecommerce_payments.html`, `UILib/buttons.html`, `UILib/widgets.html`; `UILib/notifications.html` reviewed as rejected for this diagnostic surface.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-014-subscription-debug-messages.cs`, readiness `GET http://localhost:64921/Chats`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - feature-specific Playwright test expected fail before production fix, filter `FullyQualifiedName~FIX_014_subscription_debug_messages`.
- **Post-fix UI regression scheduled for bugfix**: PASS - same/expanded filter expected pass after fix and recorded in `quickstart.md`.
- **Playwright browser-launch contract saved**: PASS - tests must use `Portal.UiTests/UiBrowserLauncher.cs`; no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - reuse existing Service Debug Panel and Stripe billing module, no queue/background service.
- **Security/config/data Rules Complied with**: PASS - no secrets/raw payload in UI/debug messages; webhook signature validation remains.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new env variables; existing `ServiceDebugPanel__LoginPattern` remains.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema diff planned.
- **Business settings/tariffs are stored in the database**: PASS - existing DB-backed plans/prices/settings remain source of truth.
- **Schema sync with remote target database planned**: NOT APPLICABLE - no schema changes.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE - no EF/Database model changes planned.
- **Logging and error handling planned**: PASS - existing Serilog remains, Debug Panel adds sanitized runtime diagnostics only.
- **Runtime service debug panel applied correctly**: PASS - messages are login-scoped, sanitized, runtime-only, live through existing SignalR, no Database persistence.
- **Tests/tests added or scheduled**: PASS - backend tests, pre/post UI trace, build and no-schema checks planned.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-014-subscription-debug-messages/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── subscription-debug-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── BillingPlansController.cs
├── Models/Billing/
│   └── BillingPlanViewModels.cs
├── Services/Billing/
│   ├── BillingPlanCatalogService.cs
│   ├── BillingContracts.cs
│   └── StripeWebhookProcessor.cs
├── Services/Diagnostics/
│   └── ServiceDebugMessageSink.cs
├── Views/BillingPlans/
│   └── Index.cshtml
└── wwwroot/css/style.css

Portal.Tests/
├── Billing/
└── Diagnostics/

Portal.UiTests/
└── FIX-014-subscription-debug-messages.cs
```

**Decision on structure**: customer-facing cleanup remains close to existing `BillingPlans` view/model/service. Runtime diagnosticsvia existing `IServiceDebugMessageSink` and `ServiceDebugPanel`; Stripe webhook messages are added to `StripeWebhookProcessor` after account mapping/status resolution.The Database Project is unchanged.

## Phase 0: Research

- Customer-facing plan card state: delete ZZXPH0ZZ/rendering for `FreeToPaidCheckout` label `Checkout required`; delete rendering of `DisabledReason` under buttons; preserve `ActionLabel` for button state.
- Current plan visual: add reusable CSS class/attribute-driven class for current card green border; keep existing equal-height flex layout, render the header badge as `Active` and keep `Current plan` only as disabled action text.
- Internal checkout diagnostics: inject/use `IServiceDebugMessageSink` in billing catalog flow so pending intent, missing price mapping and checkout unavailable are emitted as sanitized `Subscription` messages only for current request login when Debug Panel access allows it.
- Stripe webhook account diagnostics: use existing provider event/customer/subscription `UserId` mapping after processing; emit `Stripe Webhook` debug messages only when mapped user can be resolved to a login/email, never for unmapped invalid signature/malformed payload.
- Security: debug details may include event type, provider mode, processing status, failure category, plan code/id, safe event id suffix/reference; do not include raw payload, Stripe signature, secret refs, card data, full email from Stripe payload or unrelated PII.
- Database: existing `BillingProviderEvents`, `BillingCustomers`, `BillingSubscriptions`, `BillingCheckoutIntents`, `PlanBillingPrices` provide all needed data; no schema diff.
- Verification: backend tests cover catalog view-model state + debug sink capture + webhook mapped/unmapped cases; UI test captures pre-fix fail and post-fix pass.

## Phase 1: Design

**Data model**: Existing `BillingPlansPageViewModel`, `BillingPlanCardViewModel`, `BillingProviderEvent`, `StripeWebhookProcessingResult`, `StripeEventEnvelope` and runtime `ServiceDebugMessage`. No persisted entity additions. `DisabledReason` may remain internal or be replaced by internal diagnostic reason, but Razor must not render it as under-button help text.

**Contracts**: [subscription-debug-contract.md](contracts/subscription-debug-contract.md) defines the `Subscription` UI contract, forbidden customer-facing strings, allowed current-plan indicators, Debug Panel message shape and Stripe webhook account-scoping behavior.

**Quick start/checkout**: [quickstart.md](quickstart.md) documents pre-fix UI fail, backend filters, build, post-fix UI pass, `GET http://localhost:64921/Chats`, compose up/down flow, debug panel checks and no-schema verification.

**Backlog closeout**: Not applicable for `FIX-014`; Bug Backlog stays open until pre/post trace, backend/build/security checks and final commit are complete.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to reference `specs/FIX-014-subscription-debug-messages/plan.md`.

## Tracking complexity

No violation of the constitution. No further agreed complications are required.
