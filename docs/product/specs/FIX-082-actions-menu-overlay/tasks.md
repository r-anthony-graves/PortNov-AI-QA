# Tasks: FIX-082 ActionsMenuButton dropdown overlay

**Input data**: `specs/FIX-082-actions-menu-overlay/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-082-actions-menu-overlay`

## Phase 1: Setup

- [x] T001 Check Bug Backlog, Feature Backlog ZZXPH0ZZ/ZZXPH1ZZ, Spec Kit templates and assign `FIX-082`.
- [x] T002 Create branch `FIX-082-actions-menu-overlay` before changing files.
- [x] T003 Add Bug Backlog entry and `specs/FIX-082-actions-menu-overlay/` docs.

## Phase 2: Pre-Fix Reproduction

- [x] T004 Add Playwright UI test `Portal.UiTests/FIX-082-actions-menu-overlay.cs`.
- [x] T005 Run pre-fix UI test filter `FullyQualifiedName~FIX_082_actions_menu_overlay` and record expected failure.

## Phase 3: Implementation

- [x] T006 Update shared `ActionsMenuButton` markup/CSS for overlay positioning contract.
- [x] T007 Add common JS behavior in `Portal/wwwroot/js/script.js` to move/reposition/restore the menu.
- [x] T008 Update adjacent `ActionsMenuButton` UI tests if selectors need to account for body-level overlay.

## Phase 4: Verification

- [x] T009 Run `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- [x] T010 Run focused `Portal.Tests` where relevant.
- [x] T011 Run post-fix UI test `FIX_082_actions_menu_overlay` and adjacent menu UI tests.
- [x] T012 Run scope checks: direct browser launch, Database diff, `.env.example`, `git diff --check`.
- [x] T013 Record results in `quickstart.md` and close `FIX-082` in `docs/Bug-Backlog.md`.
- [x] T014 Stage only FIX-082 files and commit `fix(FIX-082): actions-menu-overlay`.
