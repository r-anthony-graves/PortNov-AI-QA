# Quickstart: Stripe checkout finalization

## Pre-fix UI evidence

- Date: 2026-05-21.
- External E2E diagnostic command used during investigation:
  `PORTAL_UI_PAYMENT_USER_OVERRIDE=artem.oganesyan+pay2@gmail.com dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~PlatformTest_StripeCheckoutPayment_ReturnsToPortalButRemainsPending`
- External result: failed at final assertion because UI showed billing status `Active`, current plan `No active plan`, and pending message `A checkout change is awaiting payment confirmation.`
- External artifacts:
  `Portal.UiTests/TestResults/PaymentPlatformDiagnostics/20260521-234608-PlatformTest_StripeCheckoutPayment_ReturnsToPortalButRemainsPending`.
- Dedicated FIX-012 pre-fix command:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_012_stripe_checkout_finalization`
- Dedicated FIX-012 pre-fix result: failed as expected. Webhook processing returned `Processed` for `customer.subscription.updated`, but `/Billing/Plans` showed `currentPlan=Free`, `billingStatus=Active`, `pendingChange=A checkout change is awaiting payment confirmation.`
- Dedicated FIX-012 pre-fix artifacts:
  `Portal.UiTests/TestResults/FIX-012-stripe-checkout-finalization/20260522-000651-ActiveSubscriptionWebhook_AppliesPlanAndClearsPendingBillingPlansState`.

## Post-fix checks

- Date: 2026-05-22.
- Backend regression `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB030|FIX012|StripeWebhookSupportedEvents"` - passed, 16/16.
- `dotnet build Portal/Portal.csproj` - passed, 0 warnings.
- Readiness check `http://localhost:64921/Chats` - passed, HTTP 200.
- UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_012_stripe_checkout_finalization` - passed, 1/1.
- Post-fix artifacts:
  `Portal.UiTests/TestResults/FIX-012-stripe-checkout-finalization/20260522-000943-ActiveSubscriptionWebhook_AppliesPlanAndClearsPendingBillingPlansState`.
- Post-fix UI snapshot: `currentPlan=Gold`, `billingStatus=Active`, empty `pendingChange`.
- Compose stack stop, started by this workflow - completed.
- Final implementation commit - created from `FIX-012-stripe-checkout-finalization` after these checks.

## Safety correction

- Date: 2026-05-22.
- Reason: `customer.subscription.updated(active)` alone is not a strict enough payment confirmation for plan access; use paid checkout session or `invoice.paid`.
- Pre-correction backend check:
  `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB030_Webhook_paid_checkout_session_applies_pending_checkout_intent_without_invoice_paid|FB030_Webhook_active_subscription_without_paid_confirmation_does_not_apply_pending_checkout_intent|FB030_Webhook_unpaid_checkout_session_does_not_apply_pending_checkout_intent"` - failed as expected, 2/3.
- Backend regression:
  `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB030|FIX012|StripeWebhookSupportedEvents|BillingLoggingSafety"` - passed, 19/19.
- `dotnet build Portal/Portal.csproj` - passed, 0 warnings.
- Readiness check `http://localhost:64921/Chats` - passed, HTTP 200 after compose start.
- UI regression:
  `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_012_stripe_checkout_finalization` - passed, 1/1.
- Post-correction artifacts:
  `Portal.UiTests/TestResults/FIX-012-stripe-checkout-finalization/20260522-002316-PaidCheckoutSessionWebhook_AppliesPlanAndClearsPendingBillingPlansState`.
- Post-correction UI snapshot: `currentPlan=Gold`, `billingStatus=Active`, empty `pendingChange`.
- Compose stack stop, started by this workflow - completed.

## Environment

1. Check `http://localhost:64921/Chats`.
2. If Portal is not running, use `docker compose -f Util/docker-compose.yml up --build -d`.
3. Run UI test with `Portal.UiTests/portal-ui.local.runsettings`.
4. Stop compose only if this workflow started it.

## Database and config

- Database schema changes: not applicable.
- `.env.example` changes: not applicable.
- UI test seeds deterministic local billing rows for `PORTAL_UI_PAYMENT_USER` from runsettings and uses fake Stripe webhook secrets in-process; no real card or secret values are written to artifacts.
