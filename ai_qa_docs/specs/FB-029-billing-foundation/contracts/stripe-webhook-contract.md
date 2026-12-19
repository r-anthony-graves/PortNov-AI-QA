# Contract: Stripe webhook endpoint

## Endpoint

```http
POST /Billing/Webhooks/Stripe
```

Route naming can be adjusted during implementation to fit Portal conventions, but it must remain an explicit controller route and must not affect the default route `{controller=Home}/{action=Main}/{id?}`.

## Authentication and CSRF

- Endpoint is external and receives requests from Stripe.
- Do not require Identity login.
- Do not require antiforgery token.
- Must validate Stripe signature before trusted persistence or state mutation.
- Must use the configured `Billing__Stripe__WebhookSecret` resolved through `ProviderSettings` secret reference.

## Request

Headers:

- `Stripe-Signature`: required.
- `Content-Type`: expected `application/json`.

Body:

- Raw JSON body from Stripe.
- Raw body may be read transiently for signature validation.
- Raw body must not be persisted or logged.

## Supported events

The endpoint maps these events:

- `checkout.session.completed`
- `customer.subscription.created`
- `customer.subscription.updated`
- `customer.subscription.deleted`
- `invoice.paid`
- `invoice.payment_failed`

Valid signed events outside this set are persisted as `Unsupported`/`Ignored` and return `2xx`.

## Response policy

| Condition | Response | Persistence |
|---|---:|---|
| Processed supported event | `200 OK` | `BillingProviderEvent = Processed`; billing records updated |
| Duplicate event id for same provider/mode | `200 OK` | no state mutation; existing event/audit retained |
| Valid unsupported event | `200 OK` | `BillingProviderEvent = Unsupported` or `Ignored`; no billing state mutation |
| Invalid signature | `400 Bad Request` | no trusted provider event row; safe log only |
| Malformed payload after valid signature check fails to construct event | `400 Bad Request` | safe log; no state mutation |
| Stripe module disabled | `200 OK` or `503 Service Unavailable` based on implementation decision, but no state mutation; must be logged safely |
| Required secret missing while `WebhooksEnabled = true` | `503 Service Unavailable` | safe log; no state mutation |
| DB failure during processing | `500 Internal Server Error` | retryable by Stripe; no partial duplicate state if transaction rolls back |

## Processing rules

1. Resolve Stripe configuration and `ProviderMode`.
2. Read raw request body.
3. Validate signature.
4. Extract provider event id and event type.
5. Check `(ProviderKey, ProviderMode, ProviderEventId)` idempotency.
6. Persist `BillingProviderEvent` as received/processed/unsupported/failed.
7. For supported events, update normalized billing customer/subscription/payment records in one transaction.
8. Do not modify `UserPlanAssignments`.

## Error and logging boundaries

Allowed log fields:

- provider key/mode
- provider event id
- event type
- processing status
- failure category
- billing record ids
- user id where resolved

Forbidden log/persistence fields:

- raw JSON payload
- Stripe secret key
- webhook signing secret
- authorization headers
- card numbers/payment method details
- full billing address
