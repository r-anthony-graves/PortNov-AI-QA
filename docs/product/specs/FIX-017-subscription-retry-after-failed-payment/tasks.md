# Subscription retry after failed payment

**Input data**: Design documents from `specs/FIX-017-subscription-retry-after-failed-payment/`  
**Preconditions**: plan.md, spec.md, quickstart.md

**Tests**: Fix changes UI enabled state, billing service branching and Stripe checkout lifecycle handling. Pre-fix and post-fix UI trace via `Portal.UiTests` are mandatory.

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-017-subscription-retry-after-failed-payment` before changes
- [X] T002 Add a `FIX-017` entry to `docs/Bug-Backlog.md`
- [X] T003 Create `specs/FIX-017-subscription-retry-after-failed-payment/spec.md`, `plan.md`, `quickstart.md`, `tasks.md`
- [X] T004 Update `.specify/feature.json` and `AGENTS.md` to `FIX-017` plan
- [X] T005 Check UI references `UILib/ecommerce_payments.html`, `UILib/buttons.html`, `UILib/notifications.html`

## Phase 2: Foundational

**CRITICAL**: production files in `Portal/` must not be changed before T007 records pre-fix evidence.

- [X] T006 Add pre-fix UI test scaffold to `Portal.UiTests/FIX-017-subscription-retry-after-failed-payment.cs` with browser launch via `Portal.UiTests/UiBrowserLauncher.cs`
- [X] T007 Write blocker for pre-fix UI filter `FullyQualifiedName~FIX_017_subscription_retry_after_failed_payment`: local Portal is not available in the current context, the owner will deploy the application separately if necessary
- [X] T008 Add backend regression tests to `Portal.Tests/Billing/FIX017_SubscriptionRetryAfterFailedPaymentTests.cs`
- [X] T009 Check that schema changes are not required

## Phase 3: User Story 1 - Re-select after a hung payment

- [X] T010 [US1] Backend test: catalog enables paid plan action when only retryable `FreeToPaidCheckout` pending intention exists
- [X] T011 [US1] Add backend test: `StartAsync` supersedes retryable free-to-paid intentions and creates new checkout attempt
- [X] T012 [US1] Update `Portal/Services/Billing/BillingPlanCatalogService.cs` so that retryable free-to-paid pending does not block card actions
- [X] T013 [US1] Update `Portal/Services/Billing/BillingCheckoutIntentService.cs` to retryable free-to-paid pending intentions supersede
- [X] T014 [US1] Verify that `Portal/Views/BillingPlans/Index.cshtml` uses an existing `CanStartCheckout` without a new UI

## Phase 4: User Story 2 - Secure Retry Boundaries

- [X] T015 [US2] Add backend test: `ScheduledDowngrade` remains blocked
- [X] T016 [ZUS2] Add backend test: `checkout.session.completed` with `payment_status=unpaid` marks intent `Failed`
- [X] T017 [US2] Update `Portal/Services/Billing/StripeWebhookProcessor.cs` to unpaid checkout session terminalized linked intent
- [X] T018 [US2] no-secret/no-PII logging/debug details for new or changed messages

## Final Phase: Polish & Cross-Cutting Concerns

- [X] T019 Run backend regression 'dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX017"|FB030" and record the result in "quickstart.md"
- [X] T020 Perform `dotnet build Portal/Portal.csproj` and record the result
- [X] T021 Check readiness `http://localhost:64921/Chats`; Portal is not available in the current context, owner confirmed external runtime gate
- [X] T022 Write blocker for post-fix UI regression `FullyQualifiedName~FIX_017_subscription_retry_after_failed_payment`: Pre-launched Portal is required
- [X] T023 Stop Temporary Local Portal Process Created During UI Track Attempt
- [X] T024 Check `Portal.UiTests/FIX-017-subscription-retry-after-failed-payment.cs` for use of `UiBrowserLauncher` and no direct `Chromium.LaunchAsync`
- [X] T025 Check no changes under `Database/`, `Portal/Data/ApplicationDbContext.cs`, `.env.example`
- [X] T026 Update `docs/Bug-Backlog.md` for `FIX-017` after owner-confirmed post-fix UI test
- [X] T027 Stage only `FIX-017` files and create final commit `fix(FIX-017): subscription-retry-after-failed-payment`; record commit hash/blocker in `quickstart.md`

## Dependencies and implementation

- Setup to any tests/code.
- Pre-fix UI evidence before production code.
- Backend tests before implementation changes where practical.
- Implementation: catalog + start service + webhook terminal state.
- Final checks before backlog closeout and commit.

## Notes

- Do not add EF migrations or Database project changes.
- Do not add a new UI framework/page/modal.
- Do not unblock with `ScheduledDowngrade` and non-retryable paid subscription changes.
- Residual risk late webhook/reconciliation is documented; full recovery remains with `FB-037`.
