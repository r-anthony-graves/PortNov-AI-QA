# Tasks: Navigation labels and Dashboard

**Input**: design documents from `specs/FIX-009-navigation-labels-dashboard/`
**Prerequisites**: plan.md, spec.md, quickstart.md

## Phase 1: Setup

- [x] T001 Check `docs/Bug-Backlog.md` and assign `FIX-009`
- [x] T002 Create a dedicated branch `FIX-009-navigation-labels-dashboard` before changes
- [x] T003 Create `specs/FIX-009-navigation-labels-dashboard/spec.md`, `plan.md`, `quickstart.md`, `tasks.md`

## Phase 2: Foundational

- [x] T004 Confirm that Database/schema/config does not change
- [x] T005 Add pre-fix Playwright UI test to `Portal.UiTests/FIX-009-navigation-labels-dashboard.cs`
- [x] T006 Perform pre-fix UI run and record the result in `quickstart.md`

## Phase 3: User Story 1 - Agreed sidebar labels/icons

- [x] T007 Update labels/icons to `Portal/Views/Shared/_Navigation.cshtml`
- [x] T008 Add `Dashboard` to `Portal/Views/Shared/_Navigation.cshtml`
- [x] T009 Update adjacent UI tests that click old `Sessions` sidebar label

## Phase 4: User Story 2 - Home screen becomes Dashboard

- [x] T010 Replace seed content in `Portal/Views/Home/Main.cshtml` with title `Dashboard` in existing style
- [x] T011 Check that `INSPINIA .NET Core 3.0 Seed Project` is no longer displayed

## Final Phase

- [x] T012 Launch `dotnet build Portal/Portal.csproj`
- [x] T013 Start post-fix UI test filter `FullyQualifiedName~FIX_009_navigation_labels_dashboard`
- [x] T014 If necessary, run adjacent UI tests for sidebar link rename
- [x] T015 Update `quickstart.md` with actual pre/post results
- [x] T016 Update `docs/Bug-Backlog.md` status after checks or explicitly leave the blocker
- [x] T017 Verify that feature-specific UI test uses `UiBrowserLauncher` and does not call `Chromium.LaunchAsync(...)` directly
- [x] T018 Check that schema compare/sync is not applicable
- [x] T019 Stage only FIX-009 files and create final commit on `FIX-009-navigation-labels-dashboard`
