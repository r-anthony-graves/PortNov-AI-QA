# Subscription debug messages cleanup

**Input data**: Design documents from `specs/FIX-014-subscription-debug-messages/`  
**Preconditions**: plan.md, spec.md, research.md, data-model.md, contracts/subscription-debug-contract.md, quickstart.md

**Tests**: Fix changes UI, billing service branching, Stripe webhook diagnostics, and runtime debug behavior. Pre-fix and post-fix UI trace via `Portal.UiTests` are mandatory.

## Phase 1: Setup

**Appointment**: confirm the context of `FIX-014` and prepare the implementation without changing the production behavior.

- [X] T001 Check that the current git branch `FIX-014-subscription-debug-messages`, active feature path in `.specify/feature.json` and `FIX-014` entry in `docs/Bug-Backlog.md` match; file changes are not required
- [X] T002 Verify that `specs/FIX-014-subscription-debug-messages/spec.md` contains clarification on `Current plan` and agreed UI/navigation solution; file changes are not required
- [X] T003 Check `specs/FIX-014-subscription-debug-messages/plan.md`, `research.md`, `data-model.md` and `contracts/subscription-debug-contract.md` for no `NEEDS CLARIFICATION`; file changes are not required
- [X] T004 Check UI reference pages `UILib/ecommerce_payments.html`, `UILib/buttons.html`, `UILib/widgets.html` and rejected `UILib/notifications.html`; file changes are not required

---

## Phase 2: Foundational

**Appointment**: Create a mandatory pre-fix trace and test scaffolding prior to production code changes.

**CRITICAL**: production files in `Portal/` must not be changed before T006 records pre-fix evidence.

- [X] T005 Add feature-specific pre-fix UI test scaffold to `Portal.UiTests/FIX-014-subscription-debug-messages.cs` with browser launch only via `Portal.UiTests/UiBrowserLauncher.cs`
- [X] T006 Run pre-fix UI run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_014_subscription_debug_messages` and write fail/diagnostic result in `specs/FIX-014-subscription-debug-messages/quickstart.md`
- [X] T007 Add backend test file and capturing/no-op debug sink helpers to `Portal.Tests/Billing/FIX014_SubscriptionDebugMessagesTests.cs`
- [X] T008 [P] Check no direct `playwright.Chromium.LaunchAsync(...)` calls in `Portal.UiTests/FIX-014-subscription-debug-messages.cs`; file changes are not required
- [X] T009 [P] Confirm that schema changes are not planned and `Database/` + `Portal/Data/ApplicationDbContext.cs` do not require changes; file changes are not required

**Checkpoint: Pre-fix trace saved, foundational tests ready, production code can be changed.

---

## Phase 3: User Story 1 (Priority: P1)

**Purpose**: The user sees `Subscription` cards without `Checkout required` and without separate messages under the buttons, and the current tariff is highlighted by the green border.

**Independent verification**: UI test opens `/Billing/Plans`, checks for forbidden texts outside debug panel, lack of under-button help/status text and green border current card desktop/mobile.

### Testing/testing for US1

- [X] T010 [ZUS1] Add backend assertions for the absence of `Checkout required` in the card state and valid `Current plan` only as action/badge in `Portal.Tests/Billing/FIX014_SubscriptionDebugMessagesTests.cs`
- [X] T011 [ZUS1] Add UI assertions for desktop/mobile current green border, absence of `Checkout required` and absence of `.help-block` under the action plan in `Portal.UiTests/FIX-014-subscription-debug-messages.cs`

### Implementation of US1

- [X] T012 [US1] Update `Portal/Services/Billing/BillingPlanCatalogService.cs` to prevent `BuildChangeLabel` from returning `Checkout required` to `FreeToPaidCheckout`
- [X] T013 [US1] Update `Portal/Views/BillingPlans/Index.cshtml` so that the current card receives CSS marker/class, and `plan.DisabledReason` does not render a separate message under the action button
- [X] T014 [US1] Add green border style for current plan card without violating equal-height layout in `Portal/wwwroot/css/style.css`
- [X] T015 [US1] Check that existing POST form, antiforgery token and confirmation dialog attributes are saved in `Portal/Views/BillingPlans/Index.cshtml`; file changes only if regression found

**Checkpoint**: US1 can be checked UI-only without the Debug Panel enabled.

---

## Phase 4: User Story 2 - Internal billing reasons only in Debug Panel (Priority: P1)

**Purpose**: pending billing change, missing Stripe price mapping and checkout unavailable are not shown in customer-facing UI, but are available as sanitized Runtime Debug Panel messages for authorized login/email.

**Independent verification**: Backend tests create pending intent, missing price and checkout disabled states, then check `Subscription` debug messages and no forbidden texts in customer UI.

### Testing/testing for US2

- [X] T016 [US2] Add backend tests for `Subscription` debug messages on pending billing change, missing Stripe price mapping and checkout unavailable in `Portal.Tests/Billing/FIX014_SubscriptionDebugMessagesTests.cs`
- [X] T017 [US2] Extend the UI test so that forbidden strings `Another billing change is pending`, `Plan is not connected to Stripe`, `Checkout is currently unavailable` are absent outside `data-testid="fb038-service-debug"` in `Portal.UiTests/FIX-014-subscription-debug-messages.cs`

### Implementation of US2

- [X] T018 [US2] Inject `IServiceDebugMessageSink` into `Portal/Services/Billing/BillingPlanCatalogService.cs` and add sanitized `Subscription` messages to pending/missing-price/checkout-unavailable states
- [X] T019 [US2] Update manual constructor usage for `BillingPlanCatalogService` in `Portal.Tests/Billing/FB030_SelfServiceCheckoutTests.cs` by transmitting no-op or capturing debug sink
- [X] T020 [US2] Check that `Portal/Services/Billing/BillingPlanCatalogService.cs` does not write raw secrets, connection strings, Stripe payloads or emails in debug details; file changes only if unsafe data found
- [X] T021 [US2] Check that `ServiceDebugPanel__LoginPattern` remains the only debug access setting and `.env.example` does not require new variables; file changes are not required

**Checkpoint**: US2 can be checked backend tests + UI absence assertions, without Stripe webhook path.

---

## Phase 5: User Story 3 - Stripe webhook diagnostics of your current account (Priority: P2)

**Purpose**: account-linked Stripe webhook events add sanitized Runtime Debug Panel messages only to the associated Portal account.

**Independent verification**: Backend tests process mapped and unmapped Stripe webhook events, check safe debug messages for mapped account and no Debug Panel routing for unmapped events.

### Testing/testing for US3

- [X] T022 [US3] Add backend tests for mapped Stripe webhook debug message, safe details and no raw payload/signature/secret leakage to `Portal.Tests/Billing/FIX014_SubscriptionDebugMessagesTests.cs`
- [X] T023 [US3] Add backend tests for unmapped/invalid Stripe webhook paths without arbitrary Debug Panel routing in `Portal.Tests/Billing/FIX014_SubscriptionDebugMessagesTests.cs`
- [X] T024 [US3] Add backend assertion that mapped Stripe webhook debug message passes through the existing ZZXPH0ZZ/sink live path, in `Portal.Tests/Billing/FIX014_SubscriptionDebugMessagesTests.cs`
- [X] T025 [US3] Expand the UI diagnostic test to the nearest Debug Panel smoke trace for mapped webhook message in `Portal.UiTests/FIX-014-subscription-debug-messages.cs`,if it is stably performed locally; otherwise fix backend-only webhook UI residual risk in `specs/FIX-014-subscription-debug-messages/quickstart.md`

### Implementation of US3

- [X] T026 [US3] Inject `IServiceDebugMessageSink` into `Portal/Services/Billing/StripeWebhookProcessor.cs` and add account-scoped `Stripe Webhook` debug messages after safe account mapping and processing status resolution
- [X] T027 [US3] Add helper for secure resolution account login/email by `UserId` through existing Identity data in `Portal/Services/Billing/StripeWebhookProcessor.cs`
- [X] T028 [ZUS3] Update `Portal.Tests/Billing/BillingTestData.cs` to `CreateProcessor` transmitting no-op/capturing debug sink to `StripeWebhookProcessor`
- [X] T029 [US3] Update constructor usage for `StripeWebhookProcessor` in `Portal.UiTests/FIX-012-stripe-checkout-finalization.cs` if signature has changed
- [X] T030 [US3] Check that `Portal/Services/Billing/StripeWebhookProcessor.cs` does not issue Debug Panel messages for invalid signature, malformed payload or unmapped events; file changes only if unsafe path found

**Checkpoint**: US3 can be checked backend tests without external Stripe dependency.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Appointment**: Perform checks, record evidence, and close bugfix only with full trace.

- [X] T031 Run backend regression 'dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB030"|FIX014|StripeWebhook|BillingLoggingSafety" and record the result in "Zspecs/ZZXPH0ZZ/quickstart.md"
- [X] T032 Execute `dotnet build Portal/Portal.csproj`; if solution-level gate is required, try `dotnet build Portal.sln` or write SSDT/Database tooling blocker to `specs/FIX-014-subscription-debug-messages/quickstart.md`
- [X] T033 Check readiness `http://localhost:64921/Chats`; if Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack
- [X] T034 Run post-fix UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_014_subscription_debug_messages` and write pass/diagnostics to `specs/FIX-014-subscription-debug-messages/quickstart.md`Z
- [X] T035 If compose stack was run only for UI tests, stop it with `docker compose -f Util/docker-compose.yml down` command; file changes are not required
- [X] T036 Check UI manually or through screenshots on desktop/mobile: no overlap, no horizontal overflow, current green border visible, no under-button help text in `Portal/Views/BillingPlans/Index.cshtml`; record the result in `specs/FIX-014-subscription-debug-messages/quickstart.md`
- [X] T037 Check compliance with `docs/Portal-UI-Conventions.md` and adaptation of `UILib/ecommerce_payments.html`, `UILib/buttons.html`, `UILib/widgets.html` without copying demo dependencies; write the result in `specs/FIX-014-subscription-debug-messages/quickstart.md`Z
- [X] T038 Check observability/security: Debug Panel messages are sanitized, login-scoped, runtime-only, live through existing Service Debug Panel, no secrets/raw Stripe payload/PII; record the result in `specs/FIX-014-subscription-debug-messages/quickstart.md`
- [X] T039 Check no schema/config impact: no changes under `Database/`, no changes to `Portal/Data/ApplicationDbContext.cs`, no new `.env.example` variables; record the result in `specs/FIX-014-subscription-debug-messages/quickstart.md`
- [X] T040 Check that `Portal.UiTests/FIX-014-subscription-debug-messages.cs` uses `Portal.UiTests/UiBrowserLauncher.cs` and has no direct `playwright.Chromium.LaunchAsync(...)`; file changes only if contract violation found
- [X] T041 Update `docs/Bug-Backlog.md` for `FIX-014` only after pre/post UI trace, backend tests, build, observability and no-schema checks are complete; leave open with blocker if any gate fails
- [X] T042 Stage only `FIX-014` files and create final commit `fix(FIX-014): subscription-debug-messages`; record commit hash or blocker in `specs/FIX-014-subscription-debug-messages/quickstart.md`

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: dependent on Phase 1; T006 blocks all production code tasks.
- **US1*: depends on Phase 2; can be implemented and verified independently with UI assertions.
- **US2**: depends on Phase 2 and should be integrated after or alongside US1 because both affect `BillingPlanCatalogService`.
- **US3**: depends on Phase 2 and can proceed after US2 test helpers are available; independent of plan card UI.
- **Final Phase**: depends on US1-US3.

## Parallel Execution Examples

- T010, T016 and T022-T024 all edit `Portal.Tests/Billing/FIX014_SubscriptionDebugMessagesTests.cs`; serialize these tasks to avoid conflicts in the single test file.
- T011 UI assertions and T012/T013/T014 production UI edits can be split between `Portal.UiTests/FIX-014-subscription-debug-messages.cs`, `Portal/Views/BillingPlans/Index.cshtml` and `Portal/wwwroot/css/style.css`.
- T026/T027 webhook implementation can proceed in `Portal/Services/Billing/StripeWebhookProcessor.cs` while T018 catalog diagnostics proceed in `Portal/Services/Billing/BillingPlanCatalogService.cs`, after shared no-op/capturing sink shape is agreed in tests.
- T036, T037, T038 and T039 are verification/documentation checks that can be collected in parallel after tests pass, then consolidated into `quickstart.md`.

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2, including pre-fix UI evidence.
2. Implement US1 to make customer-facing `Subscription` cards clean and testable.
3. Run targeted UI/backend checks for US1 before moving to diagnostics.

### Incremental Delivery

1. Add US2 catalog Debug Panel diagnostics and backend assertions.
2. Add US3 Stripe webhook account-scoped diagnostics and backend assertions.
3. Run backend regression, build, post-fix UI regression and closeout checks.

## Independent Test Criteria

- **US1**: `Subscription` page has no `Checkout required`, no under-button help/status messages, and current card has green border on desktop/mobile.
- **US2**: pending/missing-price/checkout-unavailable states are absent from customer UI and present as sanitized `Subscription` Debug Panel messages for allowed login/email.
- **US3**: mapped Stripe webhook emits safe account-scoped `Stripe Webhook` Debug Panel message; unmapped/invalid events do not route to arbitrary users.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack, frontend pipeline, debug page, queue or background worker.
- `specs/FB-038-service-debug-panel/*` only consumes the already implemented Debug Panel contract.
- Do not close `FIX-014` in `docs/Bug-Backlog.md` until stored pre/post UI trace, backend tests, build/schema/security checks and final commit.
