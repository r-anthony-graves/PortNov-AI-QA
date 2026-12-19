# Contract: Stripe configuration

## ProviderSettings

Rows are stored in `dbo.ProviderSettings` with `ProviderKey = StripeBilling`.

| SettingKey | ValueType | Value | IsSecretReference | Required |
|---|---|---|---:|---:|
| `Enabled` | `Boolean` | `false` initially | 0 | Yes |
| `WebhooksEnabled` | `Boolean` | `false` initially | 0 | Yes |
| `CheckoutEnabled` | `Boolean` | `false` initially | 0 | Yes |
| `CustomerPortalEnabled` | `Boolean` | `false` initially | 0 | Yes |
| `TestMode` | `Boolean` | `true` initially for local/test seed | 0 | Yes |
| `SecretKeySecret` | `SecretReference` | `Billing__Stripe__SecretKey` | 1 | Yes when any Stripe server-side flow is enabled |
| `WebhookSecret` | `SecretReference` | `Billing__Stripe__WebhookSecret` | 1 | Yes when `WebhooksEnabled = true` |

## Environment variables

Tracked examples must include placeholders only:

```text
Billing__Stripe__SecretKey=<stripe-secret-key>
Billing__Stripe__WebhookSecret=<stripe-webhook-signing-secret>
```

Rules:

- Real values must not be committed.
- Values are read from runtime configuration/environment.
- `SecretKeySecret` and `WebhookSecret` store environment variable names, not the secret values.
- `Billing__Stripe__PublishableKey` is not required in FB-029 because checkout/customer portal UI is out of scope. If FB-030 needs it, that feature updates env samples.

## Feature flag behavior

| Flag | FB-029 behavior |
|---|---|
| `Enabled = false` | Stripe module refuses all Stripe operations except safe configuration inspection. |
| `WebhooksEnabled = false` | Webhook endpoint returns a safe disabled result and does not process events. |
| `CheckoutEnabled` | Stored/validated only; no checkout user flow in FB-029. |
| `CustomerPortalEnabled` | Stored/validated only; no customer portal user flow in FB-029. |
| `TestMode = true` | Persisted `ProviderMode = Test`. |
| `TestMode = false` | Persisted `ProviderMode = Live`. |

## Plan price mappings

Stripe price ids for paid plans are stored in `dbo.PlanBillingPrices`.

Required checks:

- No hardcoded Stripe price ids in production code.
- Free plan may have no price mapping.
- Basic/Gold mappings are expected before FB-030 checkout can start.
- Test and live mappings are independent through `ProviderMode`.
