# Tasks: FIX-068 Dialog Export date format

**Input data**: `specs/FIX-068-dialog-export-date-format/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-068-dialog-export-date-format`

## Phase 1: Setup

- [x] T001 Create a dedicated branch `FIX-068-dialog-export-date-format` before changing the Bug Backlog/spec/tests/production- code.
- [x] T002 Add a `FIX-068` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-068-dialog-export-date-format/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.
- [x] T004 Update `.specify/feature.json` and ZZXPH1Z current plan pointer.

## Phase 2: Pre-fix UI reproduction

- [x] T005 Add `Portal.UiTests/FIX-068-dialog-export-date-format.cs` via `UiBrowserLauncher`.
- [x] T006 Check readiness `http://localhost:64921/Chats`; if necessary, raise compose or documented local fallback.
- [x] T007 Run pre-fix UI filter `FullyQualifiedName~FIX_068_dialog_export_date_format` and record expected fail/diagnostic in `quickstart.md`.

## Phase 3: Implementation

- [x] T008 Add Dialog Export compact local-time mode in `Portal/wwwroot/js/portal-local-time.js`.
- [x] T009 Apply that mode to Dialog Export preview timestamps in `Portal/Views/DialogExport/Index.cshtml`.
- [x] T010 Add server-side compact Dialog Export local formatter for package local columns in `Portal/Services/DialogExport/DialogExportQueryService.cs`.
- [x] T011 Update focused backend tests in `Portal.Tests/DialogExport/FB064_DialogExportLocalColumnsTests.cs`.

## Phase 4: Verification

- [x] T012 Start focused backend tests for Dialog Export local columns/date format.
- [x] T013 Launch `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T014 Run post-fix UI filter `FullyQualifiedName~FIX_068_dialog_export_date_format` and record pass in `quickstart.md`.
- [x] T015 Check browser launch contract scan for direct `Chromium.LaunchAsync` in the new test.
- [x] T016 Confirm no `Database/` or `.env.example` changes.
- [x] T017 Check out `git diff --check`.

## Phase 5: Closeout

- [x] T018 `docs/Bug-Backlog.md` `FIX-068` to `[x]` with final evidence after checks.
- [ ] T019 Stage only FIX-068 files and create final commit `fix(FIX-068): dialog export date format`.
