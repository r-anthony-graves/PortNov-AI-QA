# Data Model: Stripe checkout finalization

## Existing entities

- `BillingCheckoutIntent`
  - `Status`: `PendingConfirmation` -> `Confirmed` -> `Applied`
  - `ApplyTiming`: only `AfterProviderConfirmation` is finalized by paid checkout session or invoice paid webhook
  - provider correlation fields: checkout session, subscription, price, last provider event
- `BillingSubscription`
  - upserted from Stripe subscription events
  - `Status=Active` is the provider confirmation used by FIX-012
- `UserPlanAssignment`
  - source of truth for current plan in Portal UI and entitlement checks
- `BillingProviderEvent`
  - records processed/failed/duplicate webhook events

## Schema impact

No schema changes. Database project, EF model shape and migrations remain unchanged.

## State transition

```text
PendingConfirmation checkout intent
  + checkout.session.completed(payment_status=paid/no_payment_required)
  -> Confirmed
  -> ApplyConfirmedIntentAsync
  -> Applied + active UserPlanAssignment(target plan)
```

Subscription status events, including `active`, remain non-applying without paid confirmation; `invoice.payment_failed` continues to mark failure/downgrade via existing FB-030 path.
