# Tasks: FIX-092 Quick Setup no opening/completion messages

**Input data**: `specs/FIX-092-quick-setup-no-opening-completion/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-092-quick-setup-no-opening-completion`

## Phase 1: Setup

- [x] T001 Check bugfix scope and associated backlog item `FB-071` in `docs/Feature-Backlog.md`
- [x] T002 Create a dedicated git branch `FIX-092-quick-setup-no-opening-completion` before changing the backlog/spec/tests/production- code
- [x] T003 Add an open `FIX-092` entry to `docs/Bug-Backlog.md`
- [x] T004 Create a `specs/FIX-092-quick-setup-no-opening-completion/spec.md`
- [x] T005 Create a `specs/FIX-092-quick-setup-no-opening-completion/plan.md`
- [x] T006 Update `AGENTS.md` pointer to current FIX plan

## Phase 2: Pre-Fix Reproduction

- [x] T007 Add Playwright UI regression `Portal.UiTests/FIX-092-quick-setup-no-opening-completion.cs` using `UiBrowserLauncher`
- [x] T008 Run pre-fix UI test with `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_092_quick_setup_no_opening_completion`
- [x] T009 Record pre-fix fail/diagnostic result in `specs/FIX-092-quick-setup-no-opening-completion/quickstart.md`

## Phase 3: Implementation

- [x] T010 Update selected-template draft so Bot-initiated Quick Setup templates leave opening/completion messages empty
- [x] T011 So custom Bot-initiated model drafts ignore returned opening/completion messages
- [x] T012 Update finalizer normalization so stale Bot-initiated draft JSON cannot persist opening/completion messages
- [x] T013 Quick Setup prompt instructions/schema expectations for Bot drafts
- [x] T014 Add/update focused backend tests for selected-template, parser and finalizer behavior

## Final phase.

- [x] T015 Perform `dotnet build Portal/Portal.csproj --no-restore`
- [x] T016 Perform `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore`
- [x] T017 Start focused backend Quick Setup tests
- [x] T018 Start post-fix UI test `FullyQualifiedName~FIX_092_quick_setup_no_opening_completion`
- [x] T019 browser launch contract: no direct `playwright.Chromium.LaunchAsync(...)` outside `Portal.UiTests/UiBrowserLauncher.cs`
- [x] T020 Check no Database/env schema/config changes
- [x] T021 Check out `git diff --check`
- [x] T022 Update `quickstart.md` with actual post-fix checks results
- [x] T023 Close `FIX-092` in `docs/Bug-Backlog.md` after successful inspections
- [x] T024 Stage only FIX-092 files and create commit `fix(FIX-092): quick setup no opening completion`
