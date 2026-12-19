# Tasks: Safari link highlight in sidebar profile header

**Input data**: `specs/FIX-024-safari-link-highlight/spec.md`, `specs/FIX-024-safari-link-highlight/plan.md`

## Phase 1: Setup

- [x] T001 Create a dedicated branch `FIX-024-safari-link-highlight` before changing backlog/spec/tests/code.
- [x] T002 Add a `FIX-024` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.
- [x] T004 Check `UILib/layouts.html`, `UILib/profile.html`, `UILib/profile_2.html` for the existing ZZXPH3ZZ/ZZXPH4ZZ pattern.

## Phase 2: Pre-fix UI diagnostic

- [x] T005 Add `Portal.UiTests/FIX-024-safari-link-highlight.cs` via `UiBrowserLauncher`.
- [x] T006 Check the availability of `http://localhost:64921/Chats`; if necessary, raise the compose stack.
- [x] T007 Run pre-fix UI test `FullyQualifiedName~FIX_024_safari_link_highlight` and record the expected fail/diagnostic artifact in `quickstart.md`.

## Phase 3: Fix

- [x] T008 Add scoped CSS to `Portal/wwwroot/css/style.css` to disable WebKit tap highlight, text selection and image drag only in sidebar profile header trigger/compact logo.
- [x] T009 Make sure that dropdown menu links remain regular controls.

## Phase 4: Verification

- [x] T010 Perform `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- [x] T011 Perform post-fix UI test `FullyQualifiedName~FIX_024_safari_link_highlight` and write pass to `quickstart.md`.
- [x] T012 Check the absence of direct `playwright.Chromium.LaunchAsync(...)` in `Portal.UiTests/FIX-024-safari-link-highlight.cs`.
- [x] T013 Update `docs/Bug-Backlog.md` status to closed only after successful checks.
- [x] T014 Stage only FIX-024 files and create commit `fix(FIX-024): safari-link-highlight`.

## Phase 5: Continuation after owner Safari verification

- [x] T015 Expand `Portal.UiTests/FIX-024-safari-link-highlight.cs` with focused/open outline and box-shadow for profile dropdown trigger.
- [x] T016 Continue pre-fix fail on `outline=auto 1px`.
- [x] T017 Add scoped CSS for `outline: 0`, `box-shadow: none` and block-level dropdown trigger.
- [x] T018 Repeat build and post-fix UI regression with `outline=none 0px`.
- [x] T019 Stage only FIX-024 continuation files and create follow-up commit.
