# FIX-018 payment provider redirection confirmation

**Input data**: `specs/FIX-018-payment-provider-redirection-confirmation/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-018-payment-provider-redirection-confirmation`

## Phase 1: Setup

- [x] T001 Create a dedicated branch `FIX-018-payment-provider-redirection-confirmation`.
- [x] T002 Add `FIX-018` to `docs/Bug-Backlog.md`.
- [x] T003 Create spec/plan/quickstart/tasks in `specs/FIX-018-payment-provider-redirection-confirmation/`.

## Phase 2: Pre-fix reproduction

- [x] T004 Add `Portal.UiTests/FIX-018-payment-provider-redirection-confirmation.cs` with regression for paid confirmation plan dialog via `UiBrowserLauncher`.
- [x] T005 Run the pre-fix UI test and write fail/diagnostics to `quickstart.md`.

## Phase 3: Implementation

- [x] T006 Update billing plan card view model/service so that `FreeToPaidCheckout` and `PaidUpgrade` have title `Payment provider redirection` and Stripe redirect body copy.
- [x] T007 Update `Portal/Views/BillingPlans/Index.cshtml` to take confirmation title from view model
- [x] T008 Add backend regression to `Portal.Tests/Billing/FB030_SelfServiceCheckoutTests.cs`.

## Phase 4: Verification and closeout

- [x] T009 Run 'dotnet test Portal.Tests/Portal.Tests.csproj --filter' FB030|FIX018"`.
- [x] T010 Launch `dotnet build Portal/Portal.csproj`.
- [x] T011 Start post-fix UI test `FullyQualifiedName~FIX_018_payment_provider_redirection_confirmation`.
- [x] T012 Check out the no-schema/config/security impact.
- [x] T013 Update `quickstart.md` with actual results.
- [x] T014 Close `FIX-018` in `docs/Bug-Backlog.md`.
- [ ] T015 Stage only FIX-018 files and commit `fix(FIX-018): payment-provider-redirection-confirmation`.
