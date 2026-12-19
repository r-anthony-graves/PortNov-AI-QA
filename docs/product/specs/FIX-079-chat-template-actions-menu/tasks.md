# Tasks: Chat Templates Actions menu

**Input data**: `specs/FIX-079-chat-template-actions-menu/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-079-chat-template-actions-menu`

## Phase 1: Setup

- [x] T001 Create a dedicated branch `FIX-079-chat-template-actions-menu` until modified.
- [x] T002 Add Bug Backlog entry `FIX-079` to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-079-chat-template-actions-menu/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.
- [x] T004 Document reusable `ActionsMenuButton` in `docs/Portal-UI-Conventions.md`.

## Phase 2: Pre-Fix Evidence

- [x] T005 Add `Portal.UiTests/FIX-079-chat-template-actions-menu.cs` via `UiBrowserLauncher`.
- [x] T006 Run pre-fix UI test and record expected fail/diagnostic in `quickstart.md`.

## Phase 3: Implementation

- [x] T007 Add shared UI model `Portal/Models/Shared/ActionsMenuButtonViewModels.cs`.
- [x] T008 Add shared partial `Portal/Views/Shared/_ActionsMenuButton.cshtml`.
- [x] T009 Add common CSS for `ActionsMenuButton` in `Portal/wwwroot/css/style.css`.
- [x] T010 Update `Portal/Views/Chats/Index.cshtml` to replace inline `Edit`/`Delete` buttons with the shared menu.
- [x] T011 Align `UILib/menu.html` prototype naming/classes with `ActionsMenuButton`.

## Phase 4: Verification

- [x] T012 Run `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- [x] T013 Run post-fix UI test `FullyQualifiedName~FIX_079_chat_template_actions_menu`.
- [x] T014 Run source checks for direct Playwright launch, Database/env/schema changes and whitespace.
- [x] T015 Record post-fix evidence in `quickstart.md`.
- [x] T016 Close `FIX-079` in `docs/Bug-Backlog.md` only after checks pass or document blockers.
- [ ] T017 Stage only FIX-079 files and commit `fix(FIX-079): chat-template-actions-menu`.
