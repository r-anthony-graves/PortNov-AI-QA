# Specification: Stripe checkout finalization

**Feature Branch**: `FIX-012-stripe-checkout-finalization`  
**Created.**: 2026-05-21  
**Status**: Closed  
**Input description**: “Stripe checkout payment passed and the redirect returned to Portal, but the Billing/Plans screen remains in No Active Plan + pending confirmation.”

## Purpose and boundaries

- **Purpose of the user script**: After the successful payment of Stripe checkout, the user sees a new active tariff in Portal without manual intervention and without hung pending change.
- **Outside the region**: Change Stripe product/price configuration, new UI checkout, customer portal, manual recovery already hanging production intentions.
- **User roles affected**: Authorized Portal user selecting paid plan through self-service checkout.
- **BRD compliance**: `docs/Product.Name-BRD.md`, paid subscription/self-service billing for MVP.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-030: Fare selection and self-service checkout'.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-012`, open to post-fix evidence status.
- **Git workflow**: Dedicated branch `FIX-012-stripe-checkout-finalization` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory in this branch.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP because paid checkout without a tariff setting blocks monetization and access to paid capabilities.

## Current defect

- **Observable behavior**: Stripe test payment passes, Portal shows notification of accepted payment, but `/Billing/Plans`stays on `No active plan`; billing status can be `Active`, and the pending banner continues to block the tariff change buttons.
- **Expected behaviour**: Any reliable provider confirmation event that confirms an active Stripe subscription for pending checkout intent applies the target plan and translates intent into applied state.
- **Reproducibility**: Played E2E on `platform-test.chatby.link` after payment test card `4242 4242 4242 4242`; locally played webhook event `customer.subscription.updated` with status `active` with pending checkout intent.
- **Influence on the user/business**: The user has paid but does not receive a paid plan; the next checkout is blocked by pending intent.
- **Probable area of failure**: `Portal/Services/Billing/StripeWebhookProcessor.cs`: `invoice.paid` applies intent, but `customer.subscription.created/updated` only updates `BillingSubscriptions`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-012-stripe-checkout-finalization.cs`, filter `FullyQualifiedName~FIX_012_stripe_checkout_finalization`; expected pre-fix fail - active subscription webhook does not change the current plan to Gold or clear the pending banner.

## UI, navigation and coordination

- **Pages affected**: Existing `/Billing/Plans`.
- **Shapes affected**: Existing plan action forms; visual controls do not change.
- **Affected tables/lists**: Existing billing status/current plan blocks.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: Fix backend finalization; UI continues to read `UserPlanAssignments` and pending intentions as before.
- **UILib reference examples**: Not applicable; the UI layout does not change.
- **Component style**: Existing INSPINIA/Bootstrap/Razor is retained.
- **Portal UI Conventions**: Existing notifications/confirmation dialog is unchanged.

## User scenarios and verification

### User Story 1 - Paid checkout applies after paid provider confirmation (Priority: P1)

The user completes the Stripe checkout, Stripe sends `checkout.session.completed` with `payment_status=paid` or `invoice.paid`, Portal assigns the selected paid plan and removes the pending checkout lock.

**Why is this a priority?**: This is the main success path of payment; without it, the user pays without access to the purchased tariff.

**Independent verification**: Seed pending checkout intent, process `checkout.session.completed` with `payment_status=paid`, then check `UserPlanAssignments`, intent status and `/Billing/Plans`.

**Acceptance scenarios**:

1. **Dano.** pending checkout intent on Gold, ** when** comes `checkout.session.completed` with `payment_status=paid` and metadata intent/user/plan, ** then** Gold becomes active assignment and intent becomes `Applied`.
2. **Dano.** The pending checkout intent on Gold, ** when** comes only `customer.subscription.updated` with `active` status, **then** Portal updates the billing subscription state, but does not apply the paid plan without paid confirmation.
3. **Dano.** The same webhook is already processed or intention is already applied, ** when ** the neighboring `invoice.paid` comes later, ** then ** the processing remains idempotent and does not create a second active assignment.

### Border cases

- `checkout.session.completed` with `payment_status=unpaid` shall not charge a tariff.
- `customer.subscription.updated` with the status of `active`, `incomplete`, `past_due`, `unpaid`, `canceled` should not apply a paid plan without `invoice.paid` or paid checkout session.
- Scheduled downgrade intentions with `ApplyTiming=PeriodEnd` should not be applied immediately.
- Logs and event provider metadata shall not disclose secret keys or payment/card data.

## Requirements

### Functional requirements

- **FR-001**: `checkout.session.completed` with `payment_status=paid` or `no_payment_required` MUST find associated pending checkout intent on metadata/session/subscription/user fallback.
- **FR-002**: The detected checkout intent with `ApplyTiming=AfterProviderConfirmation` MUST be transferred to confirmed/applied through the existing `IBillingPlanAssignmentService` only after the paid/no-payment-required checkout session or `invoice.paid`.
- **FR-003**: `customer.subscription.created/updated`, including `active`, MUST NOT apply a paid plan without a separate paid confirmation signal.
- **FR-004**: Existing `invoice.paid` and `invoice.payment_failed` behavior must not regress.
- **FR-005**: `/Billing/Plans` after finalization MUST NOT show a pending banner for applied intent.

### Authorization and security

- **AUTH-001**: Stripe webhook remains protected by signature validation.
- **AUTH-002**: User-facing plan start/cancel POST routes and CSRF do not change.
- **AUTH-003**: Identity user lookup/assignment boundaries do not change.

### Data and models

- **Substances**: Existing `BillingCheckoutIntents`, `BillingSubscriptions`, `BillingCustomers`, `BillingProviderEvents`, `UserPlanAssignments`, `PlanBillingPrices`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via EF Core existing billing tables.
- **Business settings/tariffs/limits**: Existing Stripe provider settings and plan prices.
- **File configuration**: No new variables.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Not included in FIX-012; a separate SQL recovery can be performed manually for pre-hung intentions.
- **Risks of deleting/changing existing data**: No schema risk; runtime update only changes the associated checkout intent and active assignment.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: Existing webhook received/processed, `CheckoutIntentApplied`; failures return as safe `BillingFailureCategories` without Stripe secrets.
- **User errors**: The UI of errors does not change; the successful path eliminates the suspended pending state.
- **Developer/operational errors**: Provider event result should show failed status if the found intention cannot be applied.

## Criteria for success

- **SC-001**: Backend regression proves that the paid checkout session webhook applies pending checkout intent without `invoice.paid`.
- **SC-002**: Backend regression proves that active subscription webhook without paid confirmation does not apply paid plan.
- **SC-003**: Existing FB-030 invoice paid/payment failed tests remain green.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter' FB030|FIX012|StripeWebhookSupportedEvents"`.
- **UI checks**: `Portal.UiTests/FIX-012-stripe-checkout-finalization.cs`, local DB seed + `/Billing/Plans` assertion through Playwright.
- **Pre-fix UI Verification for Bugfix**: Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_012_stripe_checkout_finalization` before production fix; wait fail.
- **Post-fix UI Verification for Bugfix**: Repeat the same filter after fix; wait for pass.
- **Git branch/commit for bugfix**: After checks commit `fix(FIX-012): stripe-checkout-finalization`.
- **Launching UI tests**: According to the project standard: readiness `GET http://localhost:64921/Chats`, if necessary `docker compose -f Util/docker-compose.yml up --build -d`, then UI filter through `UiBrowserLauncher`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Schema changes are missing.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Stripe subscription metadata contains `checkoutIntentId`, `portalUserId/userId` and `planId` because checkout session service already writes these metadata.
- Active/trialing subscription status is sufficiently robust to apply `AfterProviderConfirmation` intention; unpaid/incomplete statuses remain pending/failed paths.
- Recovery of already frozen platform-test rows may require a repeat webhook/reconcile or a separate SQL, but the FIX-012 code closes the future checkout finalization path.
