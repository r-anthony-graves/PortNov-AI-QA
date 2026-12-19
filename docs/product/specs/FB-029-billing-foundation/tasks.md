# Tasks: Billing Foundation and Payment Provider

**Input data**: Design documents from `specs/FB-029-billing-foundation/`
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`

**Tests**: FB-029 requires focused backend tests in `Portal.Tests/Billing/`. There are no new UI-flow, so feature-specific Playwright tests are not required; UI smoke is only performed if the implementation affects startup/routing..

**Key boundaries**: Concrete Stripe billing module with DB-backed feature flags/provider settings. Generic payment gateway abstraction is not introduced. FB-029 does not create or modify `UserPlanAssignments`.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`, `US4`).
- The description specifies the exact path to the file or explicitly states that the task does not change files.

---

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Prepare a minimum Stripe Foundation infrastructure without changing runtime behavior.

- [X] T001 Check that the current branch is `FB-029-billing-foundation` and `.specify/feature.json` points to `specs/FB-029-billing-foundation`; the task does not change files
- [X] T002 Verify that `specs/FB-029-billing-foundation/spec.md` and `specs/FB-029-billing-foundation/plan.md` record no UI/navigation changes and no generic payment gateway abstraction; task does not change files
- [X] T003 Add official Stripe.NET SDK dependency to `Portal/Portal.csproj`
- [X] T004 Add secure placeholders `Billing__Stripe__SecretKey` and `Billing__Stripe__WebhookSecret` to `.env.example`
- [X] T005 Add secure placeholders `Billing__Stripe__SecretKey` and `Billing__Stripe__WebhookSecret` to `Portal/.env.example`

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: Create a schema/model/service framework without which user stories cannot be implemented independently.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T006 [P] Create a table of billing customers with `ProviderKey`, `ProviderMode`, FK to `AspNetUsers` and unique constraint by provider customer id in `Database/dbo/Tables/BillingCustomers.sql`
- [X] T007 [P] Create a billing subscriptions table with normalized statuses, `ProviderMode`, period fields, rowversion and FK to customer/user/plan in `Database/dbo/Tables/BillingSubscriptions.sql`
- [X] T008 [P] Create a billing payments table with invoice/payment intent ids, amount minor units, currency and status constraints in `Database/dbo/Tables/BillingPayments.sql`
- [X] T009 [P] Create a billing provider event table for idempotency/audit with sanitized metadata and processing statuses in `Database/dbo/Tables/BillingProviderEvents.sql`
- [X] T010 [P] Create a plan-to-provider price mapping table with `ProviderMode` and active unique mapping in `Database/dbo/Tables/PlanBillingPrices.sql`
- [X] T011 Add new billing table includes in `Database/Database.sqlproj`
- [X] T012 Add seed rows for `StripeBilling` flags, `TestMode`, secret references and safe defaults in `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T013 Create EF/runtime billing entities, enums and normalized status types in `Portal/Models/Billing/BillingModels.cs`
- [X] T014 Synchronize `DbSet`, relationships, indexes, check/unique constraints and rowversion mapping in `Portal/Data/ApplicationDbContext.cs`
- [X] T015 Create internal billing DTO/service contracts without generic gateway abstraction
- [X] T016 Create stable serilog event names and failure category constants
- [X] T017 Register billing services and Stripe module dependencies in `Portal/Program.cs`

**Checkpoint: database project, EF model and DI foundation are ready; user stories can be implemented.

---

## Phase 3: User History 1 - Normalized Billing State Portal (Priority: P1)

**Purpose**: store and read normalized customer/subscription/payment state with ZZXPH0ZZ/ZZXPH1ZZ without smearing Stripe-specific details on the application.

**Independent verification**: create a test user, billing customer/subscription/payment records for `StripeBilling`, read the normalized state and confirm no changes to `UserPlanAssignments`.

### Tests / Verification for User History 1

- [X] T018 [P] [US1] Add tests for EF mappings, relationships and uniqueness with `ProviderMode` in `Portal.Tests/Billing/BillingDataModelTests.cs`
- [X] T019 [P] [US1] Add tests for normalized Stripe subscription/payment status mapping to `Portal.Tests/Billing/BillingStatusMappingTests.cs`
- [X] T020 [P] [US1] Add tests confirming that billing status read/update flows do not create or modify `UserPlanAssignments`, to `Portal.Tests/Billing/BillingUserPlanAssignmentBoundaryTests.cs`
- [X] T021 [P] [US1] Add tests for reading plan price mappings from the database and missing mapping configuration error in `Portal.Tests/Billing/PlanBillingPriceReaderTests.cs`

### Implementation of user history 1

- [X] T022 Implement normalized Stripe-to-Portal status mapping in ZZXPH0Z
- [X] T023 [US1] Implement read-only normalized account state reader in `Portal/Services/Billing/BillingStatusReader.cs`
- [X] T024 [US1] Implement DB-backed plan price mapping reader without hardcoded Stripe price ids
- [X] T025 [US1] Integrate reader DTOs and safe configuration/data errors with contracts from `Portal/Services/Billing/BillingContracts.cs`

**Checkpoint**: US1 is tested separately through `Portal.Tests/Billing/*Status*` and `*PlanBillingPrice*` tests.

---

## Phase 4: User History 2 - Concrete Stripe module with feature flags (Priority: P1)

**Purpose**: Validate Stripe provider settings/feature flags and secret references as a concrete module, without the universal gateway layer.

**Independent verification**: Turn on/off `StripeBilling` flags in the test configuration and check that the validator returns the safe readiness/failure result without logging secret values.

### Tests / Verification for User History 2

- [X] T026 [P] [US2] Add tests for `Enabled`, `WebhooksEnabled`, `CheckoutEnabled`, `CustomerPortalEnabled`, `TestMode` behavior in `Portal.Tests/Billing/StripeBillingConfigurationTests.cs`
- [X] T027 [P] [US2] Add tests for secret reference resolution and missing env variable failures in `Portal.Tests/Billing/StripeBillingSecretResolutionTests.cs`
- [X] T028 [P] [US2] Add tests for `TestMode` -> `ProviderMode` separation in `Portal.Tests/Billing/StripeBillingProviderModeTests.cs`

### Implementation of user history 2

- [X] T029 [US2] Implement Stripe module configuration model/result in `Portal/Services/Billing/StripeBillingConfiguration.cs`
- [X] T030 [US2] Implement ProviderSettings reader for `ProviderKey = StripeBilling` in `Portal/Services/Billing/StripeBillingSettingsReader.cs`
- [X] T031 [US2] Stripe feature flag and secret-reference validation in ZZXPH0Z
- [X] T032 [US2] Update DI registration for configuration validator/settings reader in `Portal/Program.cs`

**Checkpoint: US2 is validated separately through Stripe configuration tests without webhook endpoint.

---

## Phase 5: User History 3 - Secure handling of webhook events (Priority: P1)

**Purpose**: accept Stripe webhooks securely, validate signature, provide idempotency, and update only normalized billing records.

**Independent verification**: send a valid, invalid and duplicate test payload; a valid event changes the billing state once; an invalid signature does not create a trusted provider event.

### Tests / Verification for User History 3

- [X] T033 [P] [US3] Add tests for valid/invalid Stripe signature handling in `Portal.Tests/Billing/StripeWebhookSignatureTests.cs`
- [X] T034 [P] [US3] Add tests for supported events `checkout.session.completed`, `customer.subscription.created`, `customer.subscription.updated`, `customer.subscription.deleted`, `invoice.paid`, `invoice.payment_failed` in `Portal.Tests/Billing/StripeWebhookSupportedEventsTests.cs`
- [X] T035 [P] [US3] Add tests for duplicate `(ProviderKey, ProviderMode, ProviderEventId)` idempotency to `Portal.Tests/Billing/StripeWebhookIdempotencyTests.cs`
- [X] T036 [P] [US3] Add tests for disabled/misconfigured webhook module, malformed payload and DB failure response policy to `Portal.Tests/Billing/StripeWebhookFailureTests.cs`

### Implementation of user history 3

- [X] T037 [US3] Raw-body signature validation and safe processing result contract
- [X] T038 [US3] Implement supported Stripe event mapping for customer/subscription records in ZZXPH0Z
- [X] T039 [US3] Implement invoice/payment mapping for `invoice.paid` and `invoice.payment_failed` in `Portal/Services/Billing/StripeWebhookProcessor.cs`
- [X] T040 [US3] Implement transactional idempotency and duplicate handling by `(ProviderKey, ProviderMode, ProviderEventId)` in `Portal/Services/Billing/StripeWebhookProcessor.cs`
- [X] T041 [US3] Add external webhook endpoint `POST /Billing/Webhooks/Stripe` with anonymous/no-antiforgery boundary to `Portal/Controllers/BillingWebhooksController.cs`
- [X] T042 [US3] Check that the webhook route does not change the default route `{controller=Home}/{action=Main}/{id?}` to `Portal/Program.cs`

**Checkpoint**: US3 is checked separately through webhook processor/controller tests.

---

## Phase 6: User History 4 - Billing Event Audit and Observability (Priority: P2)

**Purpose**: Provide safe audit trails and diagnosable logs without raw payload, secrets, card data or excess PII.

**Independent verification**: To process successful, failed and unsupported provider events; check audit rows and logs on event ids/status/failure category without secrets/raw payload.

### Tests / Verification for User History 4

- [X] T043 [P] [US4] Add tests for audit fields and processing statuses in `Portal.Tests/Billing/BillingProviderEventAuditTests.cs`
- [X] T044 [P] [US4] Add tests for safe logging/redaction boundaries to `Portal.Tests/Billing/BillingLoggingSafetyTests.cs`
- [X] T045 [P] [US4] Add tests for valid unsupported Stripe events as ZZXPH0ZZ/ZZXPH1ZZ in `Portal.Tests/Billing/StripeWebhookUnsupportedEventTests.cs`

### Implementation of user history 4

- [X] T046 [US4] Implement sanitized metadata builder for provider ids/status/amount/currency without raw payload in `Portal/Services/Billing/BillingProviderEventSanitizer.cs`
- [X] T047 [US4] Add safe audit persistence for processed/unsupported/failed/unmatched events in `Portal/Services/Billing/StripeWebhookProcessor.cs`
- [X] T048 [US4] Add safe serilog logging with `BillingLogEvents` and failure categories to `Portal/Services/Billing/StripeWebhookProcessor.cs`
- [X] T049 [US4] Check and fix the absence of secret/raw payload/card/full address persistence in `Portal/Services/Billing/BillingProviderEventSanitizer.cs`

**Checkpoint**: US4 is tested separately through audit/logging tests.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Close inspections, documentation and risks before delivery of FB-029.

- [X] T050 [P] Update `specs/FB-029-billing-foundation/quickstart.md` with actual commands/test results after implementation
- [X] T051 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter Billing`; task does not change files
- [X] T052 Perform a minimum build of `dotnet build Portal.sln`; if `Database.sqlproj` requires inaccessible SSDT/MSBuild tooling, lock the blocker; the task does not change files
- [X] T053 Check Stripe placeholders and no real Stripe secrets by the team `rg -n "Billing  Stripe   (SecretKey)|WebhookSecret)|sk_live|sk_test|whsec ".env.example Portal/.env.example Portal Util"; the task does not change files
- [X] T054 Check the absence of hardcoded Stripe price ids and hardcoded paid plan prices in production code via `rg -n' price|Basic|Gold|Stripe Portal; the task does not change files
- [X] T055 Check that EF migrations are not added and the source of truth remains `Database/`; the task does not change files
- [X] T056 Check Database schema compare/sync diff for remote target DB: new billing tables/constraints/indexes is available, destructive changes for `Plans`, `UserPlanAssignments`, quota and Identity tables are missing; task does not change files
- [X] T057 Perform post-sync verification queries from `specs/FB-029-billing-foundation/quickstart.md` to non-production/target DB after an agreed backup or rollback plan; task does not change files
- [X] T058 If startup/routing has changed, check the availability of `http://localhost:64921/Chats` and, if necessary, perform UI smoke via `Portal.UiTests` with `Portal.UiTests/UiBrowserLauncher.cs`; the task does not change files.
- [X] T059 Check that feature-specific Playwright tests with direct `playwright.Chromium.LaunchAsync(...)` calls outside `Portal.UiTests/UiBrowserLauncher.cs` are not added; the task does not change files
- [X] T060 Check final diff: no generic payment gateway abstraction, no `UserPlanAssignments` changes to FB-029 flows, no UI/navigation changes outside agreed scope; task does not change files

---

## Dependencies and implementation

- **Phase 1**: no dependencies.
- **Phase 2**: depends on Phase 1 and blocks all user stories.
- **US1 (Phase 3)**: depends on Phase 2; gives normalized billing state.
- **US2 (Phase 4)**: Depends on Phase 2; can run in parallel with US1 after foundation.
- **US3 (Phase 5)**: Depends on US1 and US2 because webhook processing requires billing model, status mapping and Stripe configuration validation.
- **US4 (Phase 6)**: depends on US3 for complete audit/logging behavior, but tests T043-ZT045 can be prepared in advance.
- **Final phase.**: After the selected amount of user stories.

## Parallel opportunities

- Setup: T003, T004, T005 can be run in parallel.
- Database foundation: T006-T010 can be executed in parallel, then T011-ZT014 sequentially.
- US1 tests T018-T021 can be written in parallel before implementing T022-ZT025.
- US2 tests T026-T028 can be written in parallel before implementing T029-ZT032.
- US3 tests T033-T036 can be written in parallel before implementing T037-ZT042.
- US4 tests T043-T045 can be written in parallel before implementing T046-ZT049.

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. End US1 as a minimally verifiable normalized billing foundation.
4. Add US2 and US3 for usable Stripe webhook foundation.
5. Complete US4 before production-facing verification.

### Incremental delivery

1. Foundation schema/model/service contracts.
2. Normalized read/status layer.
3. Stripe configuration validation.
4. Webhook processing and idempotency.
5. Audit/logging hardening.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add generic ZZXPH0ZZ/provider-neutral checkout abstraction to FB-029.
- Do not change `UserPlanAssignments`; billing status only complements future lifecycle decisions.
- Do not save or log raw Stripe payload, Stripe secrets, authorization headers, card data, full billing address or excess PII.
- Basic/Gold Stripe price ids are business data in `PlanBillingPrices`, not constants/config hardcode in production code.
- Checkout/customer portal UI remains in ZZXPH0ZZ/ZZXPH1ZZ.
