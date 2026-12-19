# Contract: Internal Acquisition Report/Query

## Scope

Provide an internal SQL/reporting dataset for owner/operator use. FB-070 does not add a Portal dashboard, sidebar item, public API or user-facing table.

## Default attribution model

Default reporting uses last-touch attribution.

The report must still expose first-touch fields for secondary analysis.

## Required parameters

| Parameter | Type | Rules |
|-----------|------|-------|
| `StartUtc` | datetime2 | Inclusive lower bound on `OccurredAtUtc`. |
| `EndUtc` | datetime2 | Exclusive upper bound on `OccurredAtUtc`; must be greater than `StartUtc`. |
| `AttributionModel` | string | Default `LastTouch`; `FirstTouch` may be supported for secondary analysis. |
| `GroupBy` | string | Must support campaign/source/gclid dimensions required below. |

## Required default dimensions

- `last_touch_utm_source`
- `last_touch_utm_campaign`
- `last_touch_gclid`
- `last_touch_utm_medium`

## Required secondary dimensions

- `first_touch_utm_source`
- `first_touch_utm_campaign`
- `first_touch_gclid`
- `first_seen_at_utc`

## Required measures

| Measure | Definition |
|---------|------------|
| `registrations` | Count distinct accounts with `event_name = 'account_registered'`. |
| `first_chat_templates` | Count distinct accounts with `event_name = 'first_chat_template_created'`. |
| `subscriptions` | Count distinct subscriptions with `event_name = 'subscription_purchased'`. |
| `registration_to_template_rate` | `first_chat_templates / registrations`; returns `0` or null when registrations is zero. |
| `template_to_subscription_rate` | `subscriptions / first_chat_templates`; returns `0` or null when first_chat_templates is zero. |
| `revenue` | Sum of `subscription_purchased.value` only, grouped by currency. |
| `currency` | Currency code for revenue grouping. |

## Output rules

- Proxy values from registration and activation are excluded from revenue.
- Missing attribution values are grouped as null/unknown, not dropped.
- No row may expose full email, raw cookie values, raw referrer query secrets, payment method details, transcripts or provider credentials.
- Funnel rates must never return NaN/Infinity.
- First-touch and last-touch dimensions must be historically stable based on the denormalized event snapshot, not live recomputation from mutable account state.

## Suggested SQL object

Preferred object: `dbo.AcquisitionConversionFunnelByAttribution` view or equivalent documented SQL query.

The view/query should read from:

- `dbo.AcquisitionConversionEvents`
- `dbo.AccountAttributions` only when supplemental account-level fields are needed

Indexes required for reasonable MVP performance:

- `(EventName, OccurredAtUtc)`
- last-touch `UtmCampaign`, `UtmSource`, `Gclid`
- first-touch `UtmCampaign`, `UtmSource`

## Smoke test expectations

With seeded test data across two campaigns:

- registrations and first template counts differ when one account has no activation;
- subscription count and revenue include only purchase events;
- last-touch campaign grouping is the default;
- first-touch dimensions are selectable for manual comparison;
- zero-denominator groups return deterministic empty/zero/null rates.
