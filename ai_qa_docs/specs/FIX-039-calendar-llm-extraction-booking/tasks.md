# FIX-039 Calendar LLM Extraction Booking

**Input data**: Design documents from `specs/FIX-039-calendar-llm-extraction-booking/`
**Preconditions**: [spec.md](./spec.md), [plan.md](./plan.md), [quickstart.md](./quickstart.md)
**Tests**: Pre-fix UI trace, backend extraction/orchestration/coordinator regression, post-fix UI trace. UI tests live in `Portal.UiTests/FIX-039-calendar-llm-extraction-booking.cs` and must launch browsers only through `Portal.UiTests/UiBrowserLauncher.cs`.

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-039-calendar-llm-extraction-booking` before changing the Bug Backlog/spec/tests/production- code
- [X] T002 Add Bug Backlog item `FIX-039` to `docs/Bug-Backlog.md`
- [X] T003 Create a spec/plan/quickstart/tasks in `specs/FIX-039-calendar-llm-extraction-booking/`
- [X] T004 Update `AGENTS.md` to current plan pointer on `specs/FIX-039-calendar-llm-extraction-booking/plan.md`

## Phase 2: Pre-Fix Evidence

- [X] T005 Add pre-fix Playwright regression to `Portal.UiTests/FIX-039-calendar-llm-extraction-booking.cs`
- [X] T006 Run pre-fix UI run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_039_calendar_llm_extraction_booking` and fix expected fail in `quickstart.md`
- [X] T007 UI test uses `UiBrowserLauncher` and no direct `playwright.Chromium.LaunchAsync(...)`

## Phase 3: Implementation

- [X] T008 Add backend regression for calendar fallback LLM extraction in `Portal.Tests/ChatAi/FIX039_CalendarLlmExtractionBookingTests.cs`
- [X] T009 Implement calendar-only fallback extraction rules in `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs`
- [X] T010 Update `Portal/Services/ChatAi/StructuredDataCollectionPromptBuilder.cs` for effective extraction rules override
- [X] T011 Update `Portal/Services/Calendars/CalendarAppointmentCoordinator.cs` and `Portal/Models/Calendars/CalendarViewModels.cs` to missing intake details not bypass or LLM
- [X] T012 Update affected existing backend tests (ZZXPH0ZZ/ZZXPH1ZZ) under new Coordinator Liability
- [X] T013 Observability: no new raw transcript/service/notes logs

## Phase 4: Verification

- [X] T014 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX039"|FIX038|FB047|StructuredDataCollection" and record the result in "quickstart.md"
- [X] T015 Run build `dotnet build Portal/Portal.csproj --no-restore` and fix the result in `quickstart.md`
- [X] T016 Post-fix UI run and record pass in `quickstart.md`
- [X] T017 No schema/env changes for FIX-039
- [X] T018 `FIX-039` only after pre/post trace, backend tests, build and checks pass
- [X] T019 Stage only FIX-039 files and create final commit `fix(FIX-039): calendar-llm-extraction-booking`
