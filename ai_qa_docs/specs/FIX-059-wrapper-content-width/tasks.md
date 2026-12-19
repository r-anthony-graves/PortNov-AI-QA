# Tasks: FIX-059 wrapper content width

**Input data**: `specs/FIX-059-wrapper-content-width/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-059-wrapper-content-width`

## Phase 1: Setup

- [x] T001 Check the current branch `FIX-059-wrapper-content-width` before changes.
- [x] T002 Add Bug Backlog entry `FIX-059` to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-059-wrapper-content-width/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.
- [x] T004 Check UI references `UILib/layouts.html` and `UILib/empty_page.html`.

## Phase 2: Foundational

- [x] T005 Add pre-fix Playwright test to `Portal.UiTests/FIX-059-wrapper-content-width.cs`.
- [x] T006 Run the pre-fix UI test and fix the expected fail in `quickstart.md`.
- [x] T007 Check that the test uses `Portal.UiTests/UiBrowserLauncher.cs` and does not call Playwright launch directly.

## Phase 3: Fix

- [x] T008 Make the minimum CSS fix in `Portal/wwwroot/css/style.css`: `.wrapper-content` max-width 1600px, centered, responsive width.
- [x] T009 Check the mobile no-horizontal-overflow contract in the same UI test.

## Final phase.

- [x] T010 Perform `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T011 Perform post-fix UI regression `FullyQualifiedName~FIX_059_wrapper_content_width`.
- [x] T012 Check no Database/env/schema changes and no ZZXPH1Z logging changes.
- [x] T013 Update `quickstart.md` with actual pre/post/build results.
- [x] T014 Update `docs/Bug-Backlog.md` `FIX-059` status to closed after successful inspections.
- [x] T015 Stage only FIX-059 files and create final commit `fix(FIX-059): wrapper content width`.
