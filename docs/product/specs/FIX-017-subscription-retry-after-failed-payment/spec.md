# Subscription retry after failed payment

**Feature Branch**: `FIX-017-subscription-retry-after-failed-payment`  
**Created.**: 2026-05-24  
**Status**: Draft  
**Input description**: "In case of a failed or canceled attempt to pay for a subscription in the user interface, tariff selectionremains blocked. Debug panel: Subscription/Billing/Plans Another billing change is pending, reason=pendingBillingChangeproviderMode=Test, pendingIntentId=9. Do not block the subscription buttons so that the user can againstart the process. Perform a risk analysis."

## Purpose and boundaries

- **Purpose of the user script**: The user on the `Subscription` page should be able to re-select the tariff after an unsuccessful, canceled or suspended free-to-paid checkout attempt, without manual cleaning of `BillingCheckoutIntents`.
- **Outside the region**: New Stripe customer portal, full-fledged recovery/reconciliation UI from `FB-037`, replay raw Stripe events, tariff/price changes, Database schema change, new billing page or new UI framework.
- **User roles affected**: Authorized Portal user, selecting the tariff; owner/developer with access to Runtime Debug Panel.
- **BRD compliance**: `docs/Product.Name-BRD.md`, subscription/self-service billing and operational diagnostics; Stripe details remain in `docs/StripeDoc.md`.
- **backlog correspondence**: associated with `docs/Feature-Backlog.md` items `FB-030`, `FB-029`; partially reduces the risk to future `FB-033`.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-017`, open to pre/post UI trace, backend tests, build/security/no-schema checks and final commit.
- **Git workflow**: dedicated branch `FIX-017-subscription-retry-after-failed-payment` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory with `fix(FIX-017): subscription-retry-after-failed-payment` message.
- **MVP/US market/out-of-scope check**: Self-service checkout should be recoverable in the MVP; the user should not get stuck after a refusal/cancel payment.

## Current defect

- **Observable behavior**: After a failed or cancelled payment attempt, `Subscription` shows blocked plan actions; Runtime Debug Panel contains `Another billing change is pending` and `pendingIntentId`.
- **Expected behaviour**: retryable free-to-paid checkout intent shall not block re-selection of rates;The user can press `Select plan` again, and the server correctly starts a new attempt or terminals the old failed/unpaid.attempt.
- **Reproducibility**: is reproduced at `BillingCheckoutIntent` in ZZXPH1ZZ/ZZXPH2ZZ after checkout attempt, especially if provider cancel/failed payment has not transferred intent to terminal state.
- **Influence on the user/business**: The user cannot repay the tariff and sees a "sticky" billing state; revenue-impacting blocker for `FB-030`.
- **Probable area of failure**: `Portal/Services/Billing/BillingPlanCatalogService.cs`, `Portal/Services/Billing/BillingCheckoutIntentService.cs`, `Portal/Services/Billing/StripeWebhookProcessor.cs`, `Portal/Views/BillingPlans/Index.cshtml`.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-017-subscription-retry-after-failed-payment.cs`, filter `FullyQualifiedName~FIX_017_subscription_retry_after_failed_payment`; expected pre-fix fail - if seeded retryable pending checkout intent, the tariff selection button remains disabled.

## UI, navigation and coordination

- **Pages affected**: existing `/Billing/Plans` (`Subscription`).
- **Shapes affected**: existing action plan POST forms `Billing/Plans/Start` with antiforgery token.
- **Affected tables/lists**: plan card grid.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the owner explicitly asked not to block the tariff selection buttons for retry.
- **Selected and agreed decision**: Do not add new panels/modals; save existing cards/buttons and confirmation dialog, change enabled state only for retryable free-to-paid checkout pending state.
- **UILib reference examples**: `UILib/ecommerce_payments.html` for subscription/payment card flow, `UILib/buttons.html` for enabled/disabled action states, `UILib/notifications.html` tested as not applicable for internal pending reason.
- **Component style**: Keep existing INSPINIA/Bootstrap `ibox`, `btn`, Font Awesome icon and shared layout.
- **Portal UI Conventions: existing confirmation dialog and notification stack rules are saved; no new notifications are added.

## User scenarios and verification

### User history 1 - Re-selection after a hung payment (Priority: P1)

The user returns to `Subscription` after unsuccessful or cancelled payment and can press `Select plan` again.

**Why is this a priority?**: This is a direct revenue blocker and blocks the main checkout retry flow.

**Independent verification**: UI test seed-it retryable `FreeToPaidCheckout` intent in `PendingConfirmation`, opens `Subscription` and checks that paid action plan is available.

**Acceptance scenarios**:

1. **Dano.** current `Free` tariff and retryable pending free-to-paid checkout intent, ** when** the user opens `Subscription`, **then** paid rates with price mapping are available for `Select plan`.
2. **Dano.** the same pending intent, ** when** the user starts a new tariff selection attempt, **then** the server does not return "Another billing change is already in progress" for the retryable free-to-paid state.

---

### User history 2 - Secure boundaries retry (Priority: P1)

The system should allow retry only where it does not break the planned provider changes.

**Why is this a priority?**: A broad unlock for any pending creates the risk of conflicting Stripe subscription changes.

**Independent verification**: Backend tests check that scheduled downgrade and paid subscription changes continue to block a new attempt, and free-to-paid retryable intent superseded/failed is secure.

**Acceptance scenarios**:

1. **Dano.** pending `ScheduledDowngrade`, ** when** the user tries to start a new plan change, **then** the system keeps locking.
2. **Dano.** The checkout session ended with `payment_status=unpaid`, **when** webhook is processed, **then** intent is translated into `Failed`, and the directory no longer considers it blocking pending.

### Border cases

- A late webhook from an old checkout session may come after a new attempt; this is the risk of duplicate/late provider events thatIt should be mitigated by narrowing the retry scope and retaining the provider event idempotency.
- `ScheduledDowngrade` remains blocked because it is a deliberate future tariff change.
- Paid upgrade/downgrade via existing subscription shall not automatically supersede as retryable free checkout.
- The Runtime Debug Panel may continue to show pending diagnostics, but this should not be a customer-facing lock-in for a retryable free-to-paid attempt.

## Requirements

### Functional requirements

- **FR-001**: The `Subscription` directory MUST NOT block plan selection buttons just because of retryable `FreeToPaidCheckout` intent in `Created`, `Redirected` or `PendingConfirmation`.
- **FR-002**: `Billing/Plans/Start` MUST allow a new free-to-paid checkout attempt if the existing active intentions for the user are retryable free-to-paid checkout attempts.
- **FR-003**: When starting a new retryable attempt, the old intentions MUST be transferred to terminal/non-blocking state `Superseded` with a safe timestamp/update so that they do not continue to block the UI.
- **FR-004**: `ScheduledDowngrade` and non-retryable paid subscription changes MUST continue to block the new plan change.
- **FR-005**: Stripe `checkout.session.completed` with unpaid payment status MUST transfer related intent to `Failed` with safe failure category/message.
- **FR-006**: Existing Debug Panel message `Another billing change is pending` MUST remain sanitized diagnostic, but shall not mean customer-facing disabled state for retryable free-to-paid attempts.

### Authorization and security

- **AUTH-001**: `/Billing/Plans` remains available only to authenticated users.
- **AUTH-002**: `Billing/Plans/Start` remains POST + antiforgery; retry logic is run by server-side.
- **AUTH-003**: Debug Panel access remains limited to existing `ServiceDebugPanel__LoginPattern`.

### Data and models

- **Substances**: existing `BillingCheckoutIntent`, `Plan`, `PlanBillingPrice`, `BillingSubscription`, `BillingProviderEvent`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via EF Core; schema changes are not required.
- **Business settings/tariffs/limits**: existing rows in the database; no new settings are added.
- **File configuration**: There are no new env/config variables.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Old retryable intentions will be `Superseded`; this is intentional state transition, not deletion.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: save existing checkout intent created/failed/canceled logs; add or use structured log for supersede retryable intentions without secrets.
- *Runtime service debug panel**: use existing `Subscription` diagnostics; details only safe ids/status/providerMode.
- **User errors**: existing `TempData["ErrorMessage"]` for non-retryable conflicts.
- **Developer/operational errors**: Debug Panel and Serilog must distinguish retryable pending from blocking scheduled/pending subscription change.

## Risk analysis

- **RISK-001 duplicate checkout sessions**: if you unlock any pending, the user can create multipleprovider sessions. Mitigation: retry scope only `FreeToPaidCheckout` in early checkout statuses; scheduled/payed subscription changesThere is still blocking.
- **RISK-002 late successful webhook**: an old checkout can be successfully paid after a new attempt. Mitigation: notdelete provider/audit records, save idempotency, cover tests; residual recovery/reconciliation scope remains for `FB-037`.
- **RISK-003 unpaid checkout remains pending**: Current `checkout.session.completed` with `payment_status=unpaid` is not terminalizes intent. Mitigation: Translate such intention into `Failed`.
- **RISK-004 regression for downgrade scheduling**: Block removal can break the planned downgrade. Mitigation: dedicated backend regression on `ScheduledDowngrade`.

## Criteria for success

- **SC-001**: When retryable pending free-to-paid checkout paid plan buttons are available on `Subscription`.
- **SC-002**: `StartAsync` creates a new checkout attempt and translates old retryable intentions into `Superseded` without touching the scheduled downgrade.
- **SC-003**: Unpaid checkout session webhook translates intent to `Failed`.
- **SC-004**: ZZXPH0Z billing regression and `Portal.UiTests` FIX-017 trace pass after fix.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: add `Portal.Tests/Billing/FIX017_SubscriptionRetryAfterFailedPaymentTests.cs`; run 'dotnet test Portal.Tests/Portal.Tests.csproj --filter' FIX017|FB030"`.
- **UI checks**: add `Portal.UiTests/FIX-017-subscription-retry-after-failed-payment.cs`; use `UiBrowserLauncher`; check desktop subscription card action state.
- **Pre-fix UI Verification for Bugfix**: launch `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_017_subscription_retry_after_failed_payment`; expected fail/diagnostic record in quickstart
- **Post-fix UI Verification for Bugfix**: Repeat the same filter after fix; expected pass
- **Git branch/commit for bugfix**: branch `FIX-017-subscription-retry-after-failed-payment`; commit `fix(FIX-017): subscription-retry-after-failed-payment`.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; if the Portal is not running, raise the app to standard compose or localfallback with the required env for checkout availability; after tests, stop runtime if it is running only for verification.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: confirm no changes under `Database/` and `Portal/Data/ApplicationDbContext.cs`.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- User report refers to free-to-paid checkout retry on the `/Billing/Plans` page.
- `Superseded` already exists as an enum state and can be used without schema change.
- The full Stripe recovery/reconciliation remains a separate backlog scope `FB-037`.
