# FIX-072 Create branding tab disabled

**Input data**: `specs/FIX-072-create-branding-tab-disabled/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-072-create-branding-tab-disabled`

## Phase 1: Setup

- [x] T001 Create a dedicated branch `FIX-072-create-branding-tab-disabled` before changing the Bug Backlog/spec/tests/production- code.
- [x] T002 Add a `FIX-072` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-072-create-branding-tab-disabled/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.

## Phase 2: Pre-fix UI reproduction

- [x] T004 Add `Portal.UiTests/FIX-072-create-branding-tab-disabled.cs` via `UiBrowserLauncher`.
- [x] T005 Check readiness `http://localhost:64921/Chats`; if necessary, raise compose.
- [x] T006 Run pre-fix UI filter `FullyQualifiedName~FIX_072_create_branding_tab_disabled` and record expected fail in `quickstart.md`.

## Phase 3: Implementation

- [x] T007 Add disabled class/aria/data attributes to `Branding` tab in `Portal/Views/Chats/_EditorTabs.cshtml`.
- [x] T008 Confirm saved Edit `Branding` tab remains enabled and existing branding form/save behavior remains unchanged.

## Phase 4: Verification

T009 Run focused backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB065"|ChatTemplate|FIX054"`.
- [x] T010 Launch `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-072-build/out`.
- [x] T011 Run post-fix UI filter `FullyQualifiedName~FIX_072_create_branding_tab_disabled` and record pass in `quickstart.md`.
- [x] T012 Run adjacent UI regression 'FullyQualifiedName~FIX 054 chat template tabs|FullyQualifiedName~FB_065_chat_branding` or document environment blocker.
- [x] T013 Check browser launch contract scan for direct `Chromium.LaunchAsync` in the new test.
- [x] T014 Confirm no Database/env-template changes.
- [x] T015 Check out `git diff --check`.

## Phase 5: Closeout

- [x] T016 `docs/Bug-Backlog.md` `FIX-072` to `[x]` with final evidence after checks.
- [x] T017 Stage only FIX-072 files and create final commit `fix(FIX-072): create branding tab disabled`.
