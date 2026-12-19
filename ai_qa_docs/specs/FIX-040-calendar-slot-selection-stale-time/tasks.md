# FIX-040 Calendar slot selection stale time

**Input data**: Design documents from `specs/FIX-040-calendar-slot-selection-stale-time/`
**Preconditions**: `plan.md`, `spec.md`

**Tests**: Pre-fix UI trace, backend parser/coordinator regression, post-fix UI trace. UI tests live in `Portal.UiTests/FIX-040-calendar-slot-selection-stale-time.cs` and must launch browsers only through `Portal.UiTests/UiBrowserLauncher.cs`.

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-040-calendar-slot-selection-stale-time` before changing the Bug Backlog/spec/tests/production- code
- [X] T002 Add Bug Backlog item `FIX-040` to `docs/Bug-Backlog.md`
- [X] T003 Create a spec/plan/quickstart/tasks in `specs/FIX-040-calendar-slot-selection-stale-time/`
- [X] T004 Update `AGENTS.md` to current plan pointer on `specs/FIX-040-calendar-slot-selection-stale-time/plan.md`

## Phase 2: Pre-fix reproduction

- [X] T005 Add pre-fix Playwright regression to `Portal.UiTests/FIX-040-calendar-slot-selection-stale-time.cs`
- [X] T006 Run pre-fix UI filter `FullyQualifiedName~FIX_040_calendar_slot_selection_stale_time` and fix expected fail/diagnostic in `quickstart.md`
- [X] T007 UI test uses `UiBrowserLauncher` and no direct Playwright launch

## Phase 3: Backend regression and fix

- [X] T008 Add backend regressions to `Portal.Tests/ChatAi/FIX040_CalendarSlotSelectionTests.cs`
- [X] T009 Implement the latest client date/time priority in `Portal/Services/Calendars/AppointmentRequestParser.cs`
- [X] T010 Implement recent suggested-slot matching in `AppointmentRequestParser.cs` for exact and ordinal choices
- [X] T011 Service extraction from structured state/conversation remains unchanged and generic

## Phase 4: Verification

- [X] T012 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX040"|FIX039|FIX038|FB047" and record the result in "quickstart.md"
- [X] T013 Run build `dotnet build Portal.sln --no-restore` or documented fallback and record the result in `quickstart.md`
- [X] T014 Run post-fix UI filter `FullyQualifiedName~FIX_040_calendar_slot_selection_stale_time` and write pass/diagnostics to `quickstart.md`
- [X] T015 Check no schema/env changes for FIX-040 and no new raw transcript/PII logging
- [X] T016 `FIX-040` only after pre/post trace, backend tests, build and checks pass
- [X] T017 Stage only FIX-040 files and create final commit `fix(FIX-040): calendar-slot-selection-stale-time`

## Dependencies and implementation

1. T005-T007 before any production code changes.
2. T008 before or with production fix to capture behavior.
3. T009-T011 implement the smallest parser change.
4. T012-T017 close only after verification is recorded.
