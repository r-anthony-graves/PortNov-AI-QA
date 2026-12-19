# Tasks: FIX-028 Restore plan card seed data

**Input data**: `specs/FIX-028-restore-plan-card-seed/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-028-restore-plan-card-seed`

**Tests**: mandatory pre/post `Portal.UiTests` trace plus backend seed checks.

## Phase 1: Setup

- [X] T001 Register `FIX-028` in `docs/Bug-Backlog.md`
- [X] T002 Create `specs/FIX-028-restore-plan-card-seed/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`
- [X] T003 Update `.specify/feature.json` and `AGENTS.md` for current fix context

## Phase 2: Pre-Fix Evidence

- [X] T004 Add `Portal.UiTests/FIX-028-restore-plan-card-seed.cs` with diagnostics for destructive FB-042 seed behavior
- [X] T005 Run pre-fix UI test filter `FullyQualifiedName~FIX_028_restore_plan_card_seed` and record expected failure in quickstart

## Phase 3: Implementation

- [X] T006 Update `Portal.UiTests/FB-042-rename-plan-tiers.cs` to stop overwriting Stripe provider settings
- [X] T007 Update `Portal.UiTests/FB-042-rename-plan-tiers.cs` to preserve existing Stripe price ids
- [X] T008 Update `Portal.UiTests/FB-042-rename-plan-tiers.cs` to seed full canonical limits and capabilities
- [X] T009 Update `Database/dbo/PostDeployment/SeedSettings.sql` so provider settings preserve existing values
- [X] T010 Update `Database/dbo/PostDeployment/SeedSettings.sql` so active visible conflicts fail, but hidden legacy rows do not block canonical repair
- [X] T011 Update backend/static tests in `Portal.Tests/Billing/FB042_PlanRenameSeedTests.cs`
- [X] T021 Update requested capability matrix so Free includes event email notifications, Business includes chat branding, and event-email fallback matches seed
- [X] T022 Update `BillingPlanCatalogService` and `BillingPlans/Index.cshtml` so cards render `$0`, requested capability labels/order and colored larger plan headers
- [X] T023 Update backend and UI regression coverage for requested card price, capability labels/order, header colors and mobile overflow

## Phase 4: Verification

- [X] T012 Run backend seed tests
- [X] T013 Run `dotnet build Portal/Portal.csproj --no-restore`
- [X] T014 Run `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore`
- [X] T015 Run post-fix `Portal.UiTests` FIX-028 filter
- [X] T016 Run FB-042 UI regression filter
- [X] T017 Record results and any local DB repair notes in quickstart
- [X] T024 Run updated backend/static/card tests after tariff-card continuation
- [X] T025 Run updated FB-042 browser UI regression after no-cache Portal container rebuild

## Phase 5: Closeout

- [X] T018 Update Bug Backlog `FIX-028` to `[x]` after verification
- [X] T019 Verify no direct `playwright.Chromium.LaunchAsync(...)` calls in feature-specific tests
- [X] T020 Stage only FIX-028 files and commit on `FIX-028-restore-plan-card-seed`
