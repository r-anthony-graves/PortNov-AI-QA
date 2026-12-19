# Research: Billing Foundation and Payment Provider

## Decision: Concrete Stripe module, not generic gateway abstraction

**Decision**: FB-029 implements a concrete `StripeBilling` module and normalized Portal billing records. It does not introduce a generic multi-provider payment gateway abstraction.

**Rationale**: Stripe Checkout, Customer Portal, webhook signatures, subscription statuses and price ids are Stripe-shaped. A universal gateway abstraction would be leaky before a second real provider exists. Normalized records with `ProviderKey`/`ProviderMode` preserve future optionality without hiding Stripe-specific behavior behind fake generic APIs.

**Alternatives considered**:

- Full `IPaymentGateway` abstraction: rejected as premature and likely leaky.
- Direct Stripe everywhere: rejected because Stripe details would spread into UI, quota/enforcement and plan logic.
- Concrete Stripe module plus normalized billing records: chosen.

## Decision: DB-backed Stripe flags and non-secret settings

**Decision**: Store Stripe feature flags and non-secret settings in `ProviderSettings` with `ProviderKey = StripeBilling`. Store secret-reference setting names in `ProviderSettings`, but actual secret values in runtime environment variables.

**Rationale**: Portal constitution requires provider/business settings in MS SQL and secrets out of tracked files/logs. Existing `ProviderSettings` already supports `Boolean` and `SecretReference`, so Stripe can use the same pattern as SMTP/Twilio.

**Required settings**:

- `Enabled` (`Boolean`)
- `WebhooksEnabled` (`Boolean`)
- `CheckoutEnabled` (`Boolean`)
- `CustomerPortalEnabled` (`Boolean`)
- `TestMode` (`Boolean`)
- `SecretKeySecret` (`SecretReference` -> `Billing__Stripe__SecretKey`)
- `WebhookSecret` (`SecretReference` -> `Billing__Stripe__WebhookSecret`)

**Alternatives considered**:

- Store flags in `appsettings.json`: rejected because flags are business/provider settings.
- Add a new provider settings table only for Stripe: rejected because existing `ProviderSettings` covers this need.

## Decision: Persist `ProviderMode = Test/Live`

**Decision**: Billing records, provider events and plan price mappings store `ProviderMode` with allowed values `Test` and `Live`; uniqueness/idempotency includes `(ProviderKey, ProviderMode, ProviderId)`.

**Rationale**: Stripe test and live ids can be similar in shape and may coexist in development/staging databases. Persisted mode prevents collisions, accidental lookup across environments and unsafe interpretation after toggling `TestMode`.

**Alternatives considered**:

- Use only current `TestMode` flag: rejected because historical records would become ambiguous after a mode switch.
- Separate databases for test/live only: useful operationally, but not sufficient as a data integrity rule.

## Decision: Supported Stripe event set

**Decision**: FB-029 maps the following valid Stripe events into normalized billing state:

- `checkout.session.completed`
- `customer.subscription.created`
- `customer.subscription.updated`
- `customer.subscription.deleted`
- `invoice.paid`
- `invoice.payment_failed`

Other validly signed Stripe events are persisted as `Unsupported`/`Ignored` for audit/idempotency and do not change billing state.

**Rationale**: This set is enough for subscription foundation and future FB-030/FB-033 handoff without processing every Stripe event. It captures checkout completion, subscription lifecycle and invoice payment success/failure.

**Alternatives considered**:

- Only `checkout.session.completed`: too weak for subscription lifecycle.
- Include delayed payment events immediately: deferred because FB-029 does not implement checkout/payment method UX.
- Generic audit only: too little value for foundation; FB-033 would lack status state.

## Decision: FB-029 does not mutate `UserPlanAssignments`

**Decision**: FB-029 records and updates billing records/statuses only. `UserPlanAssignments` changes happen in FB-030 after local checkout intent plus confirmed billing status.

**Rationale**: Plan assignment is a user/business intent, not just a provider event. Keeping assignment mutation out of FB-029 avoids changing tariff state from unmatched or orphaned webhook events and keeps checkout flow ownership in FB-030.

**Alternatives considered**:

- Update assignment directly from paid subscription webhook: rejected because it bypasses local checkout intent.
- Update assignment only when event references a local intent: good future path for FB-030, but still outside FB-029.

## Decision: Webhook raw payload handling

**Decision**: The Stripe webhook endpoint reads the raw request body only transiently for signature validation and event construction. It persists provider event id/type/status/sanitized metadata only; raw JSON payload, card data and secrets are not stored or logged.

**Rationale**: Stripe signature validation requires the exact raw body, but storing full payload can leak PII/card-adjacent fields. The audit requirement is satisfied by provider ids, normalized type/status, timestamps, affected identifiers and failure categories.

**Alternatives considered**:

- Store full raw payload for debugging: rejected due to PII/security risk.
- Store nothing for unsupported events: rejected because idempotency and audit require a record for valid signed events.

## Decision: Response policy for inbound Stripe webhooks

**Decision**:

- `2xx` for processed, duplicate and valid unsupported events.
- `400` for invalid signature or malformed payload.
- `503` for temporary local misconfiguration that should be retried, such as missing required secret while `WebhooksEnabled = true`.

**Rationale**: Stripe retries non-2xx responses. Invalid signatures should not be retried as valid business events, while transient operational failures should remain retryable.

**Alternatives considered**:

- Always return `200`: rejected because invalid signatures should be visible and not accepted.
- Always return `500` for failures: too noisy for malformed/invalid payloads and can cause useless retries.
