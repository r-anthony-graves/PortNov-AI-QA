# FIX-041 Calendar natural date server validation

**Input data**: Design documents from `specs/FIX-041-calendar-natural-date-server-validation/`  
**Preconditions**: `plan.md`, `spec.md`

**Tests**: Pre-fix UI trace, backend parser/coordinator/orchestration regression, prompt guardrail check and post-fix UI trace. UI tests live in `Portal.UiTests/FIX-041-calendar-natural-date-server-validation.cs` and must launch browsers only through `Portal.UiTests/UiBrowserLauncher.cs`.

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-041-calendar-natural-date-server-validation` before changing the Bug Backlog/spec/tests/production- code
- [X] T002 Add Bug Backlog item `FIX-041` to `docs/Bug-Backlog.md`
- [X] T003 Create a spec/plan/quickstart/tasks in `specs/FIX-041-calendar-natural-date-server-validation/`
- [X] T004 Update `AGENTS.md` to current plan pointer on `specs/FIX-041-calendar-natural-date-server-validation/plan.md`

## Phase 2: Pre-fix reproduction

- [X] T005 Add pre-fix Playwright regression to `Portal.UiTests/FIX-041-calendar-natural-date-server-validation.cs`
- [X] T006 Run pre-fix UI filter `FullyQualifiedName~FIX_041_calendar_natural_date_server_validation` and fix expected fail/diagnostic in `quickstart.md`
- [X] T007 UI test uses `UiBrowserLauncher` and no direct Playwright launch

## Phase 3: Backend regression and fix

- [X] T008 Add backend regressions to `Portal.Tests/ChatAi/FIX041_CalendarNaturalDateServerValidationTests.cs`
- [X] T009 Implement month-name date parsing in ZZXPH0Z
- [X] T010 Update date/time-only classification so month-name date answers are not mistaken for service text
- [X] T011 Tighten generic appointment prompt in `Portal/Services/ChatAi/ChatPromptBuilder.cs` against invented availability/booking verdicts
- [X] T012 Service extraction from structured state/conversation remains unchanged and generic

## Phase 4: Verification

- [X] T013 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX041"|FIX040|FIX039|FIX038|FB047" and record the result in "quickstart.md"
- [X] T014 Run build `dotnet build Portal.sln --no-restore` or documented fallback and record the result in `quickstart.md`
- [X] T015 Run post-fix UI filter `FullyQualifiedName~FIX_041_calendar_natural_date_server_validation` and write pass/diagnostics to `quickstart.md`
- [X] T016 Check no schema/env changes for FIX-041 and no new raw transcript/PII logging
- [X] T017 `FIX-041` only after pre/post trace, backend tests, build and checks pass
- [X] T018 Stage only FIX-041 files and create final commit `fix(FIX-041): calendar-natural-date-server-validation`

## Dependencies and implementation

1. T005-T007 before any production code changes.
2. T008 before or with production fix to capture behavior.
3. T009-T012 implement the smallest parser/prompt change.
4. T013-T018 close only after verification is recorded.
