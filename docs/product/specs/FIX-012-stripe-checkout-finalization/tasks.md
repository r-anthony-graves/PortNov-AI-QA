# Tasks: Stripe checkout finalization

**Input**: design documents from `specs/FIX-012-stripe-checkout-finalization/`  
**Prerequisites**: plan.md, spec.md, quickstart.md

## Phase 1: Setup

- [x] T001 Check `docs/Bug-Backlog.md` and assign `FIX-012`
- [x] T002 Create a dedicated branch `FIX-012-stripe-checkout-finalization` before changes
- [x] T003 Create `specs/FIX-012-stripe-checkout-finalization/spec.md`, `plan.md`, `research.md`, `data-model.md`, `quickstart.md`, `tasks.md`

## Phase 2: Foundational

- [x] T004 Confirm that Database schema/config does not change
- [x] T005 Add pre-fix Playwright/UI regression to `Portal.UiTests/FIX-012-stripe-checkout-finalization.cs`
- [x] T006 Perform pre-fix UI run and record the result in `quickstart.md`

## Phase 3: User Story 1 - Paid checkout applies after paid provider confirmation

- [x] T007 Add backend regression test for `checkout.session.completed(payment_status=paid)` without `invoice.paid` to `Portal.Tests/Billing/FB030_SelfServiceCheckoutTests.cs`
- [x] T008 Implement paid checkout session finalization in ZZXPH0Z
- [x] T009 Verify that `customer.subscription.updated(active)` and unpaid checkout session do not apply plan assignment
- [x] T010 Check idempotency with existing `ApplyConfirmedIntentAsync` and webhook duplicate handling
- [x] T011 Check observability: provider events/logs without secrets/card data

## Final Phase

- [x] T012 Run backend regression 'dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB030"|FIX012|StripeWebhookSupportedEvents|BillingLoggingSafety"`
- [x] T013 Launch `dotnet build Portal/Portal.csproj`
- [x] T014 Check readiness `http://localhost:64921/Chats`
- [x] T015 Start post-fix UI test filter `FullyQualifiedName~FIX_012_stripe_checkout_finalization`
- [x] T016 Update `quickstart.md` with actual pre/post results
- [x] T017 Update `docs/Bug-Backlog.md` status after checks or explicitly leave the blocker
- [x] T018 Verify that the FIX-012 UI test uses `UiBrowserLauncher` and does not call `Chromium.LaunchAsync(...)` directly
- [x] T019 schema/config not applicable and no new secrets
- [x] T020 Stage only FIX-012 files and create final commit on `FIX-012-stripe-checkout-finalization`
