# Tasks: FB-030 Rate selection and self-service checkout

**Input data**: Design documents from `specs/FB-030-self-service-checkout/`  
**Preconditions**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [quickstart.md](./quickstart.md), [contracts/](./contracts/)  
**Tests**: Backend tests in `Portal.Tests/Billing/` and Playwright UI tests in `Portal.UiTests/FB-030-self-service-checkout.cs` are required because the feature changes billing dataaccess, Stripe orchestration, authorization-sensitive POST actions, provider-confirmed assignment logic and UI/navigation.  
**Observability**: Separate tasks cover Serilog events, safe failure categories, user-facing notifications and secrets/raw provider payload/card data in UI/logs/audit.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: You can run in parallel if the files are different and do not depend on unfinished tasks.
- **[Story]**: `US1`, `US2`, `US3`, `US4` correspond to user stories from `spec.md`.
- Each task specifies a specific path to the file or explicitly names the file being checked.

---

## Phase 1: Setup (General Training)

**Appointment**: Confirm input solutions and prepare feature jobs without changing runtime behavior.

- [X] T001 Check the active feature directory of `specs/FB-030-self-service-checkout` in `.specify/feature.json`.
- [X] T002 Check that branch/spec naming and constitution gates for `FB-030-self-service-checkout` are fixed in `specs/FB-030-self-service-checkout/plan.md`.
- [X] T003 [P] Verify agreed UI/navigation references `UILib/ecommerce_products_grid.html`, `UILib/ecommerce_product_list.html`, `UILib/widgets.html`, `UILib/buttons.html`, `UILib/notifications.html`, `UILib/sweetalert.html` against claims in `specs/FB-030-self-service-checkout/spec.md`Z.
- [X] T004 Check the existing Portal UI conventions for notifications/confirmation/sidebar in `docs/Portal-UI-Conventions.md`.
- [X] T005 [P] Create an empty feature UI test file skeleton `Portal.UiTests/FB-030-self-service-checkout.cs` using `Portal.UiTests/UiBrowserLauncher.cs`; class and test method names must contain `FB030` for `--filter FB030`.

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: A common DB/EF/service foundation, without which you cannot safely run user stories.

**Critical: User story work begins only after this phase is completed.

- [X] T006 Create a `dbo.BillingCheckoutIntents` table with constraints/indexes from `data-model.md` to `Database/dbo/Tables/BillingCheckoutIntents.sql`.
- [X] T007 Add `Database/dbo/Tables/BillingCheckoutIntents.sql` to the Database project item list in `Database/Database.sqlproj`.
- [X] T008 Add enums and EF entity `BillingCheckoutIntent` to `Portal/Models/Billing/BillingModels.cs`.
- [X] T009 Set up `BillingCheckoutIntent` mappings, relationships, indexes, check constraints and `DbSet` in `Portal/Data/ApplicationDbContext.cs`.
- [X] T010 [P] Add schema/data-model tests for `BillingCheckoutIntent`, no EF migrations and Database/EF alignment to `Portal.Tests/Billing/FB030_BillingCheckoutIntentSchemaTests.cs`.
- [X] T011 [P] Add shared FB-030 test data/builders for plans, prices, assignments, subscriptions and checkout intentions in `Portal.Tests/Billing/FB030_BillingCheckoutTestData.cs`.
- [X] T012 [P] Add service interfaces/result records for plan catalog, checkout intent, assignment applier and Stripe checkout/change services to `Portal/Services/Billing/BillingCheckoutContracts.cs`.
- [X] T013 Add DI registrations for FB-030 billing services to `Portal/Program.cs`.
- [X] T014 Add FB-030 safe log event ids and failure categories to `Portal/Services/Billing/BillingLogEvents.cs`.
- [X] T015 [P] Check that Stripe SDK/version is already available and does not require a new package reference in `Portal/Portal.csproj`.
- [X] T016 [P] Verify that `.env.example` and `Portal/.env.example` do not require new FB-030 secrets beyond FB-029 placeholders; if return/base URL is added, enter safe placeholder in the corresponding `.env.example`.
- [X] T017 Add backend authorization/security tests scaffold for owner-scope POST constraints in `Portal.Tests/Billing/FB030_BillingPlansControllerSecurityTests.cs`.
- [X] T018 Add observability/safety tests scaffold for safe log categories and no secrets/card data in `Portal.Tests/Billing/FB030_BillingCheckoutObservabilityTests.cs`.

**Checkpoint**: Database/EF/contracts/DI/logging foundation is ready; user stories can be implemented.

---

## Phase 3: User Story 1 - Compare tariffs and select action (Priority: P1)

**Purpose**: The authorized user sees the current tariff, Free/Basic/Gold options, prices/limits from DB and available actions without local card form.

**Independent verification**: open `/Billing/Plans` under Free/Basic user and check current marker, three plan cards, disabled current plan, unavailable paid action when missing price/disabled checkout and no card fields.

### Testing/testing for US1

- [X] T019 [P] [US1] Add tests for plan catalog current/free/paid/action states to `Portal.Tests/Billing/FB030_BillingPlanCatalogServiceTests.cs`.
- [X] T020 [P] [US1] Add controller GET tests for authenticated-only `Billing/Plans` and TempData-safe unavailable state in `Portal.Tests/Billing/FB030_BillingPlansControllerTests.cs`.
- [X] T021 [P] [US1] Add Playwright UI test for `/Billing/Plans` cards/current/unavailable states, sidebar item and desktop/mobile no-overlap in `Portal.UiTests/FB-030-self-service-checkout.cs`.
- [X] T022 [US1] Add a manual UI-check note for desktop/mobile/no-overlap/no-card-fields to `specs/FB-030-self-service-checkout/quickstart.md`.

### Implementation of US1

- [X] T023 [P] [US1] Create view models `BillingPlansPageViewModel`, `BillingPlanOptionViewModel` and related display models in `Portal/Models/Billing/BillingPlanViewModels.cs`.
- [X] T024 [ZUS1] Implement `BillingPlanCatalogService` to read current assignment, billing status, active plans and `PlanBillingPrices` without Stripe API calls in `Portal/Services/Billing/BillingPlanCatalogService.cs`.
- [X] T025 [US1] Add `BillingPlansController.Index` with `[Authorize]`, owner-scoped current user lookup and catalog service call to `Portal/Controllers/BillingPlansController.cs`.
- [X] T026 [US1] Implement Razor page with `ibox`, Bootstrap grid, plan cards, current status block and no-card-fields in `Portal/Views/BillingPlans/Index.cshtml`.
- [X] T027 [US1] Add left navigation item and active state for `Billing/Plans` to `Portal/Views/Shared/_Navigation.cshtml`.
- [X] T028 [US1] Connect TempData notification display for unavailable checkout/missing price messages via existing stack in `Portal/Views/BillingPlans/Index.cshtml`.
- [X] T029 [US1] Add safe log calls for screen viewed/unavailable/missing price states in `Portal/Services/Billing/BillingPlanCatalogService.cs`.
- [X] T030 [US1] Check that `Portal/Views/BillingPlans/Index.cshtml` adapts `UILib/ecommerce_products_grid.html`, `UILib/widgets.html` and `UILib/buttons.html` without copying demo dependencies.

**Checkpoint: US1 is functional and verifiable independently through backend catalog tests and UI smoke.

---

## Phase 4: User Story 2 - Go from Free to a paid fare via Stripe Checkout (Priority: P1)

**Purpose**: Free user can select Basic/Gold, get Stripe-hosted Checkout redirect, and `UserPlanAssignments` is updated only after trusted provider confirmation.

**Independent verification**: Select Basic/Gold under Free User, confirm local checkout intent and providerredirect; success return does not change assignment; normalized billing state after trusted provider processingplan exactly once.

### Testing/testing for US2

- [X] T031 [P] [US2] Add tests for Free-to-paid intention lifecycle and no assignment before provider confirmation to `Portal.Tests/Billing/FB030_BillingCheckoutIntentServiceTests.cs`.
- [X] T032 [P] [US2] Add tests for Stripe Checkout Session creation options/metadata/success/cancel URLs to `Portal.Tests/Billing/FB030_StripeCheckoutSessionServiceTests.cs`.
- [X] T033 [P] [US2] Add tests for assignment application after trusted provider confirmation and duplicate idempotency to `Portal.Tests/Billing/FB030_BillingPlanAssignmentServiceTests.cs`.
- [X] T034 [P] [US2] Add controller POST/return tests for `Start`, `CheckoutReturn`, `CheckoutCancel` in `Portal.Tests/Billing/FB030_BillingPlansControllerTests.cs`.
- [X] T035 [US2] Expand Playwright UI test for paid plan POST/redirect-safe unavailable diagnostic in `Portal.UiTests/FB-030-self-service-checkout.cs`.

### Implementation of US2

- [X] T036 Implement `BillingCheckoutIntentService.StartAsync` for FreeToPaidCheckout validation, intent creation and provider redirect result in `Portal/Services/Billing/BillingCheckoutIntentService.cs`.
- [X] T037 Implement `StripeCheckoutSessionService.CreateSubscriptionCheckoutSessionAsync` using DB-backed price id and metadata in `Portal/Services/Billing/StripeCheckoutSessionService.cs`.
- [X] T038 [US2] Add `BillingPlansController.Start` POST action with antiforgery, no browser-supplied provider ids and safe redirect handling in `Portal/Controllers/BillingPlansController.cs`.
- [X] T039 [ZUS2] Add `BillingPlansController.CheckoutReturn` and `CheckoutCancel` routes that only update local return/cancel hints and never assign plans in `Portal/Controllers/BillingPlansController.cs`.
- [X] T040 [US2] Implement `BillingPlanAssignmentService.ApplyConfirmedIntentAsync` with transactional deactivation/create assignment idempotency in `Portal/Services/Billing/BillingPlanAssignmentService.cs`.
- [X] T041 [US2] Extend Stripe webhook processing to correlate checkout intent metadata/session and invoke assignment applier only on trusted active/paid state in `Portal/Services/Billing/StripeWebhookProcessor.cs`.
- [X] T042 [US2] Update checkout form actions, antiforgery tokens and provider redirect messaging in `Portal/Views/BillingPlans/Index.cshtml`.
- [X] T043 [US2] Add safe audit/log entries for intent created, session created, return received, confirmation pending, confirmed and applied in `Portal/Services/Billing/BillingCheckoutIntentService.cs`.

**Checkpoint: US2 provides a Free→paid conversion path without a premature assignment plan.

---

## Phase 5: User Story 3 - Initiate upgrade/downgrade without incorrect access (Priority: P1)

**Purpose**: paid user may initiate upgrade/downgrade, with upgrade applied after trusted confirmation, voluntarydowngrade scheduled at the end of the current paid period and non-payment downgrade applied immediately from internal normalizedbilling state.

**Independent verification**: under Basic/Gold user initiate change; until confirmation assignment changes; downgradeconfirmation dialog shows period-end timing; duplicate provider event does not create duplicate active assignmentnormalized billing state shows the end of the paid period without sufficient payment, paid assignment downgradeThis is done immediately.

### Testing/testing for US3

- [X] T044 [P] [US3] Add tests for paid upgrade immediate-after-confirmation flow and plan rank classification by `Plans.SortOrder` to `Portal.Tests/Billing/FB030_BillingPlanChangeServiceTests.cs`.
- [X] T045 [P] [US3] Add tests for paid downgrade period-end scheduling, missing-current-period failure and immediate non-payment downgrade from normalized billing state in `Portal.Tests/Billing/FB030_BillingPlanChangeServiceTests.cs`.
- [X] T046 [P] [US3] Add tests for duplicate provider event, one-active-assignment invariant and non-payment downgrade idempotency to `Portal.Tests/Billing/FB030_BillingPlanAssignmentServiceTests.cs`.
- [X] T047 [US3] Expand Playwright UI test for downgrade shared confirmation dialog, scheduled messaging and non-payment downgrade notification in `Portal.UiTests/FB-030-self-service-checkout.cs`.

### Implementation of US3

- [X] T048 [US3] Extend `BillingCheckoutIntentService.StartAsync` to classify `PaidUpgrade`, `PaidDowngrade`, `PaidToFreeDowngrade`, `NoOp` using DB-backed `Plans.SortOrder` in `Portal/Services/Billing/BillingCheckoutIntentService.cs`.
- [X] T049 [US3] Implement `StripeSubscriptionChangeService.RequestPlanChangeAsync` for paid upgrade and period-end downgrade/cancel behavior in `Portal/Services/Billing/StripeSubscriptionChangeService.cs`.
- [X] T050 [US3] Persist `ApplyTiming`, `ScheduledForUtc`, provider subscription identifiers and scheduled downgrade status in `Portal/Services/Billing/BillingCheckoutIntentService.cs`.
- [X] T051 Extend `BillingPlanAssignmentService` to apply upgrades immediately after trusted confirmation, scheduled downgrades whenprovider-effective timing is reached and immediate downgrade when internal normalized billing state shows no sufficientpaid entitlement in `Portal/Services/Billing/BillingPlanAssignmentService.cs`.
- [X] T052 [US3] Extend provider event correlation for subscription update/deleted/current-period/payment-failed events so `StripeWebhookProcessor` persists normalized billing state before calling internal entitlement evaluation in `Portal/Services/Billing/StripeWebhookProcessor.cs`.
- [X] T053 [US3] Add downgrade/cancel-like confirmation attributes using shared Portal confirmation helper in `Portal/Views/BillingPlans/Index.cshtml`.
- [X] T054 [US3] Add safe logs for upgrade requested, downgrade scheduled, non-payment downgrade applied, duplicate confirmation ignored and scheduling failure in `Portal/Services/Billing/BillingLogEvents.cs`.

**Checkpoint**: US3 supports paid plan changes without granting/removing access before confirmed billing timing.

---

## Phase 6: User Story 4 - Understandable Errors and Pending States (Priority: P2)

**Purpose**: The user sees clear pending/cancelled/failed/unavailable states, and the operator receives safe diagnostics without Stripe internals/secrets/card data.

**Independent verification**: model cancel URL, failed payment, disabled checkout, missing mapping, pendingconfirmation and duplicate click; UI messages are friendly, paid upgrades are not applied unless trusted normalizedState allows it, and non-payment downgrade occurs when internal billing state shows no paid entitlement.

### Testing/testing for US4

- [X] T055 [P] [US4] Add tests for cancel/expired/superseded/pending intention states in `Portal.Tests/Billing/FB030_BillingCheckoutIntentServiceTests.cs`.
- [X] T056 [P] [US4] Add tests for failed payment event normalized-state handling, no paid upgrade assignment and immediate non-payment downgrade when paid entitlement is absent in `Portal.Tests/Billing/FB030_StripeCheckoutFailureTests.cs`.
- [X] T057 [P] [US4] Add tests for safe user-facing messages and TempData keys to `Portal.Tests/Billing/FB030_BillingPlansControllerTests.cs`.
- [X] T058 Expand Playwright UI test for pending/cancelled/failed/unavailable/non-payment downgrade notifications, retry-safe actions, browser diagnostics and no overlapping text in `Portal.UiTests/FB-030-self-service-checkout.cs`.

### Implementation of US4

- [X] T059 [US4] Implement cancel, expired, failed, superseded and payment-failed normalized state transitions in `Portal/Services/Billing/BillingCheckoutIntentService.cs`.
- [X] T060 [US4] Add pending intent selection/blocking rules for same target plan and safe retry behavior in `Portal/Services/Billing/BillingCheckoutIntentService.cs`.
- [X] T061 [US4] Update `BillingPlanCatalogService` to surface pending/current failed checkout and non-payment downgrade state in `Portal/Services/Billing/BillingPlanCatalogService.cs`.
- [X] T062 [US4] Render pending/cancelled/failed/unavailable messages through existing notification stack in `Portal/Views/BillingPlans/Index.cshtml`.
- [X] T063 [US4] Sanitize provider exception/failure messages before logs and UI in `Portal/Services/Billing/StripeCheckoutSessionService.cs`.
- [X] T064 [US4] Verify no raw Stripe payload/card fields/secrets are stored in `BillingCheckoutIntent` mapping and that non-payment downgrade reads normalized billing records only in `Portal/Data/ApplicationDbContext.cs`.

**Checkpoint**: US4 makes external checkout uncertainty visible and safely diagnosable.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: UI verification, schema sync readiness, security scan and backlog closeout.

- [X] T065 [P] Update `specs/FB-030-self-service-checkout/quickstart.md` with actual verification commands/results or documented blockers.
T066 Check no EF migrations and unexpected generated designer files with `rg-files | rg "Migrations|\\.Designer\\.cs$"` and document result in `specs/FB-030-self-service-checkout/quickstart.md`.
- [X] T067 Check the absence of hardcoded Stripe secrets/price ids/card data in `Portal`, `Database`, `Util` and `specs/FB-030-self-service-checkout/quickstart.md`.
- [X] T068 Run `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB030` and record result in `specs/FB-030-self-service-checkout/quickstart.md`.
- [X] T069 Run `dotnet build Portal/Portal.csproj` and record result in `specs/FB-030-self-service-checkout/quickstart.md`.
- [X] T070 Run `dotnet build Portal.sln` or document SSDT/Database.sqlproj tooling blocker in `specs/FB-030-self-service-checkout/quickstart.md`.
- [X] T071 Check `GET http://localhost:64921/Chats`; if the Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d` and record readiness result in `specs/FB-030-self-service-checkout/quickstart.md`.
- [X] T072 Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB030` and record result in `specs/FB-030-self-service-checkout/quickstart.md`; verify class/test names in `Portal.UiTests/FB-030-self-service-checkout.cs` contain `FB030`.
- [X] T073 Check that feature-specific UI tests use `Portal.UiTests/UiBrowserLauncher.cs` and no direct `playwright.Chromium.LaunchAsync(...)` was added in `Portal.UiTests/FB-030-self-service-checkout.cs`.
- [X] T074 Check desktop/mobile/error/empty/pending/failed/non-payment/downgrade-confirmation layout and no text overlap for `Portal/Views/BillingPlans/Index.cshtml`.
- [X] T075 Check conformance to `docs/Portal-UI-Conventions.md` and UILib references for `Portal/Views/BillingPlans/Index.cshtml` and `Portal/Views/Shared/_Navigation.cshtml`.
- [X] T076 Database schema compare/sync plan for remote target DB and no destructive changes for `Database/dbo/Tables/BillingCheckoutIntents.sql`.
- [X] T077 Check post-sync SQL validation for `dbo.BillingCheckoutIntents` indexes/constraints and existing `Plans`, current/historical `UserPlanAssignments`, quota tables, chat sessions/messages, attachments and ZZXPH4Z billing tables; document commands in `specs/FB-030-self-service-checkout/quickstart.md`.
- [X] T078 Check observability: safe Serilog events, failure categories, user-friendly messages and no secrets/raw payload/card data in `Portal/Services/Billing/BillingLogEvents.cs`.
- [X] T079 After successful checks, update only the FB-030 row from `[ ]` to `[x]` in `docs/Feature-Backlog.md`; if the blocker remains, leave `[ ]` and document blocker in `specs/FB-030-self-service-checkout/quickstart.md`.

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: depends on Phase 1; blocks all user stories.
- **US1 (Phase 3)**: depends on Foundation; gives visible page/catalog increment.
- **US2 (Phase 4)**: depends on the Foundation and uses US1 ZZXPH2Z; implements the basic Free→paid paid conversion.
- **US3 (Phase 5)**: depends on Foundation and shared checkout/assignment services from US2; extends paid plan change timing.
- **US4 (Phase 6)**: may run in parallel after Foundation, but ultimately depends on ZZXPH1ZZ/ZZXPH2ZZ states and routes.
- **Final Phase**: After the selected user stories

## Dependency graph

```text
Phase 1
  -> Phase 2
      -> US1
          -> US2
      -> US3
      -> US4 (error/pending tests and UI states can start after Phase 2, final integration after US2/US3)
          -> Final Phase
```

## Parallel opportunities

### Setup / Foundation

```text
T003 UI reference review, T004 UI conventions review and T005 UI test skeleton can run in parallel.
T008 EF entity, T010 schema tests, T011 test data, T012 contracts and T014 log events can start after T006 shape is known.
```

### US1

```text
T019 catalog tests, T020 controller tests and T021 UI test can be drafted in parallel.
T023 view models can run before T024 catalog service and T026 Razor view.
```

### US2

```text
T031, T032, T033 and T034 cover different test files and can be drafted in parallel.
T037 Stripe service and T040 assignment service can proceed in parallel after contracts are stable.
```

### US3

```text
T044, T045, T046 and T047 can be drafted in parallel.
T049 Stripe subscription change service and T053 view confirmation wiring can proceed in parallel after T048 classification is defined.
```

### US4

```text
T055, T056, T057 and T058 can be drafted in parallel.
T061 catalog pending state and T062 Razor notification rendering can proceed together after intent states are defined.
```

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Implement US1 so that the tariff selection screen is independently verified.
3. Implement US2 to get the minimum revenue flow Free→paid through Stripe-hosted Checkout.
4. Perform backend/UI checks for US1+ZUS2 before expanding paid plan changes.

### Incremental delivery

1. Foundation ready: Database/EF/contracts/DI/logging.
2. US1: read-only UI/catalog with disabled/current states.
3. US2: Free→paid checkout and provider-confirmed assignment.
4. US3: paid upgrade/downgrade timing, non-payment downgrade evaluation and confirmation UX.
5. US4: external checkout uncertainty, retry/cancel/failure/non-payment polish.
6. Final phase: builds, tests, UI verification, schema sync readiness, backlog closeout.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add generic payment gateway abstraction; use concrete Stripe module from FB-029.
- Do not add local card form, Payment Element, invoices/tax/customer portal UI or public pricing page.
- Do not add microservice, queue, background worker, new UI framework, icon pack or frontend build pipeline.
- `GET /Billing/Plans` should not execute Stripe API calls.
- Success/cancel return routes are not trusted sources for paid plan assignment.
- Stripe webhook processing may refresh normalized billing state, but downgrade decisions read internal billing records.
- New/changed UI tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
- Backlog closeout for FB-030 happens only after successful implementation and verification.
