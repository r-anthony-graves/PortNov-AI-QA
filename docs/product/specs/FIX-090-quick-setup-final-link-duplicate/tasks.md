# Tasks: FIX-090 Quick Setup final link duplicate

**Input data**: `specs/FIX-090-quick-setup-final-link-duplicate/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-090-quick-setup-final-link-duplicate`

## Phase 1: Setup

- [x] T001 Check bugfix scope and associated backlog item `FB-071` in `docs/Feature-Backlog.md`
- [x] T002 Create a dedicated git branch `FIX-090-quick-setup-final-link-duplicate` before changing the backlog/spec/tests/production- code
- [x] T003 Add an open `FIX-090` entry to `docs/Bug-Backlog.md`
- [x] T004 Create a `specs/FIX-090-quick-setup-final-link-duplicate/spec.md`
- [x] T005 Create a `specs/FIX-090-quick-setup-final-link-duplicate/plan.md`
- [x] T006 Update `AGENTS.md` pointer to current FIX plan

## Phase 2: Pre-Fix Reproduction

- [x] T007 Add Playwright UI regression `Portal.UiTests/FIX-090-quick-setup-final-link-duplicate.cs` using `UiBrowserLauncher`
- [x] T008 Run pre-fix UI test with `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_090_quick_setup_final_link_duplicate`
- [x] T009 Record pre-fix fail/diagnostic result in `specs/FIX-090-quick-setup-final-link-duplicate/quickstart.md`

## Phase 3: Implementation

- [x] T010 `Portal/wwwroot/js/quick-setup.js`: render `FinalLink` body with anchor and skip `publicUrl` fallback when final message was rendered
- [x] T011 Completed fallback with `publicUrl` and no `FinalLink` still renders once

## Final phase.

- [x] T012 Perform `dotnet build Portal/Portal.csproj --no-restore`
- [x] T013 Perform `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore`
- [x] T014 Start post-fix UI test `FullyQualifiedName~FIX_090_quick_setup_final_link_duplicate`
- [x] T015 browser launch contract: no direct `playwright.Chromium.LaunchAsync(...)` outside `Portal.UiTests/UiBrowserLauncher.cs`
- [x] T016 Database schema changes and env template changes
- [x] T017 Check out `git diff --check`
- [x] T018 Update `quickstart.md` with actual post-fix checks results
- [x] T019 Close `FIX-090` in `docs/Bug-Backlog.md` after successful inspections
- [x] T020 Stage only FIX-090 files and create commit `fix(FIX-090): quick setup final link duplicate`
