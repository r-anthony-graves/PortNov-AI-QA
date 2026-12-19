# Feature Specification: Billing Foundation and Payment Provider

**Feature Branch**: `FB-029-billing-foundation`  
**Created.**: 2026-05-19  
**Status**: Draft  
**Input description**: “ZFB-029: Billing foundation and payment provider. Basic billing model on top of existingtariffs and user assignments: customer/subscription/payment status, concrete Stripe billing module with feature flags/provider settings,storing payment/billing metadata in the database, secure processing of webhook events and structured logging without secrets andextra PII. Basic/Gold prices remain managed business data and are not hardcoded in code.

## Purpose and boundaries

- **Purpose of the user script**: lay a billing foundation for Product.Name paid fares so that Portal can linkuser with billing customer/subscription/payment status, accept confirmed Stripe events and store provider metadata withoutHardcoded prices, secrets, or proliferation of Stripe-specific details beyond the billing module.
- **Outside the region**: self-service tariff and checkout UI (FB-030), billing account page/customer portal UIFB-031, usage visibility and limit notifications (FB-032), runtime enforcement of payment statuses and grace behavior(FB-033), invoices/receipts/tax/commercial requisites and direct billing post-MVP (FB-034), reprocessing and reconciliation failed/unmatchedbilling events (FB-037), new public pricing page, changes to existing UI/navigation, commands/multi-accounts.
- **User roles affected**: a registered user of the platform as the owner of a future billing account;system owner/operator as provider settings, feature flags and schema sync administrator; Stripe as externalPayment provider concrete module; the end client of the chat link does not receive a new script.
- **BRD compliance**: implements [docs/Product.Name-BRD.md](../../docs/Product.Name-BRD.md), Sections 5.0 General architectural requirements: configuration in the database6.6 Tariffs and Billing, 7 Non-functional Requirements, 8 Tariff Plans (MVP) and 11 Assumptions anddependency”.
- **backlog correspondence**: implements [FB-029: Billing Foundation and Payment Provider] (../../docs/Feature-Backlog.md) from the Billing and Payment section; prepares the foundation for FB-030-FB-033, but does not implement their user flows.
- **Bug Backlog Compliance**: It doesn't apply.
- **Git workflow**: feature branch `FB-029-billing-foundation`; spec directory: `specs/FB-029-billing-foundation`.
- **MVP/US market/out-of-scope check**: the feature is included in the MVP for the US market as the foundation of the subscription model Free/Basic/Gold.adds out-of-scope direct billing/invoicing; Stripe is used as a concrete MVP provider with feature flags/provider settings.generic payment gateway abstraction is not introduced until the second real provider is available.[docs/StripeDoc.md] (../../docs/StripeDoc.md).

## Clarifications

### Session 2026-05-19

- Q: Do you need generic provider-neutral payment gateway abstraction for FB-029? -> A: No. Option C agreed:Portal's internal billing model stores `ProviderKey`, normalized statuses, and audit/idempotency records, but Stripe is implemented asconcrete billing module with DB-backed feature flags/provider settings. Generalized gateway abstraction is postponed untilThe emergence of a second real payment provider.
- Q: Which Stripe feature flags are included in the FB-029? -> A: Store and validate `Enabled`, `WebhooksEnabled`, `CheckoutEnabled`, `CustomerPortalEnabled`,`TestMode`; FB-029 implements foundation/webhooks and checkout/customer portal flows remain in ZZXPH7ZZ/ZZXPH8ZZ.
- Q: What Stripe webhook events FB-029 should map into a normalized billing state? -> A: `checkout.session.completed`, `customer.subscription.created`,`customer.subscription.updated`, `customer.subscription.deleted`, `invoice.paid`, `invoice.payment_failed`; other valid events are stored as unsupported/ignored.
- Q: Should FB-029 change `UserPlanAssignments` after confirmed billing status? -> A: No. FB-029 onlywrites/updates billing records; `UserPlanAssignments` changes to FB-030 after checkout intent and confirmed billingstatus.
- Q: How to share Stripe test/live data? -> A: Store `ProviderMode = Test/Live` in billing records, provider events and plan price mappings; uniqueness build on `(ProviderKey, ProviderMode, ProviderId)`.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: Nope.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: no, because FB-029 does not add user UI; tariff selection UI, billing account page and provider-hosted management are issued to ZZXPH1ZZ/ZZXPH2ZZ.
- **Selected and agreed decision**: Save the current Portal navigation and implement only the backend/data/provider foundation.
- **UILib reference examples**: not applicable; no suitable UI example is required because new UI patterns, forms, tables, tabs, KPI blocks and navigation changes are not included in FB-029.
- **Component style**: `_Layout`, `_Navigation`, `_TopNavbar`, `ibox`, Bootstrap and Font Awesome do not change.
- **Portal UI Conventions: not applicable; tabs, confirmation dialog and notifications are unchanged.

## User scripts and check *(required)*

### User History 1 - Normalized Billing State Portal (Priority: P1)

As the owner of the system, I want to keep billing customer/subscription/payment status in the internal Portal model with `ProviderKey`.Checkout, account management and lifecycle enforcement could work with normalized statuses without smearing.Stripe-specific details throughout the app.

**Why is this a priority?**: Without an internal billing state, subsequent FB-030-FB-033 will be forced to link UI and business rules directly to Stripe records, making lifecycle support and control more difficult.

**Independent verification**: create a test user with a Basic/Gold tariff, write a billing customer/subscription/payment metadata for`ProviderKey = StripeBilling`, check reading normalized billing state and no hardcoded Stripe price/status logic outside billingmodule.

**Acceptance scenarios**:

1. **Dano.** The registered user has an active tariff assignment from FB-004, ** when** created orUpdated by its billing customer/subscription record, **then** the system links the billing metadata to the user and the plan withoutChanges in the existing history of tariff assignments.
2. **Dano.** The system has a provider metadata for Stripe, **when** billing service reads customer/subscription/payment status, **then**heReturns normalized Portal statuses and provider identifiers without disclosing Stripe secret values.
3. **Dano.** Basic/Gold prices change as business data, ** when** a future checkout flow requests price metadata, **then** it can get the provider price mapping from the database rather than from hardcoded values in the code.

---

### User History 2 - Concrete Stripe module with feature flags (Priority: P1)

As a Portal developer, I want to connect Stripe as a concrete billing module with feature flags/provider settings so that MVP can honestly use Stripe Checkout/webhooks without premature generic gateway abstraction.

**Why is this a priority?**: Stripe integration details are specific to Checkout, hosted flows, and webhook signatures; trying to hide them behind a universal gateway will now create a leaky abstraction and complicate management.

**Independent verification**: In the test configuration, enable provider key `StripeBilling` and flags ZZXPH1ZZ/ZZXPH2ZZ, call StripeModule configuration validation and ensure that disabled flags block the corresponding Stripe flows without changinginternal billing records. Flags `CheckoutEnabled` and `CustomerPortalEnabled` must be stored and validated in FB-029, but customThese flows are implemented in ZZXPH6ZZ/ZZXPH7ZZ.

**Acceptance scenarios**:

1. **Dano.** Provider `StripeBilling` is active in the database, the desired feature flag is enabled and secret references are set, ** when**The application validates the billing provider configuration, **then** it confirms the readiness of the Stripe module.Logging secret values.
2. **Dano.** Stripe secret key or webhook signing secret is missing, ** when** corresponding Stripe flow is enabled*The system returns the diagnosable configuration error without insecure fallback.
3. **Dano.** There will be another payment provider in the future, ** when a separate decision is made to connect it,**The existing billing customer/subscription/payment records already contain `ProviderKey`, but generic gateway abstraction is only introduced.Based on the real second provider contract.

---

### User History 3 - Secure handling of webhook events (Priority: P1)

As a Portal system, I want to accept Stripe webhook events safely and idempotently, so that billing status is updated only on confirmed provider events and does not duplicate when delivery repeats.

**Why is this a priority?**: Payment status cannot be updated on the redirect/success page; StripeDoc specifies that fulfillment/status should be based on post-payment events.

**Independent verification**: send Stripe webhook payloads with valid and invalid signature, repeatsame event id and check that the valid event is processed once and the invalid is rejected without changing the billingstate.

**Acceptance scenarios**:

1. **Dano.** Stripe sends webhook with a valid signature, ** when** Portal receives `checkout.session.completed`, `customer.subscription.created`, `customer.subscription.updated`,`customer.subscription.deleted`, `invoice.paid` or `invoice.payment_failed`, **then** the event is saved for idempotency/audit and mapped into normalized Portal billingevent/status.ZZ
2. **Dano.** Stripe repeats the already processed event id, ** when** Portal receives re-delivery, ** then** the system does not create a re-modification of the billing state and fixes idempotent duplicate handling.
3. **Dano.** The webhook signature is invalid or the signature secret is missing, ** when** Portal receives a payload, **then** the event is rejected, the billing state does not change, and the log contains only secure diagnostics.

---

### User History 4 - Billing Events Audit and Observation (Priority: P2)

As a system owner/operator, I want to see secure audit trail billing events to disassemble payment/provider incidents without access to full payloads, card data or secrets.

**Why is this a priority?**: Payment integration requires transparency and repeatable diagnosis, but billing logs should not become a source of PII/secret leakage.

**Independent verification**: Process a successful, erroneous and unsupported provider event, then check billing event records and Serilog output for event id/status/failure category without secrets and unnecessary PII.

**Acceptance scenarios**:

1. **Dano.** Billing event processed successfully, ** when** operator checks audit data, **then** provider key is available,provider event id, normalized event type, affected user/customer/subscription ids, timestamps and processing status.
2. **Dano.** The provider event is not supported in FB-029, ** when** it is received with a valid signature, **then** the system fixes ignored/unsupported status without dropping webhook endpoint.
3. **Dano.** provider or DB operation ended in an error, ** when** the error is logged, **then** the log contains correlation/eventidentifiers and failure category but does not contain raw payload, secret key, webhook secret, card data or full billingaddress.

### Border cases

- The user has several historical tariff assignments: the billing record must refer to the current effective plan without deleting the FB-004 history.
- The user does not have an active plan assignment: billing operation returns the diagnosed configuration/data error and does not create a invalid paid subscription.
- Stripe webhook confirms paid subscription for the user: FB-029 only updates billing records/statuses; change`UserPlanAssignments` remains the responsibility of FB-030 after local checkout intent and confirmed billing status.
- Provider price mapping is not available for the paid plan: future checkout should not start; FB-029 should store the state as configuration error, not hardcoded fallback.
- Stripe webhook comes before the local creation of the customer/subscription record: the event is saved as received/unmatched or failed-processingfor audit/diagnostics; secure reprocessing and reconciliation are made in FB-037.
- Stripe event contains PII-heavy payload: raw payload can only be used in transit for signature validation and mapping; permanent storage allows only sanitized metadata/provider ids/status.
- Parallel webhook deliveries for a single subscription should not result in inconsistent status or duplicate event processing.
- Provider secret reference indicates missing environment variable: Stripe moduleA misconfigured error does not reveal the name/value of the real secret beyond the canonical variable name.

## Requirements * (required)*

### Functional requirements

- **FR-001: The system MUST add an internal Portal billing domain for customer, subscription, payment status,event provider and price provider metadata over existing `Plans` and `UserPlanAssignments`; records must be stored by `ProviderKey`,`ProviderMode = Test/Live` and Normalized Portal Statuses.
- **FR-002**: The system MUST store billing metadata in MS SQL via EF Core runtime access and the `Database` project; EF migrations and Code First schema management are prohibited.
- **FR-003**: The system MUST implement Stripe as a concrete billing module with DB-backed feature flags/provider settings; generic multi-provider payment gateway abstraction in FB-029 is NOT introduced.
- **FR-003a**: Stripe feature flags in scope FB-029: `Enabled`, `WebhooksEnabled`, `CheckoutEnabled`, `CustomerPortalEnabled`, `TestMode`. FB-029 muststore and validate all these flags, but the implementation of the checkout and customer portal user flows remains in theFB-030 and FB-031.
- **FR-003b**: `TestMode` MUST be swapped to persisted `ProviderMode` (Z`Test` or `Live`) for billing records, providerEvents and plan price mappings; test/live provider ids should not be mixed into unique constraints or lookup logic.
- **FR-004**: The system MUST store Stripe non-secret provider settings and secret-reference names in `ProviderSettings` orassociated DB-backed objects; real secrets should not be stored in databases, tracked config, or logs.
- **FR-005**: The system MUST add canonical `.env.example` placeholders at least for `Billing__Stripe__SecretKey` and ZZXPH2Z; if a subsequentCheckout planning requires a client-facing key, `Billing__Stripe__PublishableKey` must be explicitly marked as a non-secret placeholder.
- **FR-006**: The system MUST store mapping between paid plans and Stripe price identifiers as business data in the database so that Basic/Gold price metadata is not hardcoded in the code.
- **FR-007: The system MUST validate the Stripe webhook signature before changing the billing state; unverified webhook payloads cannot change the customer/subscription/payment status.
- **FR-008**: The system MUST provide idempotency across provider event id, provider key and provider mode so that repeatWebhook deliveries did not create a repeat state change, and test/live events did not conflict with each other.
- **FR-009**: The system MUST map supported Stripe webhook events into normalized Portal billing events/statuses: `checkout.session.completed`, `customer.subscription.created`, `customer.subscription.updated`, `customer.subscription.deleted`, `invoice.paid`, `invoice.payment_failed`.
- **FR-009a**: Any other validly signed Stripe events in scope webhook endpoint MUST be saved with processingZZXPH0ZZ/audit/idempotency status for audit/idempotency and must not break the endpoint or change the billing state.
- **FR-010**: The system MUST store subscription/payment status so that FB-033 can later apply `active`, `past_due`, `canceled`, `unpaid`, `payment_failed` and grace behavior without changing the base model.
- **FR-011**: The system MUST NOT modify `UserPlanAssignments` to FB-029. Confirmed Stripe events update only billingrecords/statuses; fare assignment or change is performed at FB-030 after local checkout intent and confirmed billingstatus.
- **FR-012**: The system MUST retain audit-friendly processing of billing events: received timestamp, processed timestamp,provider key, provider event id, event type, processing status, failure category, affected ids and sanitized metadata.
- **FR-013**: The system MUST NOT store or log raw Stripe payload, card data, secret key, webhook secret,authorization headers, full billing address or excess PII; provider ids, status, amount/currency, plan id andmasked/sanitized diagnostics.
- **FR-014**: The system MUST store failed/unmatched billing events with sufficient sanitized diagnostics for future reprocessing and reconciliation in FB-037; FB-029 does not implement reprocessing flow.
- **FR-015**: The system MUST remain compliant with existing ZZXPH0ZZ/ZZXPH1ZZ tariffs and quotas: billing status supplementsthe tariff assignment, but does not remove the usage history, quota events or plan assignment history.
- **FR-016**: The system MUST document Stripe-specific assumptions and references through `docs/StripeDoc.md`, keeping internalBilling records are normalized and provider-aware instead of generic gateway abstraction.

### Authorization and security

- **AUTH-001**: The user of the platform does not receive new UI accesses in FB-029; the average user cannot change provider settings, billing events, customer/subscription records or price mapping directly.
- **AUTH-002**: Administrative browsing operations of billing events and future reprocessing/reconciliation of FB-037, if added toadmin tooling should be available only through the Identity role/policy system administrator/operator level.
- **AUTH-003**: External webhook endpoint does not use antiforgery token because the request comes from Stripe.Signature validation, HTTPS assumption, idempotency and limited processing of supported eventtypes.
- **AUTH-004**: Any future internal state-changing actions for billing configuration or FB-037 recovery/reconciliation must have server-side validation, authorization policy and CSRF protection for UI/form flows.
- **AUTH-005**: Operations with users/roles do not change; if billing logic connects the record to the user, itYou must use existing Identity identifiers and not enter the custom password/auth flow.
- **AUTH-006**: Billing logs, audit trail and exception messages should not disclose Stripe secret key, webhook signingsecret, authorization headers, full payment method data, card numbers or excess PII.

### Data and models

- **Substances**: existing `Plans`, `UserPlanAssignments`, `ProviderSettings`; new or extended entities `BillingCustomer`, `BillingSubscription`, `BillingPayment`,`BillingProviderEvent`, `PlanBillingPrice` or equivalent normalized provider-aware models. Billing provider records should include`ProviderMode` (ZZZXPH9ZZ/ZZXPH10ZZ) next to `ProviderKey`.
- **Changes to ApplicationDbContext/EF Core models**: EF Core runtime entities/queries is required for billing customers, subscriptions, payments, provider events and plan/provider price mappings; changes must correspond to `Database` objects.
- **Source of business data**: MS SQL via EF Core runtime data access in `Portal`; `ChatWebApp` does not receive direct payment provider integration into FB-029.
- **Business settings/tariffs/limits**: Stripe provider enabled state, feature flags (`Enabled`, `WebhooksEnabled`, `CheckoutEnabled`, `CustomerPortalEnabled`, `TestMode`),Provider key, non-secret module settings, secret-reference names and plan-to-price mappings are stored in the database. Basic/GoldZPrice identifiers and currency/interval metadata are not hardcode.
- **File configuration**: Real Stripe secrets are transmitted only through runtime configuration/environment variables. `.env.example`, `Portal/.env.example`compose/sample env must contain safe placeholders for canonical names without real values.Business settings are not transferred to JSON/YAML/static config.

### Database and Database Project

- **Affected Database Project Objects**: existing `dbo.Plans`, `dbo.UserPlanAssignments`, `dbo.ProviderSettings`; new tables for billing customers,billing subscriptions, billing payments/status records, billing provider events/webhook audit and plan billing price mappings;indexes/constraints for provider ids and idempotency.
- **Expected schema diff**: adding billing foundation tables to `dbo` scheme, foreign keys to `AspNetUsers`, `Plans` and`UserPlanAssignments`; `ProviderMode` (ZZXPH5ZZ/ZZXPH6ZZ) in all provider-bound billing records; unique constraints on`(ProviderKey, ProviderMode, ProviderCustomerId)`, `(ProviderKey, ProviderMode, ProviderSubscriptionId)`, `(ProviderKey, ProviderMode, ProviderEventId)` and for plan price mappings on `(PlanId, ProviderKey, ProviderMode, PriceLookupKey)` or equivalent stable key; indexes on `UserId`,`PlanId`, `Status`, `CurrentPeriodEndUtc`, `ProcessedAtUtc`; check constraints for valid statuses, provider modes and non-negativeamount of values.
- **Transfer/backfill/cleanup of data**: existing users do not require immediate billing of customer/subscription backfill; Free users canNo billing customer. Existing paid/manual assignments require documented optional backfill only afterwithout removing `UserPlanAssignments` and quota history.
- **Risks of deleting/changing existing data**: schema sync must not delete existing tariff/quota/Identity data; any drop/alter data loss operations must be stopped before manual approval.
- **Remote target database for sync**: the same remote target database that the owner updates through the schema compare/update for the `Database` project; before the sync you need a backup/snapshot or a confirmed rollback plan.
- **Checking plan after schema sync**: check for new billing tables/constraints/indexes, `Plans`, `UserPlanAssignments` and quotatables, active Stripe provider settings with secret references, lack of plaintext secrets, uniqueness of providerevent id, the ability to record test billing customer/subscription/event and perform safe duplicate-event check.

## Observations and errors

- **Logated events**: billing provider configuration validated/invalid, billing customer linked, subscription status changed, payment status changed, supported webhook processed, webhook signature invalid, webhook duplicate ignored, unsupported webhook ignored, webhook processing failed, plan price mapping missing, provider secret reference missing.
- **User errors**: The user UI in FB-029 does not change. Future UI flows need to get secure businessErrors such as “Payment Configuration temporarily unavailable” or “Payment Status pending confirmation” without Stripeinternals.
- **Developer/operational errors**: missing secret reference, missing environment variable, missing plan price mapping,duplicate active billing subscription, unsupported provider event, DB write conflict and signature validation failureDiagnosed via Serilog with correlation/provider event ids without raw payload/secrets.

## Success criteria * (required)*

### Measurable results

- **SC-001**: 100% billing customer/subscription/payment statuses from scope FB-029 are available through the normalized Portal billing model with `ProviderKey`; Stripe-specific handling remains inside the Stripe billing module.
- **SC-002**: Re-delivery of the same provider event id is treated idempotently: billing state changes no more than once in 100% of test repeats.
- **SC-003**: Webhook with invalid signature does not change the billing state in 100% of verified scenarios.
- **SC-004**: Basic/Gold provider price metadata reads from the database; search by production code does not find hardcoded Stripe price ids or hardcoded paid plan prices.
- **SC-005**: In test logs and audit records for successful/erroneous billing events, there are no Stripe secret key, webhook secret, raw payload, card data and authorization headers.
- **SC-006**: The new developer can identify the required Stripe local placeholders by `.env.example` and `docs/StripeDoc.md` in no more than 10 minutes without access to real secrets.
- **SC-007**: Schema verification confirms the preservation of existing tariff/quota/user assignment data and the presence of unique constraints for provider event/customer/subscription identifiers.
- **SC-008**: Configuration validation covers 100% Stripe flags from FB-029: disabled `Enabled` blocks Stripemodule disabled by `WebhooksEnabled` blocks webhook processing, and ZZXPH2ZZ/ZZXPH3ZZ is saved for ZZXPH5ZZ/ZZXPH6ZZ without startingUser flows in FB-029.
- **SC-009**: For 100% supported Stripe events from FR-009, there is a mapping test confirmation to normalized billing.event/status; for at least one valid unsupported event, there is a confirmation of saving ZZXPH0ZZ/ZZXPH1ZZ without changing billingstate.
- **SC-010**: At 100% webhook/status tests FB-029 does not create or modify `UserPlanAssignments`; verification confirms that tariff assignments remain unchanged until FB-030 checkout flow.
- **SC-011**: Test/live Stripe data separation confirmed by tests: the same provider ids in different `ProviderMode` do not conflict, and lookup/idempotency always take into account `ProviderKey + ProviderMode`.

## Verification plan

- **Minimum local inspection**: perform `dotnet build Portal.sln`; separately fix if `Database.sqlproj` requires inaccessible SSDT/MSBuild tooling.
- **Backend checks**: add focused tests to `Portal.Tests` for normalized status mapping on `checkout.session.completed`, `customer.subscription.created`, `customer.subscription.updated`,`customer.subscription.deleted`, `invoice.paid`, `invoice.payment_failed`; Stripe module feature flags/configuration validation (Z`Enabled`, `WebhooksEnabled`, `CheckoutEnabled`, Z`CustomerPortalEnabled`),`TestMode`); persisted `ProviderMode` and test/live uniqueness/idempotency; no changes to `UserPlanAssignments` in FB-029 webhook/status flows;missing secrets, webhook signature valid/invalid, duplicate provider event id, unsupported event, missing plan pricemapping and status persistence.
- **UI checks: New UI screens and Playwright UI tests are not required for the FB-029. For regression after implementationcheck that existing Portal pages have not received new sidebar/topbar/breadcrumb/profile/search elements and that the startup does not break`/Chats`.
- **Pre-fix UI Verification for Bugfix**: It doesn't apply.
- **Post-fix UI Verification for Bugfix**: It doesn't apply.
- **Git branch/commit for bugfix**: It doesn't apply.
- **Launching UI tests**: If an implementation affects startup/routing or adds a visible error state, check `GET http://localhost:64921/Chats`.Portal not running, pick up the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, run the relevant smoke/filter through `Portal.UiTests` with `UiBrowserLauncher`,Then stop the compose stack if it was raised just for the test. If the UI does not change and the startup is not affected,Feature-specific Playwright tests are not required.
- **Testing `.env.example`**: Check that `.env.example`, `Portal/.env.example` and relevant compose/sample env contain Stripe placeholders with canonical names without real secrets; check that tracked config does not contain Stripe secret values.
- **Database checks**: check Database ZZXPH0Z compare diff, new billing tables/constraints/indexes, ZZXPH2Z provider settings forStripe secret references, no EF migrations, no drop operations with data loss, successful post-syncQuestions and idempotency constraint by provider event id.

## Assumptions

- FB-002 and FB-004 already provide `Plans`, `UserPlanAssignments`, quotas and DB-backed provider/runtime settings; FB-029 does not replace them, but adds billing metadata on top of them.
- Free plan does not require a Stripe customer/subscription record before attempting a paid checkout or provider event.
- Stripe is the only concrete provider in the FB-029 MVP; the domain model stores `ProviderKey`, `ProviderMode`, andNormalized statuses/events, but generic payment gateway abstraction is delayed until a second real provider is available.contract.
- FB-029 prepares a subscription-oriented foundation; the actual checkout/upgrade/downgrade flow is implemented in FB-030.
- Billing lifecycle enforcement, paid capacity blocking and grace behavior do not apply to FB-029 and remain scope FB-033.
- Stripe raw request body may be processed transitively for signature verification, but should not be stored or logged as raw payload.
- Price amounts and provider price ids for Basic/Gold are business data and must be managed through the database; commercial price values remain the decision of the product owner.
