# Tasks: FIX-063 Chat link edit modal

**Input data**: `specs/FIX-063-chat-link-edit-modal/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-063-chat-link-edit-modal`

## Phase 1: Setup

- [x] T001 Check Bug Backlog/specs and assign `FIX-063`.
- [x] T002 Create branch `FIX-063-chat-link-edit-modal` before FIX-063 edits.
- [x] T003 Add open Bug Backlog entry `FIX-063` to `docs/Bug-Backlog.md`.
- [x] T004 Create `specs/FIX-063-chat-link-edit-modal/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.
- [x] T005 Update `AGENTS.md` plan pointer to `specs/FIX-063-chat-link-edit-modal/plan.md`.
- [x] T006 Existing unrelated dirty `_LinksTab.cshtml` changes as preserved and avoided reverting them.

## Phase 2: Pre-fix UI evidence

- [x] T007 Add pre-fix Playwright regression to `Portal.UiTests/FIX-063-chat-link-edit-modal.cs` using `UiBrowserLauncher`.
- [x] T008 Check readiness `http://localhost:64921/Chats`; Docker daemon unavailable, Portal raised fallback `dotnet run --project Portal/Portal.csproj --no-launch-profile`.
- [x] T009 Run pre-fix UI test `FullyQualifiedName~FIX_063_chat_link_edit_modal` and record expected failing diagnostic in `quickstart.md`.

## Phase 3: Implementation

- [x] T010 `Edit Link` action from collapse target to modal target while preserving icon/color.
- [x] T011 Transfer existing `UpdateLink` form from inline expanded table row into Bootstrap/INSPINIA modal dialog per link.
- [x] T012 Delete the inline `tr#edit-link-{id}.collapse` markup.
- [x] T013 UI tests whose selectors depend on old collapse target.

## Phase 4: Verification and closeout

- [x] T014 Run post-fix UI test `FullyQualifiedName~FIX_063_chat_link_edit_modal` and record pass in `quickstart.md`.
- [x] T015 Run relevant adjacent links UI checks where compatible with current working tree.
- [x] T016 Start focused `Portal.Tests` ChatLink/QR backend checks.
- [x] T017 App build for `Portal/Portal.csproj` with temp artifacts path.
- [x] T018 Static check: no direct `Chromium.LaunchAsync(...)` in feature tests, no native alert/confirm in changed Links markup, no Database/env changes.
- [x] T019 Close `docs/Bug-Backlog.md` item `FIX-063` after successful checks.
- [x] T020 Stage only FIX-063 files/hunks and create final commit `fix(FIX-063): chat-link-edit-modal`.
