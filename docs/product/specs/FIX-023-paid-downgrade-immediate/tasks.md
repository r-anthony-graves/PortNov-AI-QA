# Tasks: Paid downgrade applies immediately

**Input data**: Design documents from `specs/FIX-023-paid-downgrade-immediate/`
**Preconditions**: spec.md, plan.md, quickstart.md

**Tests**: Fix changes billing lifecycle branches and user-visible subscription state. Pre-fix and post-fix UI trace via `Portal.UiTests` are mandatory.

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-023-paid-downgrade-immediate` before changes
- [X] T002 Add a `FIX-023` entry to `docs/Bug-Backlog.md`
- [X] T003 Create `specs/FIX-023-paid-downgrade-immediate/spec.md`, `plan.md`, `quickstart.md`, `tasks.md`
- [X] T004 Update `.specify/feature.json` and `AGENTS.md` to `FIX-023` plan
- [X] T005 Check UI references `UILib/ecommerce_payments.html`, `UILib/buttons.html`, `UILib/badges_labels.html`

## Phase 2: Foundational

**CRITICAL**: production files in `Portal/` must not be changed before T009 records pre-fix evidence.

- [X] T006 `BillingCheckoutIntentService`, `StripeSubscriptionChangeService`, webhook processor and catalog logic blocking
- [X] T007 Add backend regression tests under `Portal.Tests/Billing` for Gold -> Basic immediate and Gold -> Basic -> Free chain
- [X] T008 Add UI regression `Portal.UiTests/FIX-023-paid-downgrade-immediate.cs` using `UiBrowserLauncher`
- [X] T009 Run pre-fix UI run and record result/artifact in `quickstart.md`
- [X] T010 Check that schema changes are not required

## Phase 3: User Story 1 - Gold to Basic applies immediately

- [X] T011 [US1] Change paid downgrade timing so Gold -> Basic does not become `ScheduledDowngrade`
- [X] T012 [US1] Ensure provider confirmation applies Basic assignment after Gold -> Basic
- [X] T013 [US1] Ensure catalog/UI no longer shows Gold `Cancels on ...` after confirmed Gold -> Basic

## Phase 4: User Story 2 - Gold -> Basic -> Free chain works

- [X] T014 [US2] Keep paid-to-Free as period-end scheduled cancellation
- [X] T015 [US2] Ensure confirmed Basic can schedule Basic -> Free without old Gold pending blocker
- [X] T016 [US2] Verify duplicate Free cancellation remains blocked

## Final Phase: Polish & Cross-Cutting Concerns

- [X] T017 Run backend regression `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX023|FIX020|FIX021|FIX022|FB030|FIX017"`
- [X] T018 Run `dotnet build Portal/Portal.csproj --no-restore`
- [X] T019 Check readiness `http://localhost:64921/Chats`; start compose if needed
- [X] T020 Run post-fix Playwright filter `FullyQualifiedName~FIX_023_paid_downgrade_immediate`
- [X] T021 Check UI test uses `UiBrowserLauncher` and no direct `Chromium.LaunchAsync`
- [X] T022 Verify no changes under `Database/`, `Portal/Data/ApplicationDbContext.cs`, `.env.example`
- [X] T023 Verify observability/security: no new secrets/raw Stripe payload/card data logging
- [X] T024 Update `quickstart.md` with actual results and artifacts
- [X] T025 Update `docs/Bug-Backlog.md` status after completed checks or blocker
- [X] T026 Stage only `FIX-023` files and create final commit `fix(FIX-023): paid-downgrade-immediate`

## Dependencies and implementation

- Setup before tests/code.
- Pre-fix UI evidence before production code.
- Implementation must not regress Free -> paid checkout or paid upgrade.
- Final checks before backlog closeout and commit.

## Notes

- Do not add EF migrations or Database project changes.
- Do not add a new UI framework/page/modal.
- Paid-to-paid downgrade immediate means provider-confirmed immediate assignment, not local-only assignment before Stripe confirms.
