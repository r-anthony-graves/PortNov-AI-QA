# Research: Attribution and conversion tracking

## Decision: Capture attribution in ASP.NET Core middleware with a protected first-party cookie

Use `AttributionCaptureMiddleware` in `Portal` after `UseRouting()` and before authentication/endpoint mapping. The middleware reads only allowlisted query parameters on app routes, creates/updates a protected server-readable cookie and sets a 90-day sliding expiration from `last_seen_at`.

**Rationale**: registration and conversion events are server-side, so the attribution state must be readable by the server when Identity creates the account. A protected HttpOnly cookie survives register/login/onboarding redirects without adding visible form fields and keeps local browser JavaScript from becoming the source of truth.

**Alternatives considered**:

- Browser localStorage: rejected because server-side registration cannot reliably read it without adding a client handoff route and making browser script authoritative.
- Anonymous DB session row: rejected for MVP because it requires server-side visitor identity before account creation, adds cleanup complexity and still needs a cookie key.
- Capturing only on `/Register`: rejected because paid traffic may first land on `/Login`, onboarding or another app route before the user registers.

## Decision: Strict allowlist and bounded sanitization

The capture layer accepts only `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, `utm_term`, `gclid`, `gbraid`, `wbraid`, `fbclid`, `landing_cta` and `landing_cta_location`. Values are trimmed, normalized, length-limited and rejected if they contain unsafe control characters. Stored landing/referrer URLs are bounded and scrubbed for auth tokens, secrets and excessive query data.

**Rationale**: paid attribution identifiers can be useful but query strings may contain unrelated sensitive values. An explicit allowlist and sanitizer protects registration/login routes and prevents accidental storage of auth/payment/transcript data.

**Alternatives considered**:

- Store the full query string as JSON: rejected because it risks secret/PII capture and complicates reporting indexes.
- Accept every `utm_*` parameter: rejected because uncontrolled parameter names create unbounded schema/reporting churn.
- Drop click IDs and keep only UTM values: rejected because Google/Facebook paid attribution and Ads import need click identifiers when present.

## Decision: Store account attribution in a separate table

Create one `AccountAttribution` row per MVP account, where `account_id` equals Identity owner user id. Store first-touch fields, last-touch fields, `first_landing_url`, `first_referrer`, `last_landing_url`, `first_seen_at`, `last_seen_at`, binding timestamps and source metadata.

**Rationale**: attribution is a business analytics snapshot with its own lifecycle and reporting indexes. Keeping it separate from `UserProfile` avoids widening profile concerns and allows future account/team model migration with fewer profile-side changes.

**Alternatives considered**:

- Add many nullable columns to `UserProfile`: rejected because it mixes user profile and acquisition/reporting concerns.
- Store only JSON payload on the conversion event: rejected because reporting by campaign/source/gclid would be slower and attribution would not be reusable for later activation/purchase events.
- Create a new first-class `Account` entity: rejected because the spec explicitly maps MVP `account_id` to the Identity user/account owner id.

## Decision: Persist conversion events in an outbox before external dispatch

Create `AcquisitionConversionEvents` as the authoritative internal event/audit table and `AcquisitionConversionDispatchAttempts` for destination-specific attempts. Dispatch runs through a bounded in-process hosted service or explicit service tick registered inside `Portal`; external failures update retry/failure state and never block core user flows.

**Rationale**: FB-070 requires real events, dedupe and replay/triage. Existing in-memory business metrics are useful for operational counters but are not sufficient for persistent audit, ROAS reconciliation or retryable third-party dispatch.

**Alternatives considered**:

- Dispatch directly inside registration/template/billing request: rejected because third-party latency/failure would couple analytics to user-visible flows.
- Reuse only existing in-memory metrics queue: rejected because it loses durable audit/retry semantics.
- Add an external queue/service: rejected for MVP because the constitution prefers the modular monolith and no new distributed components without owner approval.

## Decision: Registration conversion fires only after accepted registration flow

For email/password registration, record/bind after Identity user creation succeeds, confirmation email is sent successfully and onboarding/account bootstrap has accepted the flow, before redirect to the existing confirmation page. Do not fire from `/ConfirmEmail`. For external OAuth registration, use the equivalent successful external-login confirmation/account-creation path.

**Rationale**: this matches the clarification that email confirmation is not required, while avoiding false conversions when validation fails or confirmation email delivery rolls the created Identity user back.

**Alternatives considered**:

- Fire on registration form POST start: rejected because invalid/failed submissions would count as registrations.
- Fire on `/ConfirmEmail`: rejected because it delays the acquisition conversion and could miss users who register but do not confirm immediately.
- Fire from both register and confirm email paths: rejected because it creates duplicate conversion risk.

## Decision: First template conversion belongs after committed first Chat Template save

Record `first_chat_template_created` from the chat-template creation service after the successful create transaction/commit. Use both the stable event id `first_chat_template_created:{account_id}:{chat_template_id}` and a database uniqueness rule that allows only one `first_chat_template_created` per account.

**Rationale**: the service owns quota, validation and transaction semantics for template creation. A unique account-level guard is required because two concurrent first-template attempts can generate different template IDs and therefore different event IDs.

**Alternatives considered**:

- Emit from `ChatsController` after service return: rejected because duplicate/concurrency logic belongs with the creation transaction.
- Count existing templates without an event-level unique guard: rejected because concurrent requests can both observe "no previous template".
- Emit for every template creation: rejected because the event is specifically first product activation.

## Decision: Purchase conversion uses trusted billing payment state

Record `subscription_purchased` only after normalized billing state confirms a succeeded paid subscription payment, currently via `StripeWebhookProcessor` handling trusted `invoice.paid`/succeeded `BillingPayment` data. The value is calculated from `BillingPayment.AmountPaidMinor` and currency; checkout success redirect alone is not sufficient.

**Rationale**: checkout redirect can arrive before payment confirmation or be repeated by the browser. The local billing tables already capture trusted provider events and paid amount, including coupons, proration and provider adjustments.

**Alternatives considered**:

- Fire on checkout success redirect: rejected because it is not a trusted payment source.
- Use plan list price or estimated LTV: rejected by clarification; value must be actual first paid amount.
- Fire on subscription created/updated without paid invoice: rejected because subscription lifecycle events can occur without first successful paid amount.

## Decision: Use GA4 MP as supplemental analytics and Google Data Manager API for Google Ads offline/enhanced conversions

Support optional GA4 Measurement Protocol and server-side GTM dispatch, but keep internal events authoritative. For Google Ads offline/enhanced conversion upload, plan against the Google Data Manager API path where configured, because Google documents it as the current offline/enhanced conversion route and documents restrictions for legacy Google Ads API offline conversion uploads after June 15, 2026.

**Rationale**: GA4 Measurement Protocol is documented by Google as server-to-server event collection intended to supplement tagging, not replace it, and full server-to-server reporting can be partial. Google Data Manager API documentation covers offline conversions and enhanced conversions for leads, while Google Ads API deprecation docs describe post-2026 restrictions for some offline conversion upload usage.

**Alternatives considered**:

- Browser-only pixels: rejected because application-side events are the source of truth.
- Only GA4 MP: rejected because Google Ads optimization/import needs Ads-facing conversion action mapping and click/user identifiers.
- Legacy Google Ads API `UploadClickConversions` as the only plan: rejected because current Google docs point new/restricted offline conversion integrations toward Data Manager API.

**References**:

- [GA4 Measurement Protocol](https://developers.google.com/analytics/devguides/collection/protocol/ga4)
- [Google Data Manager API offline conversions](https://developers.google.com/data-manager/api/devguides/events/google-ads/offline)
- [Data Manager API upgrade guide from Google Ads API](https://developers.google.com/data-manager/api/devguides/events/google-ads/offline/upgrade)
- [Google Ads API deprecations](https://developers.google.com/google-ads/api/docs/deprecations)

## Decision: Keep conversion settings in DB and secrets in environment/secret store

Use existing `ProviderSettings`/`RuntimeSettings` patterns for destination enablement, conversion action identifiers, proxy values, conversion currency and enhanced-conversion privacy switches. Store secret references in DB and resolve actual values from environment/user secrets/secret store, reflected as safe placeholders in `Portal/.env.example`.

**Rationale**: project constitution requires business/provider settings in MS SQL and no real secrets in tracked files. DB settings also let owner disable destinations per environment without a code change.

**Alternatives considered**:

- Hardcode conversion ids/proxy values in C#: rejected because marketing-owned settings need environment-specific control.
- Store secrets in `ProviderSettings.Value`: rejected because tracked seeds and DB dumps should not contain real credentials.
- Use static JSON/YAML config as the authority: rejected because the project already uses DB-backed provider settings for production behavior.

## Decision: Internal report defaults to last-touch, with first-touch fields retained

Create an internal SQL view/query over conversion events and account attribution that returns registrations, first template creations, subscriptions, funnel rates and revenue by last-touch `utm_campaign`, source and `gclid`, while keeping first-touch dimensions selectable for secondary analysis.

**Rationale**: clarification chose last-touch as default reporting/conversion attribution model, but first-touch remains useful for longer funnel analysis and manual campaign QA.

**Alternatives considered**:

- First-touch default reporting: rejected by clarification.
- Multi-touch weighted model: rejected as beyond MVP and requiring additional product/marketing rules.
- Build a new Portal dashboard: rejected by scope; FB-070 requires internal report/query only.

## Decision: Verification combines backend unit/integration tests with optional route-level UI checks

Add `Portal.Tests` coverage for parsing/sanitization, retention expiry, account binding, event creation/dedupe, dispatcher failure behavior, billing trigger and report formulas. Add `Portal.UiTests/FB-070-attribution-conversion-tracking.cs` only for browser-level route/cookie behavior and no visible attribution leakage, using `UiBrowserLauncher`.

**Rationale**: the feature is mostly backend/data/integration behavior, but cookie preservation across real browser redirects is easiest to verify through the existing Playwright harness if implementation uses browser-visible state.

**Alternatives considered**:

- UI-only verification: rejected because DB constraints, billing webhooks and dispatch retries need service/data tests.
- Backend-only verification: rejected if cookie/redirect behavior is implemented, because browser policies can differ from service-level test clients.
