# Contract: Billing checkout and plan change services

## `IBillingPlanCatalogService`

```csharp
Task<BillingPlansPageModel> GetPlansPageAsync(
    string userId,
    CancellationToken cancellationToken = default);
```

Responsibilities:
- read active plans and current assignment
- read current billing state
- enrich paid plans with active `PlanBillingPrices`
- return UI-ready disabled/action states
- not call Stripe

Failure behavior:
- if current assignment is missing, return safe page model that prompts support/admin remediation
- if a paid plan lacks price mapping, mark only that paid action unavailable

## `IBillingCheckoutIntentService`

```csharp
Task<StartBillingPlanChangeResult> StartAsync(
    string userId,
    int targetPlanId,
    Uri successBaseUri,
    Uri cancelBaseUri,
    CancellationToken cancellationToken = default);
```

Responsibilities:
- validate target plan and current state
- classify plan change kind and apply timing
- create `BillingCheckoutIntent`
- delegate provider checkout/subscription change to concrete Stripe services
- return redirect URL or safe page notification

Inputs controlled by service:
- user id from Identity
- provider mode from DB-backed Stripe settings
- provider price id from `PlanBillingPrices`
- current assignment/subscription from local DB

Inputs not trusted from browser:
- provider price id
- provider mode
- billing status
- user id
- current assignment id
- checkout session id

## `IBillingPlanAssignmentService`

```csharp
Task<BillingPlanAssignmentApplyResult> ApplyConfirmedIntentAsync(
    int checkoutIntentId,
    string? providerEventId,
    CancellationToken cancellationToken = default);

Task<BillingPlanAssignmentApplyResult> ApplyDueScheduledDowngradeAsync(
    int checkoutIntentId,
    DateTimeOffset effectiveUtc,
    CancellationToken cancellationToken = default);

Task<BillingPlanAssignmentApplyResult> ApplyNonPaymentDowngradeAsync(
    string userId,
    int? preferredTargetPlanId,
    string? providerEventId,
    DateTimeOffset evaluatedAtUtc,
    CancellationToken cancellationToken = default);
```

Responsibilities:
- enforce idempotency
- re-read current assignment and target plan in the same transaction
- for upgrade: deactivate current assignment and create target active assignment immediately
- for downgrade: create/apply target assignment only at the scheduled effective time/provider-effective confirmation
- for non-payment: immediately downgrade to the selected confirmed downgrade target or Free when normalized billing state shows the paid period has ended and no sufficient paid entitlement remains
- update `BillingCheckoutIntent.AppliedAtUtc`, `AppliedUserPlanAssignmentId`, `Status`

Rules:
- no paid upgrade assignment mutation unless the intent is trusted-confirmed
- non-payment downgrade must be based on normalized `BillingSubscriptions`/`BillingPayments`/intent state, not raw provider payload
- no duplicate active assignment per user
- if the target is already active because of a previous provider event, mark idempotent success and link the assignment
- assignment reason should identify FB-030 and the provider-backed intent id

## `IBillingCheckoutIntentStore`

```csharp
Task<BillingCheckoutIntent?> FindByProviderSessionAsync(
    string providerKey,
    BillingProviderMode providerMode,
    string providerCheckoutSessionId,
    CancellationToken cancellationToken = default);

Task<BillingCheckoutIntent?> FindByProviderSubscriptionAsync(
    string providerKey,
    BillingProviderMode providerMode,
    string providerSubscriptionId,
    CancellationToken cancellationToken = default);

Task SaveProviderConfirmationAsync(
    int checkoutIntentId,
    string providerEventId,
    string? providerSubscriptionId,
    int? billingSubscriptionId,
    DateTimeOffset confirmedAtUtc,
    CancellationToken cancellationToken = default);
```

Responsibilities:
- keep correlation logic centralized
- use optimistic concurrency via `RowVersion`
- avoid raw Stripe payload storage

## `IBillingEntitlementEvaluationService`

```csharp
Task<BillingPlanAssignmentApplyResult> EvaluateAndApplyNonPaymentDowngradeAsync(
    string userId,
    int? billingSubscriptionId,
    string? providerEventId,
    CancellationToken cancellationToken = default);
```

Responsibilities:
- read normalized billing records after provider processing or explicit billing-state evaluation
- determine whether the current paid assignment is still covered by active paid entitlement
- use `BillingSubscriptions.CurrentPeriodEndUtc`, subscription status and payment status to decide if paid coverage has ended
- apply immediate downgrade when paid coverage is absent
- prefer a confirmed pending downgrade target for the same user/subscription, otherwise use the active Free plan
- never make entitlement decisions from raw Stripe payloads or browser return URLs
- log safe non-payment downgrade events and failure categories

## Result contracts

### `StartBillingPlanChangeResult`

Fields:
- `Succeeded`
- `NoOp`
- `RedirectToProvider`
- `ProviderRedirectUrl`
- `IntentId`
- `Status`
- `SafeMessage`
- `FailureCategory`

### `BillingPlanAssignmentApplyResult`

Fields:
- `Succeeded`
- `AlreadyApplied`
- `ScheduledForUtc`
- `AssignmentId`
- `Status`
- `SafeMessage`
- `FailureCategory`

### `BillingEntitlementEvaluationResult`

Fields:
- `Succeeded`
- `DowngradeApplied`
- `NoActionNeeded`
- `TargetPlanId`
- `AssignmentId`
- `SafeMessage`
- `FailureCategory`

## Logging

Services log structured events with:
- `CheckoutIntentId`
- `UserId`
- `CurrentPlanId`
- `TargetPlanId`
- `ProviderKey`
- `ProviderMode`
- `ProviderEventId`
- `FailureCategory`

Services must not log raw provider payloads, card data, secret values or stack traces in user-visible messages.
