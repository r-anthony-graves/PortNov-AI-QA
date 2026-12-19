# Basic to Gold upgrade remains pending

**Input data**: Design documents from `specs/FIX-020-basic-to-gold-upgrade-pending/`  
**Preconditions**: plan.md, spec.md, quickstart.md

**Tests**: mandatory because fix changes billing service branching, Stripe webhook/provider confirmation behavior andUser-visible subscription state. Pre-fix and post-fix UI trace via `Portal.UiTests` are required; external `platform-test.chatby.link` may beIt is used as a diagnostic stand.

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-020-basic-to-gold-upgrade-pending` before changes
- [X] T002 Add a `FIX-020` entry to `docs/Bug-Backlog.md`
- [X] T003 Create `specs/FIX-020-basic-to-gold-upgrade-pending/spec.md`, `plan.md`, `quickstart.md`, `tasks.md`
- [X] T004 Update `.specify/feature.json` and `AGENTS.md` to `FIX-020` plan
- [X] T005 Check UI references `UILib/ecommerce_payments.html`, `UILib/buttons.html`, `UILib/modal_window.html`, `UILib/notifications.html`

## Phase 2: Foundational

**CRITICAL**: production files in `Portal/` must not be changed before T007 records pre-fix evidence.

- [X] T006 Add pre-fix UI test scaffold to `Portal.UiTests/FIX-020-basic-to-gold-upgrade-pending.cs` with browser launch via `Portal.UiTests/UiBrowserLauncher.cs`
- [X] T007 Run pre-fix UI/backend diagnostic for Basic -> Gold pending state and record the result in `quickstart.md`
- [X] T008 Add backend regression tests to `Portal.Tests/Billing/FIX020_BasicToGoldUpgradePendingTests.cs`
- [X] T009 Check that schema changes are not required

## Phase 3: User Story 1 - Basic user upgrades to Gold

- [X] T010 [US1] Add backend test: pending `PaidUpgrade` applies Gold on trusted provider confirmation
- [X] T011 [US1] Active subscription webhook without matching upgrade context does not grant wrong plan
- [X] T012 [US1] Update `Portal/Services/Billing/StripeWebhookProcessor.cs` to safe matched paid upgrade provider confirmation applied the intent
- [X] T013 [US1] `Portal/Services/Billing/BillingCheckoutIntentService.cs` and `StripeSubscriptionChangeService.cs` behavior for Basic -> Gold intention metadata/status

## Phase 4: User Story 2 - Pending upgrade does not block forever

- [X] T014 [US2] UI diagnostic assertions for current plan Gold/no blocking pending state after provider confirmation
- [X] T015 [US2] Check Debug Panel/Serilog details on the absence of secrets/raw Stripe payload/card data
- [X] T016 [ZUS2] Check no regression for `FreeToPaidCheckout`, `ScheduledDowngrade`, `invoice.payment_failed`

## Final Phase: Polish & Cross-Cutting Concerns

- [X] T017 Run backend regression 'dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX020"|FB030|FIX017" and record the result in "quickstart.md"
- [X] T018 Perform `dotnet build Portal/Portal.csproj` and record the result
- [X] T019 Check readiness `http://localhost:64921/Chats`; if not locally available, use compose or write blocker
- [X] T020 Re-run post-fix Playwright UI filter `FullyQualifiedName~FIX_020_basic_to_gold_upgrade_pending` and write pass/blocker
- [X] T021 If you need external E2E, request owner deployment to `platform-test.chatby.link`, then run FIX-020 diagnostic against stand.
- [X] T022 Check `Portal.UiTests/FIX-020-basic-to-gold-upgrade-pending.cs` for use of `UiBrowserLauncher` and no direct `Chromium.LaunchAsync`
- [X] T023 Check no changes under `Database/`, `Portal/Data/ApplicationDbContext.cs`, `.env.example`
- [X] T024 Update `docs/Bug-Backlog.md` for `FIX-020` only after completed/blocked evidence
- [X] T025 Stage only `FIX-020` files and create final commit `fix(FIX-020): basic-to-gold-upgrade-pending`; record commit hash/blocker in `quickstart.md`

## Dependencies and implementation

- Setup to any tests/code.
- Pre-fix UI/backend evidence before production code.
- Backend tests before implementation changes where practical.
- Implementation: provider confirmation matching/application.
- Final checks before backlog closeout and commit.

## Notes

- Do not add EF migrations or Database project changes.
- Do not add a new UI framework/page/modal.
- `customer.subscription.updated(active)` broadly without matching pending intent.
- Deploy to `platform-test.chatby.link` is owner-controlled; request deployment before post-fix external E2E if needed.
