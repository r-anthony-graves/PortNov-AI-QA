# Tasks: Subscription settings UI cleanup

**Input**: design documents from `specs/FIX-013-subscription-settings-ui/`  
**Prerequisites**: spec.md, plan.md, research.md, data-model.md, quickstart.md

## Phase 1: Setup

- [x] T001 Check `docs/Bug-Backlog.md` and assign `FIX-013`
- [x] T002 Create a dedicated branch `FIX-013-subscription-settings-ui` before changes
- [x] T003 Create `specs/FIX-013-subscription-settings-ui/spec.md`, `plan.md`, `research.md`, `data-model.md`, `quickstart.md`, `tasks.md`

## Phase 2: Foundational

- [x] T004 Add a `FIX-013` entry to `docs/Bug-Backlog.md`
- [x] T005 Add pre-fix UI regression `Portal.UiTests/FIX-013-subscription-settings-ui.cs`
- [x] T006 Perform pre-fix UI run and record the result in `quickstart.md`
- [x] T007 Verify that the UI test uses `UiBrowserLauncher` and does not call Playwright launch directly

## Phase 3: User Story 1 - Subscription lives in User Settings

- [x] T008 Update `_Navigation.cshtml`: remove sidebar `Billing Plans`, add dropdown link `Subscription`
- [x] T009 Update billing page title/heading/breadcrumb on `Subscription`
- [x] T010 Update existing FB-030 UI regression to new navigation contract

## Phase 4: User Story 2 - Catalog shows only useful subscription cards

- [x] T011 Add `Plan.IsVisible` to EF model and `ApplicationDbContext`
- [x] T012 Update `Database/dbo/Tables/Plans.sql` and `SeedSettings.sql` with visible/backfill
- [x] T013 Catalog plans by active visible state
- [x] T014 Ban checkout start for hidden plans
- [x] T015 Current billing and checkout panels from billing page markup
- [x] T015A Line up rendered height fare cards and cover that UI assertion

## Phase 5: User Story 3 - Free current fallback

- [x] T016 Backend regression for free current fallback without active assignment
- [x] T017 Free fallback in `BillingPlanCatalogService`
- [x] T018 Backend regression for hidden plan filtering/selectability

## Final Phase

- [x] T019 Run backend regression 'dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB030"|FIX013|SettingsDbMapping"`
- [x] T020 Launch `dotnet build Portal/Portal.csproj`
- [x] T021 Check readiness `http://localhost:64921/Chats`
- [x] T022 Start post-fix UI test filter `FullyQualifiedName~FIX_013_subscription_settings_ui`
- [x] T023 Update `quickstart.md` with actual pre/post results
- [x] T024 Update `docs/Bug-Backlog.md` status after checks or fix blocker
- [x] T025 Check out the schema/config/no-secret impact
- [x] T026 Stage only FIX-013 files and create final commit on `FIX-013-subscription-settings-ui`
