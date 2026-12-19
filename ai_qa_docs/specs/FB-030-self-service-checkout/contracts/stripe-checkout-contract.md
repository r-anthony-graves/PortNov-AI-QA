# Contract: Concrete Stripe checkout module

## Scope

FB-030 uses the existing concrete Stripe billing module from FB-029. It does not introduce a generic payment gateway interface.

## `IStripeCheckoutSessionService`

```csharp
Task<StripeCheckoutSessionResult> CreateSubscriptionCheckoutSessionAsync(
    BillingCheckoutIntent intent,
    PlanBillingPrice targetPrice,
    string successUrl,
    string cancelUrl,
    CancellationToken cancellationToken = default);
```

Responsibilities:
- validate Stripe billing settings through `IStripeBillingConfigurationValidator`
- create a Stripe Checkout Session in subscription mode
- use `PlanBillingPrices.ProviderPriceId`
- use existing Stripe customer when available
- set `client_reference_id` or metadata with:
  - `portalUserId`
  - `targetPlanId`
  - `checkoutIntentId`
  - `providerMode`
- set `success_url` to `Billing/Plans/CheckoutReturn`
- set `cancel_url` to `Billing/Plans/CheckoutCancel`
- return provider session id and URL

Must not:
- create local card fields
- accept provider price id from the browser
- log raw Stripe request/response bodies
- expose secret keys to the client

## `IStripeSubscriptionChangeService`

```csharp
Task<StripeSubscriptionChangeResult> RequestPlanChangeAsync(
    BillingCheckoutIntent intent,
    BillingSubscription currentSubscription,
    PlanBillingPrice targetPrice,
    CancellationToken cancellationToken = default);
```

Responsibilities:
- for paid upgrade, request provider-side subscription price change effective as soon as provider confirms it
- for paid downgrade or paid-to-Free, request provider-side period-end downgrade/cancel behavior
- return provider subscription id, provider status, and effective period-end date when available
- leave `UserPlanAssignments` unchanged

The implementation is Stripe-specific and may use Stripe subscription update/schedule APIs according to Stripe.net capabilities, but Portal's domain layer should only see normalized result values.

## Stripe settings

Required existing FB-029 inputs:
- `ProviderSettings` for `StripeBilling`
- `Billing__Stripe__SecretKey`
- `Billing__Stripe__WebhookSecret`
- checkout feature flag enabled
- provider mode `Test` or `Live`

No new secret or publishable key is required for Stripe-hosted redirect checkout.

## Provider events

The FB-029 webhook processor remains the public webhook entry point.

FB-030 extends the provider event handling path to:
- correlate `checkout.session.completed` by `checkoutIntentId`, `client_reference_id` or provider session id
- update checkout intent provider identifiers
- persist normalized subscription/payment state before applying any plan assignment
- wait for active/paid normalized billing state before applying paid plan access where required
- mark failed/unpaid/canceled normalized state and invoke internal non-payment entitlement evaluation when paid coverage is no longer sufficient
- mark duplicate events as idempotent success

Supported Stripe event families remain the FB-029 set unless implementation discovers a required Stripe subscription schedule event. `invoice.payment_failed` and subscription unpaid/canceled states must be mapped to normalized billing records before FB-030 downgrade logic runs. Any additional supported event must be added explicitly to tests and safe logging.

The Stripe webhook path may call `IBillingEntitlementEvaluationService` after persistence as an optimization, but the downgrade rule is internal: it reads `BillingSubscriptions`, `BillingPayments`, `BillingCheckoutIntents` and `UserPlanAssignments`, not raw Stripe payload.

## Failure categories

Safe categories:
- `StripeCheckoutDisabled`
- `StripeConfigurationMissing`
- `MissingPlanPriceMapping`
- `StripeCheckoutSessionCreateFailed`
- `StripeSubscriptionChangeFailed`
- `StripeProviderStateNotTrusted`
- `StripePaymentFailed`
- `NonPaymentDowngradeApplied`
- `BillingStateConflict`
- `CheckoutIntentNotFound`

Raw Stripe exception messages may be logged only after sanitization and must not be shown directly to users.
