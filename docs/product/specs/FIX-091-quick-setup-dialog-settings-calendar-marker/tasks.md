# FIX-091 Quick Setup Dialog Settings calendar marker

**Input data**: `specs/FIX-091-quick-setup-dialog-settings-calendar-marker/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-091-quick-setup-dialog-settings-calendar-marker`

## Phase 1: Setup

- [x] T001 Check bugfix scope and associated backlog item `FB-071` in `docs/Feature-Backlog.md`
- [x] T002 Create a dedicated git branch `FIX-091-quick-setup-dialog-settings-calendar-marker` before changing the backlog/spec/tests/production- code
- [x] T003 Add an open `FIX-091` entry to `docs/Bug-Backlog.md`
- [x] T004 Create a `specs/FIX-091-quick-setup-dialog-settings-calendar-marker/spec.md`
- [x] T005 Create a `specs/FIX-091-quick-setup-dialog-settings-calendar-marker/plan.md`
- [x] T006 Update `AGENTS.md` pointer to current FIX plan

## Phase 2: Pre-Fix Reproduction

- [x] T007 Add Playwright UI regression `Portal.UiTests/FIX-091-quick-setup-dialog-settings-calendar-marker.cs` using `UiBrowserLauncher`
- [x] T008 Run pre-fix UI test with `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_091_quick_setup_dialog_settings_calendar_marker`
- [x] T009 Record pre-fix fail/diagnostic result in `specs/FIX-091-quick-setup-dialog-settings-calendar-marker/quickstart.md`

## Phase 3: Implementation

- [x] T010 Update `QuickSetupCalendarIntentDetector`: parse `### Dialog Settings ###` JSON and use `calendar_required` before keyword fallback
- [x] T011 Update selected-template and custom-description orchestration so explicit marker overrides ZZXPH0Z intention
- [x] T012 `QuickSetupPromptBuilder` instructions for generated prompts to include `Dialog Settings`
- [x] T013 Seeded System Templates and `ChatTemplateDefaults.SystemPrompt` with `calendar_required`
- [x] T014 Add focused backend tests for marker false/true and default/seed alignment

## Final phase.

- [x] T015 Perform `dotnet build Portal/Portal.csproj --no-restore`
- [x] T016 Perform `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore`
- [x] T017 Start focused backend tests for Quick Setup/Dialog Settings/default prompt alignment
- [x] T018 Start post-fix UI test `FullyQualifiedName~FIX_091_quick_setup_dialog_settings_calendar_marker`
- [x] T019 browser launch contract: no direct `playwright.Chromium.LaunchAsync(...)` outside `Portal.UiTests/UiBrowserLauncher.cs`
- [x] T020 Database seed-only/no schema object changes and no env template changes
- [x] T021 Check out `git diff --check`
- [x] T022 Update `quickstart.md` with actual post-fix checks results
- [x] T023 Close `FIX-091` in `docs/Bug-Backlog.md` after successful inspections
- [x] T024 Stage only FIX-091 files and create commit `fix(FIX-091): quick setup dialog settings calendar marker`
