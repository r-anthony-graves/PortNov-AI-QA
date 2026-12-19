# Feature specification: Attribution and conversion tracking

**Feature Branch**: `FB-070-attribution-conversion-tracking`  
**Created.**: 2026-08-12  
**Status**: Draft - ready for planning  
**Input description**: "Change Request: implement application-side tracking for paid traffic with `rent.chatby.link` in `app.chatby.link`,Save attribution prior to registration, link it to account/user and send real conversion events: registrationThe first Chat Template and Subscription purchase.

## Purpose and boundaries

- **Purpose of the user script**: product owner and marketing get a strong link between paid traffic attribution andreal results within the application: account registration, creation of the first Chat Template and purchaseSubscription.
- **Outside the region**: Landing changes `rent.chatby.link`, tracking landing CTA click/video ZZXPH2Z engagement as meaningfulprimary conversions, client-side browser pixel as a source of truth, new Portal UI/dashboard, change pricing/checkout UXbilling lifecycle enforcement beyond first paid activation, campaigns/CRM automationPaid historical traffic before release.
- **User roles affected**: anonymous visitor prior to registration, new registered user of Portal, ownerProduct/marketing as consumer acquisition reporting, operator/developer as owner of analytics/conversion configuration.The end client of the chat link does not receive a new script.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Sections 1 Brief Summary, 3.1 Principal User, 4 Decision Review, 5. 1st"Authentication", 5.2.1 "Basic parameters", 5.9.1 "User and activity metrics", 5.9.5 "Collection architecture"Metric", 6.1 US-001 "Registration", 6.2 US-003 "Creation of a chat" and 6.6 US-020 "Fare Selection".
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-070: Attribution and conversion tracking`; feature complements completed `FB-003`, `FB-005`, `FB-018`, `FB-029` and `FB-030`.
- **Backlog closeout**: After successful implementation, item `FB-070` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker remains, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: This is a backlog feature, not a bugfix.
- **Git workflow**: current feature branch `FB-070-attribution-conversion-tracking` created mandatory pre-specify hook prior to the creation of spec/checklist artifacts.
- **MVP/US market/out-of-scope check**: The feature is included in MVP as acquisition/revenue measurement for US-market launch. It does not add out-of-scope BRD items: team accounts, native mobile app, direct billing/invoices, HIPAA workflow or formal SLA.

## Clarifications

### Session 2026-08-12

- Q: When is `account_registered` perfect? A: After successful creation of an Identity user, successful sending confirmation email and acceptance of registration flow; email confirmation is not required.
- Q: How much to keep anonymous pre-registration attribution state? A: 90 days since the last observed attribution touch.
- Q: Does hashed email for Google Ads Enhanced conversions include in FB-070? A: Support through DB setting, default disabled until owner/privacy approval.
- Q: Which Attribution Model to Use for Reporting and Conversion Payload by Default? A: Last-touch attribution is default; first-touch fields are retained for analysis.
- Q: What is `value` for `subscription_purchased`? A: The first amount actually paid from trusted billing records.

## UI, navigation and coordination

- **Pages affected**: User-facing Portal UI does not change. Tracking must work on anonymous/authentication routes `app.chatby.link`, especially `/Identity/Account/Register`, `/Identity/Account/Login` and post-registration/onboarding routes, without visual changes to these pages.
- **Shapes affected**: existing registration/login forms do not receive new visible fields; attribution query parameters should not be displayed to the user as form inputs.
- **Affected tables/lists**: No new Portal tables/lists is added. Reporting requirement is performed as an internal query/reporting dataset for the owner/operator, not as a new Portal page.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Not for the current scope. A variant of the new Portal analytics/report page is deliberately left outside the FB-070 area; if the owner later wants a UI report, a separate navigation/page pattern approval will be required.
- **Selected and agreed decision**: backend/application-side capture, persistence, server-side conversion dispatch and internal SQL/reporting query without a new user UI.
- **UILib reference examples**: checked by `UILib/register.html` to confirm that registration layout does not require new visible examplescontrol, `UILib/metrics.html` and `UILib/table_data_tables.html` as possible references for future UI-report; in FB-070 suitable UILib components are notUser-facing Portal UI does not change.
- **Component style**: The existing `_Layout`, `_Navigation`, `_TopNavbar`, INSPINIA/Bootstrap/Font Awesome styles do not change. Notification stack, confirmation dialog and tabs are not used in new user-facing flows.
- **Portal UI Conventions**: not applicable to user UI; if implementation adds diagnostic-only admin/internalscreen, it must be submitted to a separate owner-approved clarification before planning.

## User scenarios and verification

### User history 1 - Save attribution before registration (Priority: P1)

Anonymous visitor comes from the paid landing flow to `app.chatby.link` with attribution query parameters and completes the registration later; the application saves the first source and links it to the new account.

**Why is this a priority?**: Without reliable pre-registration attribution, subsequent conversion events cannot be associated with an advertising campaign.

**Independent verification**: open register/login/onboarding route with UTM/GCLID parameters, complete registration and verify that the new account has stored attribution snapshot with first/last seen data.

**Acceptance scenarios**:

1. **Dano.** An anonymous visitor opens `/Identity/Account/Register?utm_source=google&utm_campaign=test&gclid=abc`, ** when** the page loads to authentication, **then** the application saves the attribution state first-party method until registration is completed.
2. **Dano.** The visitor first came to `/Identity/Account/Login`, and then switched to registration without query string, ** when ** account is created successfully, ** then ** saved attribution is tied to the new user/account.
3. **Dano.** The visitor comes again with the new `utm_campaign`, ** when** the attribution state is updated, **then** the `first_seen_at` and `first_landing_url` retain the first-touch, and the `last_seen_at` and last-touch fields reflect the last observation.
4. **Dano.** Anonymous attribution state is created or updated, ** when** visitor returns within 90 days ofLast observed attribution touch, **then** saved state remains available for registration binding.

---

### User History 2 - Send registration conversion only after successful account creation (Priority: P1)

After successful registration, the application sends `account_registered` as a primary acquisition conversion using stored attribution and secure account settings.

**Why is this a priority?**: Google Ads can now be optimized for weak conversions; registration is the first real product outcome.

**Independent verification**: Register with attribution and check the internal conversion record, payload for configured integrations and deduplication event id `account_registered:{account_id}`.

**Acceptance scenarios**:

1. **Dano.** registration form validation failed, ** when** account is not created, ** then ** `account_registered` is not created or sent.
2. **Dano.** Identity user created, confirmation email successfully sent and registration flow received ** when** userredirects to the post-registration confirmation page, **then** creates exactly one `account_registered` event with `user_id`,`account_id`, `email_domain`, `registration_method`, attribution fields and `event_time`, without waiting for email confirmation.
3. **Dano.** Registration completion path is re-called or retried, ** when an event for this account already exists, ** then ** duplicate conversion is not sent.

---

### User Story 3 - Send first product activation (Priority: P1)

When a user first creates Chat Template, the app sends `first_chat_template_created` as a stronger product activation signal.

**Why is this a priority?**: Creating the first Chat Template proves that the registered user has started using the product, not just created an account.

**Independent verification**: Create the first and second Chat Template under a new linked account; check that the event is created only for the first successful template.

**Acceptance scenarios**:

1. **Dano.** attributed account does not yet have Chat Templates,** when** the user successfully saves the first template,**Then** `first_chat_template_created` is created with `user_id`, `account_id`, `chat_template_id`, `template_created_at` and account attribution fields.
2. **Dano.** create template blocked by quota/validation, ** when ** template is not saved, ** then ** activation event is not created.
3. **Dano.** account already has an activation event sent, ** when** the user creates another template, **then** duplicate activation conversion is not sent.

---

### User Story 4 - Send paid Subscription conversion value (Priority: P1)

When the first paid Subscription is successfully purchased or activated, the application sends `subscription_purchased` with real cash value.

**Why is this a priority?**: The purchase value is the best ROAS signal and should be different from registration/activation proxy values.

**Independent verification**: Process trusted billing confirmation for paid subscription/payment and verify that conversion event is created once with plan, period, currency and value.

**Acceptance scenarios**:

1. **Dano.** Stripe/normalized billing state confirms successful paid subscription activation, ** when** appropriateA local billing record becomes a trusted source of truth, **then** created by `subscription_purchased` with `user_id`, `account_id`,`subscription_id`, `plan_name`, `billing_period`, `currency`, `value` as actual first paid amount, `purchased_at` and attribution fields.
2. **Dano.** Checkout success redirect has occurred, but trusted billing confirmation has not yet been processed, ** when** the user returned to Portal, **then** `subscription_purchased` is not sent by redirect only.
3. **Dano.** the provider event is re-delivered, ** when ** local subscription purchase conversion has already been created, ** then ** duplicate purchase conversion is not sent.

---

### User Story 5 - Get internal acquisition of report/query (Priority: P2)

The product owner or operator receives an internal report/query answering questions on registration, activation, subscription, funnel rate and revenue by attribution dimensions.

**Why is this a priority?**: conversion events are not only for Google optimization, but also for manually checking the quality of paid traffic and discrepancies between Ads/GA4/internal data.

**Independent verification: Create test-related users/events across campaigns and verify internal query returnsdefault last-touch counts, funnel rates and revenues by `utm_campaign`, `gclid`, source and campaign, while first-touchdimensions remain available for analysis.

**Acceptance scenarios**:

1. **Dano.** Multiple accounts have different first-touch and last-touch `utm_campaign`, **When** default internal is executedreport/query returns registrations, first template creations and subscriptions by last-touch campaign andKeep first-touch dimensions available for secondary analysis.
2. **Dano.** accounts with registration but no activation or purchase, ** when** report computes funnel rates, ** then** conversion rate denominators/numerators are explicit and no division-by-zero/NaN appears.
3. **Dano.** paid purchase event has value and currency, ** when** report groups by ZZXPH0ZZ/campaign/source, **then** revenue aggregates use stored purchase value and do not infer value from proxy events.

### Border cases

- Visitor has no attribution parameters: registration and conversion events still work with empty/organic attribution state.
- Multiple attribution parameters are present across multiple visits: first-touch and last-touch data are preserved, and default reporting/conversion payload attribution uses last-touch fields.
- Query parameters exceed allowed length or contain unsafe characters: values are trimmed/rejected safely and never break registration/login routes.
- `first_landing_url` or `first_referrer` may contain sensitive query strings: stored/reportable values must be bounded and sanitized to avoid secrets, auth tokens or excessive PII.
- Cookie/pre-registration state is missing, expired, blocked or cleared: account still registers; attribution is empty/unknown and event dispatch still dedupes.
- Anonymous attribution state older than 90 days since `last_seen_at` is treated as expired and is not bound to a new account.
- Registration succeeds but external analytics integration is disabled/unconfigured/unavailable: internal conversion event is persisted and external dispatch failure is logged/retryable without failing registration.
- Confirmation email delivery fails and the Identity user is rolled back or registration form remains on the page: `account_registered` is not created.
- Email confirmation happens later through `/Identity/Account/ConfirmEmail`: it must not create a second `account_registered` conversion.
- User registers via email/password or Google OAuth: `registration_method` reflects the successful method and uses the same attribution binding rules.
- First Chat Template is created concurrently in two tabs: exactly one `first_chat_template_created` conversion is created for the account.
- Chat Template is archived/deleted after creation: historical first activation conversion remains valid.
- Checkout redirect success arrives before webhook/trusted billing event: purchase conversion waits for normalized paid state.
- Billing provider sends duplicate or out-of-order events: purchase conversion deduplication prevents double value.
- Subscription list price differs from actual paid amount because of coupon, tax, proration or provider adjustment: `subscription_purchased.value` uses the actual first paid amount from trusted billing records, not annualized value or list price.
- Events with missing attribution fields still have stable event IDs and safe empty labels.
- Diagnostic events like video view, landing CTA click, sign-in click or page engagement are not assigned meaningful conversion value in this feature.
- Hashed email for enhanced conversions remains disabled unless the DB-backed destination setting explicitly enables it after owner/privacy approval.

## Requirements

### Functional requirements

- **FR-001**: System MUST read and persist pre-registration attribution query parameters from any `app.chatby.link` route,including `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, `utm_term`, `gclid`, `gbraid`, `wbraid`, `fbclid`, ZZXPH10Z, and Z`landing_cta``landing_cta_location`.
- **FR-002: The system MUST store anonymous attribution state before authentication using a first-party, server-readable mechanism and preserve it through registration/login/onboarding redirects.
- **FR-002a**: Anonymous pre-registration attribution state MUST expire 90 days after the last observed attribution touch; expired state is not bound to newly registered accounts.
- **FR-003**: System MUST capture `first_landing_url`, `first_referrer`, `first_seen_at` and `last_seen_at` with bounded length and safe sanitization.
- **FR-003a**: SHOULD use last-touch attribution fields as the default attribution model for internal reports andexternal conversion payloads, while retaining first-touch fields for secondary analysis.
- **FR-004**: The system MUST save bind attribution to the newly created user/account after successful registration and account bootstrap.
- **FR-005**: For MVP account identity MUST map to the existing single-user account model: `account_id` equals the PortalIdentity user/account owner id unless planning introduces an owner-approved account entity.
- **FR-006**: The system MUST create internal conversion event `account_registered` only after Identity user creation successes,confirmation email is sent successfully and the registration flow is accepted; email confirmation is not required.Event params include `user_id`, `account_id`, `email_domain`, `registration_method`, saved attribution fields and `event_time`.
- **FR-007: SHOULD create internal conversion event `first_chat_template_created` only for the first successful Chat Templatecreation per account, with `user_id`, `account_id`, `chat_template_id`, `template_created_at` and attribution fields.
- **FR-008**: The system MUST create internal conversion event `subscription_purchased` only after trusted paid Subscription purchase/activation,with `user_id`, `account_id`, `subscription_id`, `plan_name`, `billing_period`, `currency`, `value`, `purchased_at` and attribution fields. `value`ZZMUST equal the actual first paid amount from trusted billing records, not plan list price, annualized value orEstimated LTV.
- **FR-009**: System MUST dedupe conversions with stable event IDs: `account_registered:{account_id}`, `first_chat_template_created:{account_id}:{chat_template_id}` and `subscription_purchased:{subscription_id}`.
- **FR-010: The system MUST persist every created conversion event in an internal analytics/audit table before or alongside external dispatch.
- **FR-011**: Support configured server-side dispatch to GA4 Measurement Protocol or server-side GTM andGoogle Ads conversions import/enhanced conversions where environment configuration is available; disabled/unconfigured integrations must notblock user flows.
- **FR-011a**: Google Ads enhanced conversions using normalized SHA-256 hashed email MAY be supported only behind a DB-backed destination setting that is disabled by default and enabled only after owner/privacy approval.
- **FR-011b**: External destination configuration MUST use explicit DB-backed settings: `AcquisitionTracking.GA4.Enabled`, `AcquisitionTracking.GA4.MeasurementId`, `AcquisitionTracking.GA4.ApiSecretReference`,`AcquisitionTracking.ServerSideGtm.Enabled`, `AcquisitionTracking.ServerSideGtm.EndpointUrl`, `AcquisitionTracking.ServerSideGtm.AuthSecretReference`, `AcquisitionTracking.GoogleAdsDataManager.Enabled`, `AcquisitionTracking.GoogleAdsDataManager.OperatingCustomerId`, `AcquisitionTracking.GoogleAdsDataManager.ConversionCustomerId`, `AcquisitionTracking.GoogleAdsDataManager.CredentialsSecretReference`, ZZXPH10Z, `AcquisitionTracking.GoogleAdsDataManager.FirstChatTemplateCreatedConversionAction`, `AcquisitionTracking.GoogleAdsDataManager.SubscriptionPurchasedConversionAction` and `AcquisitionTracking.GoogleAdsDataManager.EnhancedConversionsHashedEmailEnabled`.
- **FR-012**: Google Ads-facing configuration MUST allow `account_registered` to be used as primary acquisition conversion,`first_chat_template_created` as higher-value activation signal, and `subscription_purchased` with real monetary value for ROAS reporting.
- **FR-013**: System MUST store conversion value policy: `account_registered` default proxy value `1.00` in `USD`, `first_chat_template_created`default proxy value `5.00` in `USD` and actual first paid amount for `subscription_purchased`; proxy values are optimizationweights, not recognized revenue, and diagnostic engagement events must not receive meaningful conversion value inFB-070.
- **FR-014**: Internal report/query MUST answer registrations by last-touch `utm_campaign`, first Chat Template creations bylast-touch `utm_campaign`, subscriptions by last-touch `utm_campaign`, registration-to-template conversion rate,template-to-subscription conversion rate and revenue by last-touch ZZXPH3ZZ/campaign/source; first-touch dimensions must remainqueryable for secondary analysis.
- **FR-015: External dispatch failures MUST be retryable or explicitly marked failed without creating duplicate conversion value.
- **FR-016: Feature MUST avoid browser-owned conversion source of truth; server-side application events are authoritative for registration, activation and purchase.

### Authorization and security

- **AUTH-001**: Anonymous attribution capture must not grant authentication, authorization or account access; it only stores bounded attribution metadata.
- **AUTH-002**: Registration, login and OAuth flows continue to use standard ASP.NET Core Identity; custom password hashing or custom credential handling is not introduced.
- **AUTH-003**: State-changing registration/template/billing actions keep existing antiforgery/signature/owner-scope protections; conversion tracking must run after the business action is validated.
- **AUTH-004**: Conversion/reporting queries that expose account-level attribution are internal/operator-facing only and must not be visible to ordinary Portal users unless separately authorized.
- **AUTH-005**: Logs and external payloads must avoid full email addresses; `email_domain` is allowed. Raw email must never be sent to analytics/Ads, and normalized SHA-256 hashed email may be sent only when the DB-backed enhanced conversions setting is explicitly enabled after owner/privacy approval.
- **AUTH-006**: Stored attribution values must be length-limited and sanitized; cookies, auth tokens, passwords, raw payment details, Stripe secrets, full referrer query secrets and transcript content must not be stored in attribution/conversion records.
- **AUTH-007**: External analytics/Ads secrets and API credentials must be represented by DB-backed provider settings/secret references and safe environment placeholders, never hardcoded in production code or committed with real values.

### Data and models

- **Substances**: anonymous attribution state; account attribution snapshot linked to existing Identity user/account; internal conversion event with event name, event id, account/user identifiers, event timestamp, event payload summary, value/currency, dispatch status and attribution snapshot; internal reporting query/dataset.
- **Changes to ApplicationDbContext/EF Core models**: add runtime EF models/DbSet mappings for account attribution and conversionevents; optionally extend existing `UserProfile` only if planning proves a separate attribution table is insufficient. EFMigrations are prohibited.
- **Source of business data**: common MS SQL database via EF Core runtime access in `Portal`; registration uses ZZXPH1ZZ/ZZXPH2ZZ, activation uses `ChatTemplates.OwnerUserId`, purchase uses existing billing records (Z`BillingSubscriptions`, `BillingPayments`, provider event/checkout state).
- **Business settings/tariffs/limits**: conversion value defaults (`AcquisitionConversionTracking.ProxyCurrency = USD`, `AccountRegisteredProxyValue = 1.00`, `FirstChatTemplateCreatedProxyValue = 5.00`), external destination enablement, enhanced conversions hashed-email enablement, provider mode, conversion action identifiers, endpoint selection and secret references are business/provider settings in MS SQL, not YAML/JSON/static production config.
- **File configuration**: direct external dispatch uses safe environment placeholders only: `ConversionTracking__GA4__ApiSecret` for the GA4 Measurement Protocol secret, `ConversionTracking__ServerSideGtm__AuthHeaderValue` for optional server-side GTM auth and `ConversionTracking__Google__CredentialsJson` for Google/Data Manager credentials. No real secrets, conversion IDs, customer IDs or OAuth tokens are committed.

### Database and Database Project

- **Affected Database Project Objects**: expected additive objects such as `dbo.AccountAttributions` and `dbo.AcquisitionConversionEvents` or owner-approved equivalent names; optional reporting view/query object for acquisition funnel; possible `ProviderSettings`/`RuntimeSettings` seed rows for conversion integrations and value policy.
- **SQL security bindings**: SQL users/logins/server principals/role memberships are environment-specific and must not be added to `Database.sqlproj`, DACPAC or schema sync.
- **Expected schema diff**: additive tables/columns/indexes only: attribution fields, first/last seen timestamps, FK/reference to `AspNetUsers`, unique event id for conversions, indexes for event name/time/account and attribution dimensions (`utm_campaign`, `gclid`, source) needed by reporting.
- **Transfer/backfill/cleanup of data**: historical accounts and billing records before FB-070 do not get inferred attribution by default; optional one-time backfill is out of scope unless owner approves a separate data-quality task.
- **Risks of deleting/changing existing data**: no destructive changes expected. Main risks are accidental exposure of attribution identifiers, duplicate unique constraints during deployment, and schema sync touching existing Identity/billing/chat objects.
- **Remote target database for sync**: standard development/test/release MS SQL target selected by deployment owner for Portal Database project schema compare/sync; production sync requires normal owner confirmation/backup practice.
- **Checking plan after schema sync**: verify new attribution/conversion objects, constraints and indexes exist; verify `AspNetUsers`, `UserProfile`, `ChatTemplates`, `BillingSubscriptions`, `BillingPayments` remain intact; verify insert/select for attributed account and unique conversion event id; confirm SQL users/logins/security bindings are absent from sync.

## Observations and errors

- **Logated events**: attribution captured/updated, attribution bind succeeded/skipped, conversion created, duplicate conversion ignored, external dispatch queued/succeeded/failed, external configuration disabled/missing, report query data-quality exclusions. Logs should include event name, event id, safe account/user id, destination/status category and correlation id, without full email, cookies, secrets, raw payment data or raw referrer secrets.
- **Runtime service debug panel**: not used as a mandatory part of FB-070; operational visibility is via Serilog/internal conversion dispatch status.
- **User errors**: attribution/conversion tracking failures must not block register, login, template creation or trusted billing flows. User-facing errors are limited to the original business action errors.
- **Developer/operational errors**: invalid attribution value, cookie read failure, DB save failure, duplicate event collision, missing provider setting, GA4/GTM/Ads non-success response, timeout and serialization failure are logged with safe failure categories and retry/triage context.

## Criteria for success

### Measurable results

- **SC-001**: 100% tested register/login/onboarding routes preserve supported attribution parameters through successful registration when first-party state is available and not older than the 90-day anonymous attribution retention window.
- **SC-002**: 100% newly registered attributed accounts in tests have account-level attribution fields linked to the created user/account.
- **SC-003**: 100% successful account registrations create exactly one `account_registered` internal conversion event; failed registrations create none.
- **SC-004**: 100% tested accounts create at most one `first_chat_template_created` conversion, and only after a successful first Chat Template save.
- **SC-005**: 100% tested paid subscription purchases create exactly one `subscription_purchased` conversion with actual first paid amount and currency from trusted billing records.
- **SC-006**: Duplicate/retry scenarios for registration, template creation and billing provider events produce no duplicate external conversion value.
- **SC-007**: Internal report/query returns last-touch campaign-level counts, funnel rates and revenue aggregates for seeded test data, keeps first-touch dimensions queryable, and avoids NaN/Infinity, full email and secrets.
- **SC-008**: When external analytics/Ads destinations are disabled or unavailable, core user flows still complete and internal conversion records remain available for replay/diagnostics.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`; because Database project changes are expected, use Visual Studio MSBuild with SSDT for DB/full solution validation, for example `MSBuild.exe Portal.sln /restore:false`. `dotnet build Portal.sln` is not a full `.sqlproj` validation.
- **Backend checks**: add/update `Portal.Tests` for attribution capture parsing/sanitization, first/last touch semantics, registration binding for email/password and Google OAuth where feasible, `account_registered` dedupe, first Chat Template activation dedupe/concurrency, subscription purchase event from trusted billing state, disabled/unavailable external dispatch, value policy, hashed-email privacy gates for enhanced conversions and internal report/query calculations.
- **UI checks**: no visible Portal UI changes are expected. Add focused `Portal.UiTests` only for route-level/browser preservation if implementation uses browser-visible first-party state: register/login/onboarding routes with UTM/GCLID, registration completion, no visible hidden attribution fields leaking in UI, desktop/mobile no layout regression on register/login/onboarding pages. Tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
- **Pre-fix UI Verification for Bugfix**: It doesn't apply.
- **Post-fix UI Verification for Bugfix**: It doesn't apply.
- **Git branch/commit for bugfix**: It doesn't apply.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <FB070 filter>`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: if external destination secrets/config placeholders are introduced, verify ZZXPH0ZZ/project env examplesinclude safe placeholder names without real secrets; otherwise explicitly record "Not applicable" during implementation
- **Database checks**: verify Database project additions for attribution/conversion objects, unique event-id constraint, indexes for reporting dimensions, no EF migrations, no destructive schema compare operations, post-sync insert/select/report smoke and no environment-specific SQL users/logins/role memberships.
- **Feature Backlog closeout**: after successful implementation and verification update only item `FB-070` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` and include this change in final commit; if blocked, keep `[ ]` and report blocker.

## Assumptions

- Landing already forwards listed attribution parameters to `app.chatby.link`; FB-070 does not change `rent.chatby.link`.
- MVP account model is one Identity user as account owner; `account_id` maps to the Identity user/account owner id until a future team/account entity exists.
- First-party cookie is the preferred anonymous state mechanism because registration/conversion events are server-side; local storage alone is insufficient unless mirrored to the server before registration.
- `account_registered` should become the primary Google Ads acquisition conversion; `first_chat_template_created` starts as secondary/higher-value activation signal until volume supports primary/value-based bidding; `subscription_purchased` carries actual first paid amount from trusted billing records.
- Default proxy values are intentionally conservative starting weights: `1.00 USD` for registration and `5.00 USD` for first Chat Template activation. They are owner-managed settings and can be changed later without treating them as revenue.
- External GA4/GTM/Google Ads dispatch depends on owner-provided destination IDs/secrets and may be disabled per environment; internal conversion event persistence is mandatory regardless of external availability.
- Full email is not required for the requested event payload; `email_domain` is sufficient by default. Enhanced conversions can add normalized SHA-256 hashed email only when the DB-backed setting is explicitly enabled after owner/privacy approval.
