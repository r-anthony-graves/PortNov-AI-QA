# Research: Stripe checkout finalization

## Findings

- The observed UI state `No active plan` + billing status `Active` is possible because `/Billing/Plans` reads the current tariff from `UserPlanAssignments` and billing status from `BillingSubscriptions`.
- `StripeWebhookProcessor` applies `BillingCheckoutIntent` only on `invoice.paid`; `customer.subscription.created/updated` updates `BillingSubscriptions` to `Active`, but does not call assignment service.
- Stripe subscription event carries enough correlation data for Portal checkout: subscription id, customer id, metadata `checkoutIntentId/userId/planId`, provider price id and active status.
- Existing `BillingPlanAssignmentService.ApplyConfirmedIntentAsync` already handles idempotency and single active assignment boundary.

## Decision

Add checkout-session finalization path for `checkout.session.completed`:

- run only when `payment_status` is `paid` or `no_payment_required`;
- find related checkout intent with existing `FindCheckoutIntentAsync`;
- only apply intents with `ApplyTiming=AfterProviderConfirmation`;
- mark intent confirmed with provider ids/event id;
- call existing `ApplyConfirmedIntentAsync`.

`customer.subscription.created/updated(active)` remains a billing state update only. It is not sufficient to grant plan access without `invoice.paid` or paid checkout session status.

## Options rejected

- UI-side fallback from `BillingSubscriptions` to plan display: rejected because it hides the missing entitlement assignment and leaves pending intents blocking actions.
- Apply on raw `checkout.session.completed`: rejected because checkout completion alone can have `payment_status=unpaid`.
- Background reconcile job: deferred to FB-037/recovery; FIX-012 should close the live webhook finalization path.
