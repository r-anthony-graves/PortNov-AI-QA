# Scheduled subscription cancellation blocks plan selection

**Input data**: Design documents from `specs/FIX-021-subscription-cancel-scheduled/`  
**Preconditions**: plan.md, spec.md, quickstart.md

**Tests**: mandatory because fix changes billing service branching, plan card UI state and user-visiblesubscription actions. Pre-fix and post-fix UI trace via `Portal.UiTests` are mandatory; external `platform-test.chatby.link` can be usedas diagnostic stand.

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-021-subscription-cancel-scheduled` before changes
- [X] T002 Add a `FIX-021` entry to `docs/Bug-Backlog.md`
- [X] T003 Create `specs/FIX-021-subscription-cancel-scheduled/spec.md`, `plan.md`, `quickstart.md`, `tasks.md`
- [X] T004 Update `.specify/feature.json` and `AGENTS.md` to `FIX-021` plan
- [X] T005 Check UI references `UILib/ecommerce_payments.html`, `UILib/buttons.html`, `UILib/badges_labels.html`, `UILib/notifications.html`

## Phase 2: Foundational

**CRITICAL**: production files in `Portal/` must not be changed before T007 records pre-fix evidence.

- [X] T006 Add pre-fix UI test scaffold to `Portal.UiTests/FIX-021-subscription-cancel-scheduled.cs` with browser launch via `Portal.UiTests/UiBrowserLauncher.cs`
- [X] T007 Perform pre-fix UI/backend diagnostic for scheduled cancellation state and record the result in `quickstart.md`
- [X] T008 Add backend regression tests under `Portal.Tests/Billing` for FIX-021
- [X] T009 Check that schema changes are not required

## Phase 3: User Story 1 - Scheduled cancellation is visible

- [X] T010 [US1] Add backend/UI assertion: current paid card receives and renders `Cancels on <Date>`
- [X] T011 [US1] Billing plan view model/catalog service to expose scheduled cancellation date
- [X] T012 [ZUS1] Update `/Billing/Plans` Razor card markup/style for centered orange `Cancels on <Date>` under `Current plan`

## Phase 4: User Story 2 - Gold remains selectable after Free cancellation

- [X] T013 [US2] Add backend test: scheduled paid-to-free cancellation does not block selecting Gold
- [X] T014 [US2] Billing pending/blocking logic so confirmed scheduled cancellation is not treated as unresolved provider pending for paid target plan
- [X] T015 [US2] Check no regression for `FreeToPaidCheckout`, `PaidUpgrade`, payment failure and existing scheduled downgrade boundaries
- [X] T016 [US2] Check Debug Panel/Serilog details on absence of misleading pending message and absence of secrets/raw Stripe payload/card data

## Final Phase: Polish & Cross-Cutting Concerns

- [X] T017 Run backend regression 'dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX021"|FB030|FIX020|FIX017" and record the result in "quickstart.md"
- [X] T018 Perform `dotnet build Portal/Portal.csproj` and record the result
- [X] T019 Check readiness `http://localhost:64921/Chats`; if not locally available, use compose or write blocker
- [X] T020 Re-run post-fix Playwright UI filter `FullyQualifiedName~FIX_021_subscription_cancel_scheduled` and write pass/blocker
- [ ] T021 If you need external E2E, request owner deployment to `platform-test.chatby.link`, then run FIX-021 diagnostic against stand.
- [X] T022 Check `Portal.UiTests/FIX-021-subscription-cancel-scheduled.cs` for use of `UiBrowserLauncher` and no direct `Chromium.LaunchAsync`
- [X] T023 Check no changes under `Database/`, `Portal/Data/ApplicationDbContext.cs`, `.env.example`
- [ ] T024 Update `docs/Bug-Backlog.md` for `FIX-021` only after completed/blocked evidence
- [X] T025 Stage only `FIX-021` files and create final commit `fix(FIX-021): subscription-cancel-scheduled`; record commit hash/blocker in `quickstart.md`

## Continuation: 2026-05-24 Basic -> Free and Gold -> Basic label regression

- [X] T026 Update spec/plan/backlog for continuation report: Basic -> Free and Gold -> Basic must show orange period-end label after `customer.subscription.updated`
- [X] T027 Update backend FIX-021 tests to reproduce post-webhook target-plan subscription state for Basic -> Free and scheduled Gold -> Basic
- [X] T028 Update `Portal.UiTests/FIX-021-subscription-cancel-scheduled.cs` to verify both Basic -> Free and Gold -> Basic orange labels through `UiBrowserLauncher`
- [X] T029 Run pre-fix backend/UI diagnostic and record expected fail in `quickstart.md`
- [X] T030 Implement minimal catalog resolution fix using active scheduled intent for current assignment and preserve narrow pending blockers
- [X] T031 Run post-fix backend regression `FIX021|FB030|FIX020|FIX017`, `dotnet build Portal/Portal.csproj`, and UI filter
- [X] T032 Update `quickstart.md`, no-schema/security checks, Bug Backlog status/blocker, and create a continuation commit on `FIX-021-subscription-cancel-scheduled`

## Dependencies and implementation

- Setup to any tests/code.
- Pre-fix UI/backend evidence before production code.
- Backend tests before implementation changes where practical.
- Implementation: scheduled cancellation state, view model rendering, pending blocker exception for Gold.
- Final checks before backlog closeout and commit.

## Notes

- Do not add EF migrations or Database project changes.
- Do not add a new UI framework/page/modal.
- Do not convert all pending changes to retryable/selectable; the resolution must be narrow for confirmed scheduled cancellation.
- Deploy to `platform-test.chatby.link` is owner-controlled; request deployment before post-fix external E2E if needed.
