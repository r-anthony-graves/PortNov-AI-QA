# Paid plan confirmation dialog has empty strip redirection text

**Feature Branch**: `FIX-018-payment-provider-redirection-confirmation`
**Created.**: 2026-05-24
**Status**: Implemented
**Input description**: "When you select a paid rate and click the Select Plan button, a Confirm confirmation window appearsPlan change without text inside. Change the title to Payment provider redirection and text in English.You will be redirected to a secure connection with our payment partner Stripe. Upon completion of payment, you will returnto our website and you can continue your work.

## Purpose and boundaries

- **Purpose of the user script**: show clear confirmation before redirecting on Stripe Checkout when selecting a paid rate.
- **Outside the region**: Stripe Checkout/session creation, webhook processing, pricing, provider settings, subscription lifecycle, fare cards and layout of the `Subscription` page.
- **User roles affected**: an authorized Portal user selecting a paid plan from `Subscription`.
- **BRD compliance**: `docs/Product.Name-BRD.md`, billing/subscription MVP; Stripe as concrete MVP payment provider by `docs/Feature-Backlog.md`.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-030: Fare Selection and Self-Service Checkout`; associated with `FB-029` provider foundation.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-018`, open status, source of the report is the owner of the project.
- **Git workflow**: Dedicated branch `FIX-018-payment-provider-redirection-confirmation` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: The fix improves MVP checkout clarity for Stripe-backed paid subscriptions and does not add new payment options.

## Current defect

- **Observable behavior**: When selecting a paid plan from Free/current, the non-paid state modal opens with the title `Confirm plan change`, and the body is empty; when switching Basic -> Gold modal shows `Confirm plan change` and `Switch to Gold now?`.
- **Expected behaviour**: modal shows title `Payment provider redirection` and text `You're about to continue to Stripe, our secure payment partner, to complete your payment. Stripe will bring you back here after the payment process.`
- **Reproducibility**: It is reproduced for `FreeToPaidCheckout` because `ConfirmationMessage` returns `null`, and for `PaidUpgrade` because copy uses generic `Switch to {planName} now?`.
- **Influence on the user/business**: The user does not receive an explanation as to why the next step leads to an external payment provider; the checkout flow appears to be incomplete.
- **Probable area of failure**: `Portal/Services/Billing/BillingPlanCatalogService.cs` and `Portal/Views/BillingPlans/Index.cshtml`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-018-payment-provider-redirection-confirmation.cs`, filter `FullyQualifiedName~FIX_018_payment_provider_redirection_confirmation`; expected fail before correction - modal title/body do not match Stripe redirection copy.

## UI, navigation and coordination

- **Pages affected**: `Portal/Views/BillingPlans/Index.cshtml` (`/Billing/Plans`, page title `Subscription`).
- **Shapes affected**: POST form `BillingPlans/Start` with antiforgery token.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the owner explicitly stated the title and meaning of the text.
- **Selected and agreed decision**: use the existing shared confirmation dialog, but for free-to-paid Stripe checkout fill in dedicated ZZXPH0Z
- **UILib reference examples**: `UILib/modal_window.html` and `UILib/sweetalert.html` reviewed for modal/confirmation pattern; no new dependency/pipeline is added.
- **Component style**: saved `_Layout`, shared `_ConfirmationDialog`, Bootstrap/INSPINIA modal, Font Awesome icon on the existing action button.
- **Portal UI Conventions**: confirmation dialog convention is complied with through `data-confirm-title`, `data-confirm-message`, `data-confirm-ok-text`; native `confirm` is not used.

## User scenarios and verification

### User Story 1 - Clear warning before Stripe checkout (Priority: P1)

As a user opting for a paid plan, I want to see a clear warning about switching to Stripe to understand the next payment step and return to Portal.

**Why is this a priority?**: This is a direct customer-facing defect in the paid conversion flow.

**Independent verification**: open `Subscription` as a user on Free plan, press `Select plan` on Basic/Gold and check modal title/body without submitting a form.

**Acceptance scenarios**:

1. **Dano.** The user is on the Free plan and sees paid plans, ** when** he presses `Select plan`, ** then** dialog title equals `Payment provider redirection`.
2. **Dano.** The same dialog is open, ** when** the user reads the body, **then** the text explains secure Stripe checkout and return to the site after payment.
3. **Dano.** The user is on the Basic plan, ** when** he presses `Select plan` on Gold, ** then** dialog shows the same title/body about Stripe redirection.

### Border cases

- Paid downgrade copy should not accidentally receive Stripe redirection text.
- Empty/null `ConfirmationMessage` should not render for checkout-enabled action.
- Cancel/close/Esc continues to dismiss without POST submit.

## Requirements

### Functional requirements

- **FR-001**: For `FreeToPaidCheckout` and `PaidUpgrade`, the system MUST specify confirmation title `Payment provider redirection`.
- **FR-002**: For `FreeToPaidCheckout` and `PaidUpgrade`, the system MUST specify the body: `You're about to continue to Stripe, our secure payment partner, to complete your payment. Stripe will bring you back here after the payment process.`
- **FR-003**: Existing POST flow MUST remain antiforgery-protected; confirmation JS only delays submit to OK.
- **FR-004**: Existing downgrade confirmation message MUST be saved.

### Authorization and security

- **AUTH-001**: `/Billing/Plans` and `Start` remain available only to an authorized user under the existing controller policy.
- **AUTH-002**: POST `Start` continues to require antiforgery token and server-side validation target plan.
- **AUTH-003**: Roles/Identity APIs do not change.

### Data and models

- **Substances**: `Plan`, `PlanBillingPrice`, `UserPlanAssignment`, `BillingCheckoutIntent`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via EF Core.
- **Business settings/tariffs/limits**: existing DB-backed plans/prices/provider settings.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: No new events are required; billing view/start logging is retained.
- **Runtime service debug panel**: Not used.
- **User errors**: Checkout unavailable/provider validation messages do not change.
- **Developer/operational errors**: no new operational errors.

## Criteria for success

### Measurable results

- **SC-001**: UI regression `FIX_018_payment_provider_redirection_confirmation` passes after correction.
- **SC-002**: Backend regression confirms title/body for `FreeToPaidCheckout` and `PaidUpgrade`, and saves downgrade copy.
- **SC-003**: `dotnet build Portal/Portal.csproj` succeeds; schema changes absent.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter' FB030|FIX018"`.
- **UI checks**: `Portal.UiTests/FIX-018-payment-provider-redirection-confirmation.cs`, desktop viewport, click paid plan and assert modal title/body.
- **Pre-fix UI Verification for Bugfix**: run to production-code fix, fix fail in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: The same test must pass after correction.
- **Git branch/commit for bugfix**: branch `FIX-018-payment-provider-redirection-confirmation`, commit `fix(FIX-018): payment-provider-redirection-confirmation`.
- **Launching UI tests**: readiness `GET http://localhost:64921/Chats`; if the Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d`, then `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_018_payment_provider_redirection_confirmation`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: There are no schema changes.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- The required English text can be slightly paraphrased for natural UI copy.
- Free-to-paid plan selection is the flow that redirects the user to Stripe Checkout.
- Existing `Continue` OK button label remains acceptable for the redirect confirmation.
