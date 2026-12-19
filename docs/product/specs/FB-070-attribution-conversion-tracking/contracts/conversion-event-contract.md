# Contract: Internal Conversion Events

## Service boundary

Expose an internal service boundary such as `IAcquisitionConversionRecorder` with methods for the three supported business events:

- `RecordAccountRegisteredAsync(...)`
- `RecordFirstChatTemplateCreatedAsync(...)`
- `RecordSubscriptionPurchasedAsync(...)`

Controllers/webhooks call business services as they do today; conversion recording runs only after the source business action has succeeded.

## Event names

Only the following conversion names are in FB-070 scope:

- `account_registered`
- `first_chat_template_created`
- `subscription_purchased`

Diagnostic engagement events such as video view, landing CTA click, sign-in click and page engagement are out of scope and must not receive meaningful conversion value in FB-070.

## Event IDs

| EventName | Required EventId |
|-----------|------------------|
| `account_registered` | `account_registered:{account_id}` |
| `first_chat_template_created` | `first_chat_template_created:{account_id}:{chat_template_id}` |
| `subscription_purchased` | `subscription_purchased:{subscription_id}` |

`EventId` is globally unique. Additional database uniqueness constraints must also prevent more than one `account_registered` or `first_chat_template_created` per account and more than one `subscription_purchased` per subscription.

## Payload fields

### Common fields

- `event_name`
- `event_id`
- `event_time`
- `user_id`
- `account_id`
- `attribution_model`: `last_touch`
- first-touch attribution fields
- last-touch attribution fields
- `first_landing_url`
- `first_referrer`
- `first_seen_at`
- `last_seen_at`

### `account_registered`

- `email_domain`
- `registration_method`
- proxy `value`: default `1.00`
- proxy `currency`: default `USD`

The full email address must not be stored in `PayloadJson`, logs or default external payload. Normalized SHA-256 email hash may be computed only for Google Ads enhanced conversions when the DB setting is explicitly enabled.

### `first_chat_template_created`

- `chat_template_id`
- `template_created_at`
- proxy `value`: default `5.00`
- proxy `currency`: default `USD`

The event is emitted only for the first successful Chat Template per account.

### `subscription_purchased`

- `subscription_id`
- `plan_name`
- `billing_period`
- `currency`
- `value`
- `purchased_at`

`value` must be the actual first paid amount from trusted billing records, converted from minor units where needed. Do not use list price, annualized price or estimated LTV.

## Dedupe behavior

- A duplicate event attempt returns an idempotent "already recorded" result and must not schedule duplicate external dispatch.
- Unique constraint collisions are handled as duplicate outcomes, not user-visible errors.
- External retry of an already persisted event uses the original `EventId` and stored payload snapshot.
- Billing provider duplicate/out-of-order events must not create duplicate purchase value.

## Failure behavior

- Internal event persistence failure is logged with safe context and must not break registration, template creation or trusted billing processing.
- External destination failure never blocks the source user flow.
- When all destinations are disabled, the event may be marked `Disabled` after persistence; it remains queryable internally.

## Logging

Allowed log fields:

- `event_name`
- `event_id`
- `account_id`
- `user_id`
- destination key
- status category
- correlation id

Forbidden log fields:

- full email;
- raw cookie value;
- raw external credential;
- raw provider response body containing secrets/PII;
- raw payment method details;
- transcript or attachment content.
