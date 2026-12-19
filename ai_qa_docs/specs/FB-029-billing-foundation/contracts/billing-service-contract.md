# Contract: Billing services

## Scope

This contract defines internal Portal service boundaries for FB-029. It is not a generic payment gateway abstraction. Stripe-specific behavior stays in the Stripe billing module; Portal exposes normalized billing records/statuses to future FB-030-FB-033 code.

## Services

### `IStripeBillingConfigurationValidator`

**Purpose**: read `ProviderSettings`, resolve secret references from runtime configuration and validate whether Stripe module flows are enabled.

**Input**:

- `CancellationToken`

**Output**: `StripeBillingConfigurationResult`

- `IsEnabled`
- `WebhooksEnabled`
- `CheckoutEnabled`
- `CustomerPortalEnabled`
- `ProviderMode`
- `CanProcessWebhooks`
- `FailureCategory`
- `SafeMessage`

**Rules**:

- Missing required secret while its flow is enabled returns a configuration failure.
- Secret values are never returned.
- `TestMode = true` maps to `ProviderMode = Test`; otherwise `Live`.

### `IStripeWebhookProcessor`

**Purpose**: validate and process inbound Stripe webhook payloads.

**Input**:

- Raw request body as string/byte sequence
- Stripe signature header
- Received timestamp
- `CancellationToken`

**Output**: `StripeWebhookProcessingResult`

- `HttpStatusCode`
- `ProcessingStatus`
- `ProviderEventId`
- `EventType`
- `FailureCategory`
- `SafeMessage`

**Rules**:

- Signature validation happens before trusted persistence.
- Duplicate events do not mutate billing state.
- Supported events map to normalized billing records.
- Valid unsupported events persist as `Unsupported`/`Ignored`.
- Invalid signatures do not persist trusted provider event rows.

### `IBillingStatusReader`

**Purpose**: provide future FB-030-FB-033 code with normalized Portal billing state.

**Input**:

- `UserId`
- Optional `ProviderMode`
- `CancellationToken`

**Output**: `BillingAccountState`

- `UserId`
- `CurrentSubscriptionStatus`
- `CurrentPaymentStatus`
- `ProviderKey`
- `ProviderMode`
- `CurrentPeriodStartUtc`
- `CurrentPeriodEndUtc`
- `PlanId`
- `HasBillingCustomer`
- `LastProviderEventAtUtc`

**Rules**:

- Read-only in FB-029.
- Does not update `UserPlanAssignments`.
- If multiple active-ish subscriptions conflict, return safe configuration error and log diagnostics.

## Normalized status mapping

| Stripe source | Stripe status/event | Portal normalized status |
|---|---|---|
| checkout session | `checkout.session.completed` | `Pending` or existing subscription status until subscription/invoice event confirms final state |
| subscription | `active` | `Active` |
| subscription | `trialing` | `Active` |
| subscription | `past_due` | `PastDue` |
| subscription | `canceled` | `Canceled` |
| subscription | `unpaid` | `Unpaid` |
| invoice | `invoice.paid` | payment `Succeeded`; subscription may become/stay `Active` |
| invoice | `invoice.payment_failed` | payment `Failed`; subscription may become `PaymentFailed` or remain provider-reported status |
| unknown | unsupported status | `Unknown` with safe diagnostics |

## Logging

Use stable event names in `BillingLogEvents`, e.g.:

- `FB029StripeConfigurationInvalid`
- `FB029StripeWebhookReceived`
- `FB029StripeWebhookSignatureInvalid`
- `FB029StripeWebhookProcessed`
- `FB029StripeWebhookDuplicateIgnored`
- `FB029StripeWebhookUnsupportedIgnored`
- `FB029BillingStatusChanged`
- `FB029PlanPriceMappingMissing`

Logs may include provider key, provider mode, event id, event type, user id, billing record ids and failure category. Logs must not include raw payload, secret values, authorization headers, card data or full billing address.
