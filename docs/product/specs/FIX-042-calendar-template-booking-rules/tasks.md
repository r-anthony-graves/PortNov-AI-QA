# FIX-042 Calendar template booking rules

**Input data**: Design documents from `specs/FIX-042-calendar-template-booking-rules/`  
**Preconditions**: `plan.md`, `spec.md`

**Tests**: Pre-fix UI trace, backend prompt-constraint/coordinator regression and post-fix UI trace. UI tests live in `Portal.UiTests/FIX-042-calendar-template-booking-rules.cs` and must launch browsers only through `Portal.UiTests/UiBrowserLauncher.cs`.

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-042-calendar-template-booking-rules` before changing the Bug Backlog/spec/tests/production- code
- [X] T002 Add Bug Backlog item `FIX-042` to `docs/Bug-Backlog.md`
- [X] T003 Create a spec/plan/quickstart/tasks in `specs/FIX-042-calendar-template-booking-rules/`
- [X] T004 Update `AGENTS.md` to current plan pointer on `specs/FIX-042-calendar-template-booking-rules/plan.md`

## Phase 2: Pre-fix reproduction

- [X] T005 Add pre-fix Playwright regression to `Portal.UiTests/FIX-042-calendar-template-booking-rules.cs`
- [X] T006 Run pre-fix UI filter `FullyQualifiedName~FIX_042_calendar_template_booking_rules` and fix expected fail/diagnostic in `quickstart.md`
- [X] T007 UI test uses `UiBrowserLauncher` and no direct Playwright launch

## Phase 3: Backend regression and fix

- [X] T008 Add backend regressions to `Portal.Tests/ChatAi/FIX042_CalendarTemplateBookingRulesTests.cs`
- [X] T009 Add prompt constraint parser/service to `Portal/Services/Calendars/CalendarBookingPromptConstraints.cs`
- [X] T010 Integrate constraint enforcement into `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs` before availability/event creation
- [X] T011 Update DI registration in `Portal/Program.cs` if the service is injectable
- [X] T012 Ensure latest allowed-service user correction can override stale unsupported service from structured state
- [X] T013 Ensure `NeedsMoreInformation` server-authored results bypass provider when coordinator must ask for required phone

## Phase 4: Verification

- [X] T014 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX042"|FIX041|FIX040|FIX039|FIX038|FB047" and record the result in "quickstart.md"
- [X] T015 Run build `dotnet build Portal.sln --no-restore` or documented fallback and record the result in `quickstart.md`
- [X] T016 Run post-fix UI filter `FullyQualifiedName~FIX_042_calendar_template_booking_rules` and write pass/diagnostics to `quickstart.md`
- [X] T017 Check no schema/env changes for FIX-042 and no new raw transcript/PII logging
- [X] T018 `FIX-042` only after pre/post trace, backend tests, build and checks pass
- [X] T019 Stage only FIX-042 files and create final commit `fix(FIX-042): calendar-template-booking-rules`

## Dependencies and implementation

1. T005-T007 before any production code changes.
2. T008 before or with production fix to capture behavior.
3. T009-T013 implement the smallest deterministic gate.
4. T014-T019 close only after verification is recorded.
