# Tasks: FIX-069 Usage limit descriptions

**Input data**: `specs/FIX-069-usage-limit-descriptions/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-069-usage-limit-descriptions`

## Phase 1: Setup

- [x] T001 Create a dedicated branch `FIX-069-usage-limit-descriptions` before changing the Bug Backlog/spec/tests/production- code.
- [x] T002 Add a `FIX-069` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-069-usage-limit-descriptions/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.
- [x] T004 Update `.specify/feature.json` and ZZXPH1Z current plan pointer.

## Phase 2: Pre-fix UI reproduction

- [x] T005 Add `Portal.UiTests/FIX-069-usage-limit-descriptions.cs` via `UiBrowserLauncher`.
- [x] T006 Check readiness `http://localhost:64921/Chats`; if necessary, raise compose or documented local fallback.
- [x] T007 Run pre-fix UI filter `FullyQualifiedName~FIX_069_usage_limit_descriptions` and record expected fail/diagnostic in `quickstart.md`.

## Phase 3: Implementation

- [x] T008 Add approved display names/descriptions fallback in `Portal/Services/Usage/UsageLimitMetadata.cs`.
- [x] T009 Apply description fallback in `Portal/Services/Usage/UsageLimitOverviewService.cs` without changing usage/quota calculations.
- [x] T010 Remove visible `row.Key` rendering from `Portal/Views/Usage/Index.cshtml` while preserving `data-quota-key`.
- [x] T011 `Database/dbo/PostDeployment/SeedSettings.sql` Usage display metadata descriptions and add known capability display rows.
- [x] T012 Update `Portal.Tests/Usage/UsageLimitTestData.cs` test display metadata seed.
- [x] T013 Add/update focused backend assertions in `Portal.Tests/Usage/UsageLimitOverviewServiceTests.cs`.

## Phase 4: Verification

- [x] T014 Start focused backend tests with `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter UsageLimitOverviewServiceTests`.
- [x] T015 Launch `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-069-build/out`.
- [x] T016 Run post-fix UI filter `FullyQualifiedName~FIX_069_usage_limit_descriptions` and record pass in `quickstart.md`.
- [x] T017 Check browser launch contract scan for direct `Chromium.LaunchAsync` in the new test.
- [x] T018 Confirm no schema/env-template changes except approved post-deploy seed copy.
- [x] T019 Check out `git diff --check`.

## Phase 5: Closeout

- [x] T020 `docs/Bug-Backlog.md` `FIX-069` to `[x]` with final evidence after checks.
- [x] T021 Stage only FIX-069 files and create final commit `fix(FIX-069): usage limit descriptions`.
