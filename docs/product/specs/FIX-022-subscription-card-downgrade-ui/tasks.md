# Subscription card downgrade UI labels and actions

**Input data**: Design documents from `specs/FIX-022-subscription-card-downgrade-ui/`  
**Preconditions**: plan.md, spec.md, quickstart.md

**Tests**: Fix changes billing plan card UI state, action labels and equal-height rendering. Pre-fix and post-fix UI trace via `Portal.UiTests` are mandatory.

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-022-subscription-card-downgrade-ui` before changes
- [X] T002 Add a `FIX-022` entry to `docs/Bug-Backlog.md`
- [X] T003 Create `specs/FIX-022-subscription-card-downgrade-ui/spec.md`, `plan.md`, `quickstart.md`, `tasks.md`
- [X] T004 Update `.specify/feature.json` and `AGENTS.md` to `FIX-022` plan
- [X] T005 Check UI references `UILib/ecommerce_payments.html`, `UILib/buttons.html`, `UILib/badges_labels.html`, `UILib/notifications.html`

## Phase 2: Foundational

**CRITICAL**: production files in `Portal/` must not be changed before T008 records pre-fix evidence.

- [X] T006 Study current `BillingPlanCatalogService`, `BillingPlanViewModels`, `BillingPlans/Index.cshtml` action/label rendering
- [X] T007 Add backend regression tests under `Portal.Tests/Billing` for scheduled target active and action labels
- [X] T008 Add and execute pre-fix UI test `Portal.UiTests/FIX-022-subscription-card-downgrade-ui.cs`; write result/artifact to `quickstart.md`
- [X] T009 Check that schema changes are not required

## Phase 3: User Story 1 - Scheduled downgrade visual state

- [X] T010 [US1] Add view model fields for presentation active/warning labels without changing provider state
- [X] T011 [US1] Update catalog logic so scheduled target renders `Active` and outgoing paid plan renders warning `Cancels on <Date>`
- [X] T012 [US1] Update Razor header labels and remove under-button cancellation text

## Phase 4: User Story 2 - Subscription action labels and equal heights

- [X] T013 [US2] Update action label logic: Free no button; paid plans only `Subscribe` or `Cancel Subscription`
- [X] T014 [US2] Preserve existing confirmation dialog and antiforgery POST behavior
- [X] T015 [US2] Verify equal-height cards in backend/UI assertions

## Final Phase: Polish & Cross-Cutting Concerns

- [X] T016 Run backend regression `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX022|FIX021|FB030" --no-restore`
- [X] T017 Run `dotnet build Portal/Portal.csproj --no-restore`
- [X] T018 Check readiness `http://localhost:64921/Chats`; start compose if needed
- [X] T019 Run post-fix Playwright filter `FullyQualifiedName~FIX_022_subscription_card_downgrade_ui`
- [X] T020 Check `Portal.UiTests/FIX-022-subscription-card-downgrade-ui.cs` uses `UiBrowserLauncher` and has no direct `Chromium.LaunchAsync`
- [X] T021 Verify no changes under `Database/`, `Portal/Data/ApplicationDbContext.cs`, `.env.example`
- [X] T022 Verify observability/security: no new secrets/raw Stripe payload/card data logging
- [X] T023 Update `quickstart.md` with actual results and artifacts
- [X] T024 Update `docs/Bug-Backlog.md` status after completed checks or blocker
- [X] T025 Stage only `FIX-022` files and create final commit `fix(FIX-022): subscription-card-downgrade-ui`

## Dependencies and implementation

- Setup before tests/code.
- Pre-fix UI/backend evidence before production code.
- Implementation keeps Stripe integration untouched.
- Final checks before backlog closeout and commit.

## Notes

- Do not add EF migrations or Database project changes.
- Do not add a new UI framework/page/modal.
- Scheduled target `Active` is presentation-only; entitlements still follow existing billing lifecycle.
