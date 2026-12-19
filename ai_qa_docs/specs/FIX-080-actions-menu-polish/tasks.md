# Tasks: FIX-080 ActionsMenuButton menu polish

**Input data**: `specs/FIX-080-actions-menu-polish/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-080-actions-menu-polish`

## Phase 1: Setup

- [x] T001 Check `docs/Bug-Backlog.md`, `docs/Feature-Backlog.md` related `FB-005`, Spec Kit templates and assign next `FIX-080`.
- [x] T002 Create a branch `FIX-080-actions-menu-polish` before changing the Bug Backlog/spec/tests/production- code.
- [x] T003 Bug Backlog entry and docs in `specs/FIX-080-actions-menu-polish/`.

## Phase 2: Pre-Fix Reproduction

- [x] T004 Add Playwright UI test `Portal.UiTests/FIX-080-actions-menu-polish.cs` for `fadeIn` and aligned menu-item contract.
- [x] T005 Run pre-fix UI test with filter `FullyQualifiedName~FIX_080_actions_menu_polish` and record expected failure in `quickstart.md`.

## Phase 3: Implementation

- [x] T006 Update `Portal/Views/Shared/_ActionsMenuButton.cshtml`: use `fadeIn`, render URL/FormAction items through consistent visible button controls.
- [x] T007 Update `Portal/wwwroot/css/style.css`: apply common menu item styling regardless of form nesting and normalize button defaults.
- [x] T008 Update `Portal.UiTests/FIX-079-chat-template-actions-menu.cs` if the reusable component contract changes from link to button for `Edit`
- [x] T009 Update `docs/Portal-UI-Conventions.md` to document consistent button-based menu items

## Phase 4: Verification

- [x] T010 Launch `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- [x] T011 Launch `dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~Portal.Tests.Chats.ChatTemplate`.
- [x] T012 Run post-fix UI tests: `FIX_080_actions_menu_polish` and adjacent `FIX_079_chat_template_actions_menu`.
- [x] T013 Check for direct `Chromium.LaunchAsync` outside `UiBrowserLauncher`, Database changes and `.env.example` changes.
- [x] T014 Record the results in `quickstart.md`, close `FIX-080` in `docs/Bug-Backlog.md`.
- [x] T015 Stage only FIX-080 files and create final commit `fix(FIX-080): actions-menu-polish`.
