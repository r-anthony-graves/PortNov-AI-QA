# Attribution and conversion tracking

**Input data**: Design documents from `specs/FB-070-attribution-conversion-tracking/`
**Preconditions**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/attribution-capture-contract.md](contracts/attribution-capture-contract.md), [contracts/conversion-event-contract.md](contracts/conversion-event-contract.md), [contracts/external-dispatch-contract.md](contracts/external-dispatch-contract.md), [contracts/acquisition-report-contract.md](contracts/acquisition-report-contract.md), [quickstart.md](quickstart.md)

**Tests**: mandatory because the feature changes backend branching, validation/sanitization, Identity registration paths, EF dataaccess, Database schema, billing webhook behavior, external dispatch/retry and internal reporting. Major inspections are underway`Portal.Tests`; route-level Playwright coverage goes to `Portal.UiTests/FB-070-attribution-conversion-tracking.cs` only for real browser cookie/redirect behavior and must use `Portal.UiTests/UiBrowserLauncher.cs`.

**Observability**: required sanitized serilog coverage for attribution captured/expired/bound/skipped, conversion created/duplicate/persistence failure, externaldestination disabled/missing/succeeded/failed/retry exhausted and reporting data-quality exclusions. Logs and persistent response summaries should notcontain raw cookies, full email, raw referrer query secrets, credentials, payment method details or transcript content.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: You can run in parallel if the files are different and there is no dependency.
- **[Story]**: user story label (`US1`, `US2`, `US3`, `US4`, `US5`) is indicated only in user stories phases.
- Each task contains an exact path to the file or explicitly states that the files do not change.

## Phase 1: Setup (General Training)

**Appointment**: Confirm current feature context, real integration points, and no-UI scope before behavior changes.

- [X] T001 Check active feature context and plan pointer for `FB-070-attribution-conversion-tracking` in `.specify/feature.json`, `specs/FB-070-attribution-conversion-tracking/spec.md`, `specs/FB-070-attribution-conversion-tracking/plan.md` and `AGENTS.md` without changing files
- [X] T002 Identity registration/login entry points in `Portal/Areas/Identity/Pages/Account/Register.cshtml.cs`, `Portal/Areas/Identity/Pages/Account/Login.cshtml.cs` and `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml.cs` without changing files
- [X] T003 [P] Confirm first Chat Template creation path in `Portal/Services/Chats/ActiveChatQuotaService.cs`, `Portal/Services/Chats/IActiveChatQuotaService.cs`, `Portal/Controllers/ChatsController.cs` and `Portal/Models/Chats/ChatTemplateModels.cs` without changing files
- [X] T004 [P] Confirm trusted billing purchase path in `Portal/Services/Billing/StripeWebhookProcessor.cs`, `Portal/Models/Billing/BillingModels.cs` and `Portal.Tests/Billing/StripeWebhookSupportedEventsTests.cs` without changing files
- [X] T005 [P] Verify Database project and seed patterns in `Database/Database.sqlproj`, `Database/dbo/Tables/ProviderSettings.sql`, `Database/dbo/Tables/RuntimeSettings.sql`, `Database/dbo/PostDeployment/SeedSettings.sql` and `Database/Scripts/SeedProviderSettings.sql` without changing files
- [X] T006 [P] Confirm existing hosted service/dispatch patterns in `Portal/Services/Metrics/BusinessMetricsHostedService.cs`, `Portal/Services/EventNotifications/EventWebhookRetryHostedService.cs` and `Portal/Program.cs` without changing files
- [X] T007 [P] Confirm no-visible-UI scope and recorded references in `docs/Portal-UI-Conventions.md`, `UILib/register.html`, `UILib/metrics.html`, `UILib/table_data_tables.html`, `specs/FB-070-attribution-conversion-tracking/spec.md` and `specs/FB-070-attribution-conversion-tracking/plan.md` without changing files

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: add a common Database/EF/settings/outbox framework required by all conversion stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T008 [P] Create SQL table object `dbo.AccountAttributions` with attribution fields, Identity FK/reference, unique account index and reporting indexes in `Database/dbo/Tables/AccountAttributions.sql`
- [X] T009 [P] Create SQL table object `dbo.AcquisitionConversionEvents` with event id uniqueness, event-name checks, account/subscription dedupe indexes, attribution snapshot columns and reporting indexes in ZZXPH1Z
- [X] T010 Create SQL table object `dbo.AcquisitionConversionDispatchAttempts` with destination/status fields, retry pickup indexes and no-cascade FK to convert events in `Database/dbo/Tables/AcquisitionConversionDispatchAttempts.sql`
- [X] T011 Add `dbo/Tables/AccountAttributions.sql`, `dbo/Tables/AcquisitionConversionEvents.sql` and `dbo/Tables/AcquisitionConversionDispatchAttempts.sql` as Build Includes in `Database/Database.sqlproj` without SQL users/logins/server principals/role memberships
- [X] T012 Add DB-backed settings seeds for `AcquisitionConversionTracking` defaults (Z`AnonymousAttributionRetentionDays = 90`, `ProxyCurrency = USD`, `AccountRegisteredProxyValue = 1.00`, `FirstChatTemplateCreatedProxyValue = 5.00`) anddisabled-by-default `AcquisitionTracking.*` destinations in `Database/Scripts/SeedProviderSettings.sql` without overwriting existing active owner-managed values
- [X] T013 Add schema/sqlproj/seed tests for FB-070 tables, indexes, constraints, `ProviderSettings` defaults and no security bindings in `Portal.Tests/Acquisition/FB070_AcquisitionSchemaTests.cs`
- [X] T014 [P] Create EF entities/value objects/enums for `AccountAttribution`, `AcquisitionConversionEvent`, `AcquisitionConversionDispatchAttempt`, `AttributionFields` and anonymous cookie state in `Portal/Models/Acquisition/AcquisitionModels.cs`
- [X] T015 Sync `DbSet<AccountAttribution>`, `DbSet<AcquisitionConversionEvent>`, `DbSet<AcquisitionConversionDispatchAttempt>` and fluent mapping with Database schema in `Portal/Data/ApplicationDbContext.cs`
- [X] T016 [P] Create acquisition constants and log event names for allowlisted query keys, cookie name, event names, destinations, statuses and safe log ids in `Portal/Services/Acquisition/AttributionConstants.cs` and `Portal/Services/Acquisition/AcquisitionLogEvents.cs`
- [X] T017 [P] Create acquisition service interfaces/request/result contracts for capture, binding, conversion recording, dispatch and settings in `Portal/Services/Acquisition/AcquisitionContracts.cs`
- [X] T018 DB-backed destination/value/retention settings reader with secret-reference resolution in `Portal/Services/Acquisition/AcquisitionConversionSettingsReader.cs`
- [X] T019 Implement proxy/paid conversion value policy, currency normalization and minor-unit conversion helper in `Portal/Services/Acquisition/AcquisitionConversionValuePolicy.cs`,using default proxy weights `account_registered = 1.00 USD` and `first_chat_template_created = 5.00 USD` only when DB settings are absent
- [X] T020 [P] Add reusable FB070 test helpers/fakes for clock, Data Protection, HttpContext, settings, recorder and destination clients in `Portal.Tests/Acquisition/FB070_AcquisitionTestDoubles.cs`
- [X] T021 Update `Portal/.env.example` with safe placeholders `ConversionTracking__GA4__ApiSecret`, `ConversionTracking__ServerSideGtm__AuthHeaderValue` and `ConversionTracking__Google__CredentialsJson` without real secrets
- [X] T022 [P] Create route-level Playwright test file skeleton using `Portal.UiTests/UiBrowserLauncher.cs` in `Portal.UiTests/FB-070-attribution-conversion-tracking.cs`

**Checkpoint**: schema/EF/settings/contracts/test foundation is ready, user stories can be implemented.

---

## Phase 3: User History 1 - Save Attribution Before Registration (Priority: P1)

**Purpose**: An anonymous visitor with paid attribution parameters stores first/last-touch state via server-readable first-party cookie and receives an account-level attribution snapshot after successful registration.

**Independent verification**: open register/login route with UTM/GCLID, complete registration and check `AccountAttributions` row with first-touch preserved, last-touch updated and 90-day retention respected.

### Tests / Verification for User History 1

- [X] T023 [P] [US1] Add backend tests for allowlisted query parsing, ignored unknown params, bounded value sanitization and sensitive URL/referrer scrubbing in `Portal.Tests/Acquisition/FB070_AttributionCaptureTests.cs`
- [X] T024 [P] [US1] Add backend tests for protected cookie creation, tamper handling, first-touch preservation, last-touch update and 90-day expiration in `Portal.Tests/Acquisition/FB070_AnonymousAttributionStateTests.cs`
- [X] T025 [P] [US1] Add backend tests for email/password and external-login account attribution binding with empty/missing/expired state in `Portal.Tests/Acquisition/FB070_AccountAttributionBindingTests.cs`
- [X] T026 [ZUS1] Add route-level Playwright scenario for `/Identity/Account/Register`, `/Identity/Account/Login` and post-registration/onboarding route UTM/GCLID preservation, no visible attribution fields and no register/login/onboarding layout regression in `Portal.UiTests/FB-070-attribution-conversion-tracking.cs`

### Implementation of user history 1

- [X] T027 [P] [US1] Implement anonymous attribution state serializer/protector and first/last-touch update helpers in `Portal/Services/Acquisition/AttributionCaptureService.cs`
- [X] T028 [US1] Implement allowlist query capture, landing/referrer sanitization, cookie write/delete and expiry handling in `Portal/Services/Acquisition/AttributionCaptureService.cs`
- [X] T029 [US1] ASP.NET Core middleware wrapper that invokes capture only for relevant Portal routes and skips static assets in `Portal/Middleware/AttributionCaptureMiddleware.cs`
- [X] T030 [US1] Register `AttributionCaptureMiddleware` after `UseRouting()` and before authentication in `Portal/Program.cs`
- [X] T031 [US1] Implement account attribution binding from current anonymous state to `dbo.AccountAttributions` in `Portal/Services/Acquisition/AccountAttributionService.cs`
- [X] T032 [US1] Inject and call account attribution binding after successful confirmation email send/onboarding enrollment and before `ConfirmRegister` redirect in `Portal/Areas/Identity/Pages/Account/Register.cshtml.cs`
- [X] T033 [US1] Inject and call account attribution binding only for newly created external-login users in `Portal/Areas/Identity/Pages/Account/Login.cshtml.cs`
- [X] T034 Verify no attribution binding or conversion event is added to `/ConfirmEmail` path in `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml.cs` without changing files unless tests reveal an existing duplicate source
- [X] T035 [US1] Add sanitized Serilog events for attribution captured, updated, expired, invalid cookie, bind succeeded and bind skipped in `Portal/Services/Acquisition/AttributionCaptureService.cs`, `Portal/Services/Acquisition/AccountAttributionService.cs` and `Portal/Services/Acquisition/AcquisitionLogEvents.cs`

**Checkpoint: US1 operates independently: anonymous attribution survives browser redirects and binds to the new account without visible UI changes.

---

## Phase 4: User History 2 - Send registration conversion after successful account creation (Priority: P1)

**Purpose**: `account_registered` is created exactly once after the accepted Identity registration flow, uses safe registration payload and is persisted before external dispatch.

**Independent verification**: successful registration creates one `account_registered:{account_id}` event with attribution and `email_domain`; failed validation/email delivery and later email confirmation create none.

### Tests / Verification for User History 2

- [X] T036 [P] [US2] Add backend tests for email/password successful registration conversion, validation failure, confirmation email failure rollback and no `/ConfirmEmail` duplicate in `Portal.Tests/Auth/FB070_RegisterConversionTests.cs`
- [X] T037 [P] [US2] Add backend tests for new Google OAuth user registration conversion and existing external-login sign-in no duplicate in `Portal.Tests/Auth/FB070_ExternalLoginConversionTests.cs`
- [X] T038 [P] [US2] Add recorder tests for `account_registered` event id, email domain extraction, payload sanitization, proxy value/currency and unique duplicate handling in `Portal.Tests/Acquisition/FB070_ConversionRecorderTests.cs`
- [X] T039 [P] [US2] Add dispatch tests for disabled destinations, enabled attempt creation, retryable/permanent failures, responsesanitization, enhanced-conversions hashed-email privacy gate (disabled omits raw/normalized/hash email; enabled sends only)normalized SHA-256 hash) and no user-flow blocking in `Portal.Tests/Acquisition/FB070_ConversionDispatchTests.cs`

### Implementation of user history 2

- [X] T040 [P] [US2] Implement common conversion persistence, payload snapshot, stable event id generation and duplicate suppression in `Portal/Services/Acquisition/AcquisitionConversionRecorder.cs`
- [X] T041 [P] [US2] Implement destination attempt scheduling, retry pickup, backoff, status updates and payload hashing in `Portal/Services/Acquisition/AcquisitionConversionDispatcher.cs`
- [X] T042 [P] [US2] Implement in-process bounded hosted retry service for pending conversion attempts in `Portal/Services/Acquisition/AcquisitionConversionHostedService.cs`
- [X] T043 [P] [US2] Create destination abstraction and normalized destination result types in `Portal/Services/Acquisition/AcquisitionConversionDestination.cs`
- [X] T044 [P] [US2] Implement GA4 Measurement Protocol client with `HttpClient`, configured measurement id/api secret and sanitized payload mapping in `Portal/Services/Acquisition/GoogleAnalyticsMeasurementProtocolClient.cs`
- [X] T045 [P] [US2] Implement server-side GTM client with configured endpoint, optional auth secret and sanitized common envelope in `Portal/Services/Acquisition/ServerSideGtmConversionClient.cs`
- [X] T046 [P] [US2] Implement Google Ads Data Manager conversion client HTTP integration behind disabled-by-default settings, including configured customer context, conversion action mapping, click identifier mapping, destination validation, sanitized response summaries and enhanced-conversion privacy gate in `Portal/Services/Acquisition/GoogleAdsDataManagerConversionClient.cs`
- [X] T047 [US2] Register acquisition recorder, dispatcher, hosted service, settings reader, value policy and destination clients in `Portal/Program.cs`
- [X] T048 [US2] Call `RecordAccountRegisteredAsync` after account attribution binding succeeds or safely skips in `Portal/Areas/Identity/Pages/Account/Register.cshtml.cs`
- [X] T049 [US2] Call `RecordAccountRegisteredAsync` for newly created external-login users only in `Portal/Areas/Identity/Pages/Account/Login.cshtml.cs`
- [X] T050 [US2] Ensure conversion persistence/dispatch exceptions are caught, logged and do not change registration redirects or Identity success/failure behavior in `Portal/Areas/Identity/Pages/Account/Register.cshtml.cs` and `Portal/Areas/Identity/Pages/Account/Login.cshtml.cs`
- [X] T051 [US2] Add sanitized Serilog events for conversion created, duplicate ignored, persistence failed, dispatch queued, destination disabled and destination failed in `Portal/Services/Acquisition/AcquisitionConversionRecorder.cs`, `Portal/Services/Acquisition/AcquisitionConversionDispatcher.cs` and `Portal/Services/Acquisition/AcquisitionLogEvents.cs`

**Checkpoint: US2 operates independently: successful account creation records a durable registration conversion and failed/duplicate paths do not produce conversion value.

---

## Phase 5: User Story 3 - Send first product activation (Priority: P1)

**Purpose**: first successful Chat Template creation records exactly one `first_chat_template_created` conversion per account, including the `Guid` template id and account attribution snapshot.

**Independent verification**: attributed account creates first and second Chat Template; first creates one activation event, second and quota/validation blocked attempts create none.

### Tests / Verification for User History 3

- [X] T052 [P] [US3] Add backend tests for first template conversion, second template duplicate suppression, quota blocked create and payload attribution fields in `Portal.Tests/Chats/FB070_FirstChatTemplateConversionTests.cs`
- [X] T053 [P] [US3] Backend concurrency test proving two simultaneous first-template creates produce at most one account-level activation event in ZZXPH0Z

### Implementation of user history 3

- [X] T054 [US3] Inject `IAcquisitionConversionRecorder` into `ActiveChatQuotaService` while preserving existing constructor/test setup patterns in `Portal/Services/Chats/ActiveChatQuotaService.cs`
- [X] T055 [US3] Detect whether the saved `ChatTemplate` is the first active template for the account inside the existing serializable create flow in `Portal/Services/Chats/ActiveChatQuotaService.cs`
- [X] T056 [US3] Record `first_chat_template_created:{account_id}:{chat_template_id}` after successful save/commit using existing `ChatTemplate.Id` `Guid` and attribution snapshot in `Portal/Services/Chats/ActiveChatQuotaService.cs`
- [X] T057 [US3] Handle recorder duplicate/persistence failures without blocking the allowed create result in `Portal/Services/Chats/ActiveChatQuotaService.cs`
- [X] T058 [US3] Update existing active chat quota tests for fake/no-op acquisition recorder dependency and no regression in `Portal.Tests/Chats/FB022_ActiveChatQuotaServiceTests.cs`

**Checkpoint: US3 operates independently: first product activation is recorded once per account and template creation behavior remains unchanged for users.

---

## Phase 6: User History 4 - Send paid Subscription conversion value (Priority: P1)

**Purpose**: trusted paid subscription/payment state records exactly one `subscription_purchased` conversion with actual first paid amount and currency.

**Independent verification**: process trusted `invoice.paid`/succeeded payment; verify one event with plan, period, currency and actual paid value; duplicate/out-of-order provider events do not double count.

### Tests / Verification for User History 4

- [X] T059 [P] [US4] Add backend tests for `invoice.paid` successfully paying creating `subscription_purchased` with subscription id, plan, billing period, attribution, currency and value in `Portal.Tests/Billing/FB070_SubscriptionPurchaseConversionTests.cs`
- [X] T060 [P] [US4] Add backend tests for duplicate provider event, out-of-order billing state, payment failure and checkout success redirect not creating purchase conversion in `Portal.Tests/Billing/FB070_SubscriptionPurchaseDedupeTests.cs`
- [X] T061 [P] [US4] Add backend tests for actual paid amount minor-unit conversion, coupon/proration adjusted amount and no plan-list-price fallback in `Portal.Tests/Billing/FB070_SubscriptionPurchaseValueTests.cs`

### Implementation of user history 4

- [X] T062 [US4] Inject `IAcquisitionConversionRecorder` and value policy dependencies into `StripeWebhookProcessor` while preserving existing billing constructor/test patterns in `Portal/Services/Billing/StripeWebhookProcessor.cs`
- [X] T063 [US4] Build trusted purchase conversion input from succeeded `BillingPayment`, linked `BillingSubscription`, plan/price metadata and user/account id after normalized `invoice.paid` processing in `Portal/Services/Billing/StripeWebhookProcessor.cs`
- [X] T064 [US4] Record `subscription_purchased:{subscription_id}` only after local billing records are saved/committed and never from checkout redirect-only paths in `Portal/Services/Billing/StripeWebhookProcessor.cs`
- [X] T065 [US4] Handle duplicate/persistence failures without changing Stripe webhook idempotency or HTTP result semantics in `Portal/Services/Billing/StripeWebhookProcessor.cs`
- [X] T066 [US4] Update billing test helpers for fake/no-op acquisition recorder dependency and trusted payment fixtures in `Portal.Tests/Billing/BillingTestData.cs`

**Checkpoint: US4 operates independently: paid conversion value comes only from trusted billing records and duplicate provider events do not create duplicate revenue.

---

## Phase 7: User Story 5 - Get internal acquisition report/query (Priority: P2)

**Purpose**: owner/operator can run an internal SQL/reporting dataset for registrations, activation, subscriptions, funnel rates and revenue by default last-touch dimensions while first-touch remains queryable.

**Independent verification**: seeded conversion data across campaigns returns last-touch counts/rates/revenue, first-touch dimensions and deterministic zero-denominator behavior without raw PII/secrets.

### Tests / Verification for User History 5

- [X] T067 [P] [US5] Add report/query tests for last-touch campaign/source/gclid grouping, first-touch selectable fields, revenue only from purchase events and zero-denominator rates in `Portal.Tests/Acquisition/FB070_AcquisitionReportTests.cs`
- [X] T068 [P] [US5] Add SQL object/sqlproj tests for report view include and no raw email/cookie/secret columns in `Portal.Tests/Acquisition/FB070_AcquisitionReportSchemaTests.cs`

### Implementation of user history 5

- [X] T069 [US5] Create `Database/dbo/Views` folder if missing and add `dbo.AcquisitionConversionFunnelByAttribution` SQL view/query object in `Database/dbo/Views/AcquisitionConversionFunnelByAttribution.sql`
- [X] T070 [US5] Add `dbo\Views\` folder and `dbo\Views\AcquisitionConversionFunnelByAttribution.sql` Build Include to `Database/Database.sqlproj` without security bindings
- [X] T071 [US5] Ensure `AcquisitionConversionFunnelByAttribution` excludes proxy values from revenue, groups missing attribution as unknown/null and avoids divide-by-zero/NaN in `Database/dbo/Views/AcquisitionConversionFunnelByAttribution.sql`
- [X] T072 [US5] Add report smoke-query notes and expected dimensions/measures to `specs/FB-070-attribution-conversion-tracking/quickstart.md`
- [X] T073 [US5] Add sanitized Serilog/reporting data-quality exclusion checks or documented no-runtime-logging rationale in `Portal.Tests/Acquisition/FB070_AcquisitionReportTests.cs`

**Checkpoint: US5 operates independently after P1 events exist: internal report/query answers acquisition funnel questions without a new Portal UI.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: security/observability/schema validation and backlog closeout.

- [X] T074 [P] Check the absence of direct Playwright browser launch outside `Portal.UiTests/UiBrowserLauncher.cs` using `rg "Chromium.LaunchAsync" Portal.UiTests` without changing files
- [X] T075 [P] Check no visible UI/navigation changes and no copied UILib demo dependencies in `Portal/Views/Shared/_Layout.cshtml`, `Portal/Views/Shared/_Navigation.cshtml`, `Portal/Views/Shared/_TopNavbar.cshtml`, `Portal/Areas/Identity/Pages/Account/Register.cshtml` and `Portal/Areas/Identity/Pages/Account/Login.cshtml` without changing files
- [X] T076 [P] Check the absence of raw cookies, full emails, raw referrer query secrets, provider credentials, raw paymentdetails and transcript content in new acquisition logs/payload summaries by reviewing `Portal/Services/Acquisition/*.cs`, `Portal/Areas/Identity/Pages/Account/Register.cshtml.cs`, `Portal/Areas/Identity/Pages/Account/Login.cshtml.cs`,`Portal/Services/Chats/ActiveChatQuotaService.cs` and `Portal/Services/Billing/StripeWebhookProcessor.cs` without changing files
- [X] T077 [P] Check `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example` and `Util/.env.portal.example` contain only needed FB-070 placeholders and no real analytics/AdsZ credentials or conversion ids without changing files
- [X] T078 Perform focused backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB070` and record result in `specs/FB-070-attribution-conversion-tracking/quickstart.md`
- [X] T079 App-only build `dotnet build Portal/Portal.csproj --no-restore` and record result in `specs/FB-070-attribution-conversion-tracking/quickstart.md`
- [X] T080 Run Database/full-solution validation through Visual Studio MSBuild with SSDT `MSBuild.exe Portal.sln /restore:false`; record that `dotnet build Portal.sln` is not a valid `.sqlproj` check in `specs/FB-070-attribution-conversion-tracking/quickstart.md`
- [X] T081 Check Database schema compare/sync plan for remote target DB, additive-only objects, expected indexes/constraints, no data lossand no SQL users/logins/server principals/role memberships in `Database/Database.sqlproj`, `Database/dbo/Tables/AccountAttributions.sql`, `Database/dbo/Tables/AcquisitionConversionEvents.sql`, `Database/dbo/Tables/AcquisitionConversionDispatchAttempts.sql` and `Database/dbo/Views/AcquisitionConversionFunnelByAttribution.sql`
- [X] T082 Check readiness `http://localhost:64921/Chats`; if needed start `docker compose -f Util/docker-compose.yml up --build -d` and record whether compose was started in `specs/FB-070-attribution-conversion-tracking/quickstart.md`
- [X] T083 Run route-level UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB070` and record result in `specs/FB-070-attribution-conversion-tracking/quickstart.md`
- [X] T084 If compose stack was started only for FB-070 UI tests, stop it with `docker compose -f Util/docker-compose.yml down` and record cleanup in `specs/FB-070-attribution-conversion-tracking/quickstart.md`
- [X] T085 Run manual smoke scenario from `specs/FB-070-attribution-conversion-tracking/quickstart.md` for UTM registration, first template, second template no-duplicate, trusted billing conversion, disabled destinations and internal report/query; record result in `specs/FB-070-attribution-conversion-tracking/quickstart.md`
- [X] T086 After successful checks update exactly `FB-070` from `[ ]` to `[x]` in `docs/Feature-Backlog.md`; if blocked, leave `[ ]` and record blocker in `specs/FB-070-attribution-conversion-tracking/quickstart.md`
- [X] T087 Final check git diff/status includes only FB-070-related files in `.specify/feature.json`, `AGENTS.md`, `docs/Feature-Backlog.md`, `specs/FB-070-attribution-conversion-tracking/`, `Database/`, `Portal/`, `Portal.Tests/` and ZZXPH7Z without changing files

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: depends on Phase 1 and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundation; provides anonymous attribution capture and account binding.
- **US2 (Phase 4)**: depends on Foundation and should follow US1 for attributed payloads; records durable `account_registered`.
- **US3 (Phase 5)**: depends on Foundation and recorder from US2; can be developed after recorder exists.
- **US4 (Phase 6)**: depends on Foundation and recorder from US2; can be developed in parallel with US3 after recorder exists.
- **US5 (Phase 7)**: depends on event schema from Foundation and benefits from P1 event types being implemented; can be delivered after P1 conversion events.
- **Final Phase**: after selected user story scope and before final commit/closeout.

## Parallel opportunities

### Phase 1

```text
T002 Identity route review
T003 Chat Template creation review
T004 Billing webhook review
T005 Database/seed review
T006 hosted service review
T007 no-UI reference review
```

### Foundation

```text
T008 AccountAttributions SQL
T009 AcquisitionConversionEvents SQL
T010 AcquisitionConversionDispatchAttempts SQL
T013 schema/sqlproj tests
T014 EF acquisition models
T016 constants/log events
T017 service contracts
T018 settings reader
T019 value policy
T020 test doubles
T022 UI test skeleton
```

### US1

```text
T023 [US1] capture parsing tests
T024 [US1] anonymous state/cookie tests
T025 [US1] account binding tests
T027 [US1] serializer/protector implementation
```

### US2

```text
T036 [US2] email/password registration conversion tests
T037 [US2] external login conversion tests
T038 [US2] recorder tests
T039 [US2] dispatch tests
T040 [US2] recorder implementation
T041 [US2] dispatcher implementation
T042 [US2] hosted service
T043 [US2] destination abstraction
T044 [US2] GA4 client
T045 [US2] server-side GTM client
T046 [US2] Google Ads Data Manager client
```

### US3 and US4 after recorder exists

```text
T052 [US3] first template tests
T053 [US3] first template concurrency tests
T059 [US4] purchase conversion tests
T060 [US4] purchase dedupe tests
T061 [US4] paid amount value tests
```

### US5

```text
T067 [US5] report/query tests
T068 [US5] report schema tests
```

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. US1 and US2 together as the registration conversion MVP.
4. Verify registration attribution and conversion independently before activation/purchase.

### Incremental delivery

1. Database/EF/settings/outbox compile and tests can run.
2. US1: attribution capture and account binding.
3. US2: durable registration conversion and disabled-by-default dispatch path.
4. US3: first Chat Template activation conversion.
5. US4: trusted paid subscription conversion value.
6. US5: internal acquisition report/query.
7. Final checks, schema sync validation and backlog closeout.

## Independent Test Criteria

- **US1**: register/login routes with UTM/GCLID preserve first-party attribution state through registration, bind it to `AccountAttributions`, preserve first-touch, update last-touch and expire after 90 days.
- **US2**: successful email/password or new OAuth registration creates exactly one `account_registered:{account_id}` event; validation failure, confirmation email failure and later email confirmation create none.
- **US3**: first successful Chat Template creation creates one `first_chat_template_created` event with `Guid` template id; second/concurrent/blocked attempts create no duplicate activation value.
- **US4**: trusted paid billing state creates one `subscription_purchased:{subscription_id}` event using actual paid amount/currency; checkout redirect-only and duplicate/out-of-order provider events create none.
- **US5**: internal report/query returns last-touch registrations/activations/subscriptions/rates/revenue, exposes first-touch dimensions and never emits NaN/Infinity or raw PII/secrets.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add SQL Server users/logins/server principals/role memberships to `Database.sqlproj` Build/DACPAC/schema sync.
- Do not change `rent.chatby.link`, `ChatWebApp`, pricing/checkout UX or Portal navigation/dashboard in FB-070.
- Do not add browser pixel/source-of-truth, external queue, microservice, new frontend framework, icon pack or frontend build pipeline.
- `account_id` equals existing Identity owner user id for MVP.
- `ChatTemplate.Id` is `Guid`; tasks and schema must not model it as `int`.
- Raw email is never sent or logged; enhanced conversions may use normalized SHA-256 hash only when DB setting is explicitly enabled after owner/privacy approval.
- External destination failures must not block registration, template creation or trusted billing webhook processing.
- `dotnet build Portal.sln` is not sufficient for `.sqlproj`; use Visual Studio MSBuild with SSDT for full solution/Database validation.
