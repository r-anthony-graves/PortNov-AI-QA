# FIX-093 Quick Setup calendar client timezone

**Input data**: `specs/FIX-093-quick-setup-calendar-client-timezone/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-093-quick-setup-calendar-client-timezone`

## Phase 1: Setup

- [x] T001 Create dedicated branch `FIX-093-quick-setup-calendar-client-timezone` before changing files.
- [x] T002 Add a `FIX-093` entry to `docs/Bug-Backlog.md`.
- [x] T003 Add spec/plan/tasks/quickstart for FIX-093.
- [x] T004 Update `AGENTS.md` pointer to `specs/FIX-093-quick-setup-calendar-client-timezone/plan.md`.

## Phase 2: Pre-fix regression

- [x] T005 Add Playwright UI test `Portal.UiTests/FIX-093-quick-setup-calendar-client-timezone.cs`, which creates calendar-backed Quick Setup template in browser timezone `America/Los_Angeles`.
- [x] T006 Run pre-fix UI test and fix fail on `Calendar.TimeZoneId != America/Los_Angeles`.

## Phase 3: Implementation

- [x] T007 Add a nullable `ClientTimeZoneId` column to `Database/dbo/Tables/QuickSetupConversations.sql`.
- [x] T008 Add `ClientTimeZoneId` to `QuickSetupConversation` and EF mapping to `ApplicationDbContext`.
- [x] T009 Add optional `BrowserTimeZoneId` to Quick Setup request models and JSON payloads.
- [x] T010 Save valid browser timezone for conversation for message/template/calendar-name/confirm requests.
- [x] T011 Use stored `ClientTimeZoneId` when creating a calendar in `QuickSetupArtifactFinalizer`.
- [x] T012 Backend regression test for finalizer-created calendar timezone.

## Phase 4: Verification

- [x] T013 Start focused backend Quick Setup tests.
- [x] T014 Start post-fix FIX-093 UI test.
- [x] T015 Run relevant builds, including Portal and UI tests; run SSDT/MSBuild for Database if available.
- [x] T016 Check no unintended env/template/security-binding changes.

## Phase 5: Closeout

- [x] T017 Update `quickstart.md` with actual results of pre/post checks.
- [x] T018 Close the `FIX-093` entry in `docs/Bug-Backlog.md`.
- [x] T019 Stage only FIX-093 files and commit `fix(FIX-093): quick setup calendar client timezone`.
