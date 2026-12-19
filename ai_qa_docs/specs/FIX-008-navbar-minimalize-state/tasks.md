# Tasks: Status of navbar-minimalize

**Input**: design documents from `specs/FIX-008-navbar-minimalize-state/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

## Phase 1: Setup

- [x] T001 Check `docs/Bug-Backlog.md` and assign `FIX-008`
- [x] T002 Create a `specs/FIX-008-navbar-minimalize-state/spec.md`
- [x] T003 Create plan/research/data-model/contracts/quickstart/tasks for FIX-008

## Phase 2: Foundational

- [x] T004 Confirm that Database/schema/config does not change
- [x] T005 Add pre-fix Playwright UI test to `Portal.UiTests/FIX-008-navbar-minimalize-state.cs`
- [x] T006 Perform pre-fix UI run and record the result in `quickstart.md`

## Phase 3: User Story 1 - Save the folded sidebar after the transition

- [x] T007 Implement persistence `collapse_menu` in `Portal/wwwroot/js/script.js`
- [x] T008 Check that the collapsed state is restored after the transition `/Chats` -> `/ChatSessions`
- [x] T009 Check for fail-soft behavior when localStorage is not available

## Phase 4: User Story 2 - The icon matches the action of the button

- [x] T010 Replace the initial icon in `Portal/Views/Shared/_TopNavbar.cshtml` with `fa-toggle-left`
- [x] T011 Implement icon class update in `Portal/wwwroot/js/script.js` on load and click
- [x] T012 Check `fa-toggle-left` for hiding action and `fa-toggle-right` for showing action

## Final Phase

- [x] T013 Launch `dotnet build Portal/Portal.csproj`
- [x] T014 Start post-fix UI test filter `FullyQualifiedName~FIX_008_navbar_minimalize_state`
- [x] T015 Update `quickstart.md` with actual pre/post results
- [x] T016 Update `docs/Bug-Backlog.md` status after checks or explicitly leave the blocker
- [x] T017 Verify that feature-specific UI test uses `UiBrowserLauncher` and does not call `Chromium.LaunchAsync(...)` directly
- [x] T018 Check that schema compare/sync is not applicable
