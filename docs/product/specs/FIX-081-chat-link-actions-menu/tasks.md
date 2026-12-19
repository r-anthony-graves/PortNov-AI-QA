# Tasks: FIX-081 Chat Template Links actions menu

**Input data**: `specs/FIX-081-chat-link-actions-menu/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-081-chat-link-actions-menu`

## Phase 1: Setup

- [x] T001 Check Bug Backlog, Feature Backlog `FB-006`, Spec Kit templates and assign `FIX-081`.
- [x] T002 Create branch `FIX-081-chat-link-actions-menu` before changing files.
- [x] T003 Add Bug Backlog entry and `specs/FIX-081-chat-link-actions-menu/` docs.

## Phase 2: Pre-Fix Reproduction

- [x] T004 Add Playwright UI test `Portal.UiTests/FIX-081-chat-link-actions-menu.cs`.
- [x] T005 Run pre-fix UI test filter `FullyQualifiedName~FIX_081_chat_link_actions_menu` and record expected failure.

## Phase 3: Implementation

- [x] T006 Extend `ActionsMenuButtonItemViewModel` and `_ActionsMenuButton.cshtml` for generic client buttons, disabled state and custom attributes.
- [x] T007 Replace Links tab `.chat-link-actions-grid` with shared `ActionsMenuButton`.
- [x] T008 Update adjacent UI tests that click hidden moved actions to open the dropdown first.

## Phase 4: Verification

- [x] T009 Run `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- [x] T010 Run focused `Portal.Tests` for chat links/chats.
- [x] T011 Run post-fix UI test `FIX_081_chat_link_actions_menu` and selected adjacent Links action UI tests.
- [x] T012 Run scope checks: direct browser launch, Database diff, `.env.example`, `git diff --check`.
- [x] T013 Record results in `quickstart.md` and close `FIX-081` in `docs/Bug-Backlog.md`.
- [x] T014 Stage only FIX-081 files and commit `fix(FIX-081): chat-link-actions-menu`.
