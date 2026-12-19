# Contract: External Conversion Dispatch

## Principle

`AcquisitionConversionEvents` is the source of truth. GA4 Measurement Protocol, server-side GTM and Google Ads Data Manager receive downstream copies only when configured. Disabled or failing destinations must not block registration, Chat Template creation or billing webhook processing.

## Destination configuration

Destination enablement, identifiers, conversion action names and privacy switches are read from DB-backed `ProviderSettings`/`RuntimeSettings`. Secret-bearing settings store secret reference names that resolve to environment/user-secret values.

Default destination state:

- GA4: disabled.
- Server-side GTM: disabled.
- Google Ads Data Manager: disabled.
- Enhanced conversions hashed email: disabled.
- Proxy value defaults: `account_registered = 1.00 USD`, `first_chat_template_created = 5.00 USD`; these values are optimization weights and not revenue.

## Dispatch lifecycle

1. Recorder persists `AcquisitionConversionEvent`.
2. Dispatcher creates destination attempts for enabled destinations.
3. Attempt serializes a sanitized payload for the destination.
4. Destination client sends with bounded timeout and cancellation support.
5. Attempt stores success/failure category, safe response summary and optional provider request id.
6. Retryable failures schedule `NextAttemptAtUtc`; permanent failures do not retry.
7. Event `DispatchStatus` is updated from attempt outcomes.

## Retry rules

- Retry only persisted events.
- Reuse the original `event_id`.
- Never generate duplicate conversion value for a destination after a succeeded attempt.
- Use bounded backoff and max attempts defined in code/constants or DB-backed runtime setting if implementation needs owner control.
- Store `FailedPermanent` for validation/configuration errors that will not succeed without setting changes.

## GA4 Measurement Protocol payload

When GA4 is enabled:

- Use configured `MeasurementId` and resolved API secret.
- Send event name mapped from internal conversion name.
- Include `event_id`, `event_time`, value/currency where relevant and attribution fields.
- Include `client_id` only if reliably captured from accepted first-party analytics state; do not fabricate a client id.
- Do not send full email or raw PII.

GA4 MP is supplemental analytics dispatch; internal event persistence remains authoritative.

## Server-side GTM payload

When server-side GTM is enabled:

- POST a common conversion envelope to the configured endpoint URL.
- Include event id/name/time, account/user ids, value/currency and attribution fields.
- Include optional auth/header secret only from resolved secret reference.
- Treat non-2xx responses and timeouts as retryable unless response category is clearly permanent validation/configuration failure.

## Google Ads Data Manager payload

When Google Ads Data Manager is enabled:

- Use configured operating/conversion customer context and conversion action mapping for each event.
- Include event id/name/time, conversion action id/name, value/currency and available click identifiers (`gclid`, `gbraid`, `wbraid`) from default last-touch attribution.
- Include attribution fields that are accepted by the destination mapping.
- For enhanced conversions, compute normalized SHA-256 hashed email only when `EnhancedConversionsHashedEmailEnabled = true`; raw email is never sent.
- When enhanced conversions are disabled, assert no raw email, normalized email or email hash is present in the outgoing request.
- If click identifiers and allowed user identifiers are missing, record a permanent or skipped destination result according to destination validation rules while keeping the internal event.

## Privacy and safety

- Do not send raw email by default.
- Do not store normalized hashed email in the internal event unless owner explicitly approves that as a separate privacy decision.
- Do not send cookies, auth tokens, passwords, payment details, Stripe secrets, transcripts or raw referrer query strings.
- Sanitize response summaries before storing/logging.

## Observability

Log safe events for:

- destination disabled;
- configuration missing/invalid;
- dispatch attempt started;
- dispatch succeeded;
- dispatch failed retryable/permanent;
- retry exhausted;
- duplicate dispatch suppressed.

Logs include event id/name, destination key, status category and correlation id, without secrets/PII.
