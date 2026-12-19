# Tasks: FIX-057 User Templates table

## Setup

- [x] T001 Create dedicated branch `FIX-057-user-template-table`.
- [x] T002 Add `docs/Bug-Backlog.md` item for `FIX-057`.
- [x] T003 Create `spec.md`, `plan.md`, `quickstart.md`, and `tasks.md`.

## Pre-Fix Evidence

- [x] T004 Add `Portal.UiTests/FIX-057-user-template-table.cs` for the requested table/no-select/row-delete behavior.
- [x] T005 Run pre-fix UI command and record expected failure in `quickstart.md`.

## Implementation

- [x] T006 Replace the `User Templates` select in `Portal/Views/Chats/_Editor.cshtml` with a no-header table/list inside a 350px scroll container.
- [x] T007 Update `Portal/wwwroot/js/chat-template-editor.js` selection/render/delete logic for table rows while preserving existing endpoints and confirmation text.
- [x] T008 Update `Portal/wwwroot/css/style.css` for fixed height, scroll behavior, selected rows, compact delete button, and mobile layout.
- [x] T009 Update `Portal.UiTests/FB-060-system-user-templates.cs` to use table row selection and row delete.

## Verification

- [x] T010 Run `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T011 Run relevant `Portal.Tests` for FB-060/ChatTemplate behavior.
- [x] T012 Run post-fix `FIX_057_user_template_table` UI test.
- [x] T013 Run adjacent `FB_060_system_user_templates` UI regression.
- [x] T014 Verify no direct Playwright launch outside `UiBrowserLauncher.cs`.
- [x] T015 Verify no Database/env/schema changes.
- [x] T016 Update `quickstart.md` with pre/post evidence.
- [x] T017 Close `FIX-057` in `docs/Bug-Backlog.md` only after required checks.
- [x] T018 Stage only FIX-057 files and commit `fix(FIX-057): user-template-table`.
