# FIX-038 Generic calendar service parser

**Input data**: Design documents from `specs/FIX-038-generic-calendar-service-parser/`
**Preconditions**: [spec.md](./spec.md), [plan.md](./plan.md), [quickstart.md](./quickstart.md)
**Tests**: Pre-fix UI trace, backend parser/coordinator regression, post-fix UI trace. UI tests live in `Portal.UiTests/FIX-038-generic-calendar-service-parser.cs` and must launch browsers only through `Portal.UiTests/UiBrowserLauncher.cs`.

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-038-generic-calendar-service-parser` before changing the Bug Backlog/spec/tests/production- code
- [X] T002 Add Bug Backlog item `FIX-038` to `docs/Bug-Backlog.md`
- [X] T003 Create a spec/plan/quickstart/tasks in `specs/FIX-038-generic-calendar-service-parser/`
- [X] T004 Update `AGENTS.md` to current plan pointer on `specs/FIX-038-generic-calendar-service-parser/plan.md`

## Phase 2: Pre-Fix Evidence

- [X] T005 Add pre-fix Playwright regression to `Portal.UiTests/FIX-038-generic-calendar-service-parser.cs`
- [X] T006 Run pre-fix UI run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_038_generic_calendar_service_parser` and fix expected fail in `quickstart.md`
- [X] T007 UI test uses `UiBrowserLauncher` and no direct `playwright.Chromium.LaunchAsync(...)`

## Phase 3: Implementation

- [X] T008 Add backend regression for generic service parser/coordinator to `Portal.Tests/ChatAi/FIX038_GenericCalendarServiceParserTests.cs`
- [X] T009 Implement conservative generic service inference in ZZXPH0Z
- [X] T010 Make calendar/appointment prompts more generic in `Portal/Services/ChatAi/ChatPromptBuilder.cs` and `Portal/Services/Chats/ChatTemplateDefaults.cs`
- [X] T011 No raw transcript/service/notes added to logs in calendar/chat services

## Phase 4: Verification

- [X] T012 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX038|FB047" and record the result in "quickstart.md"
- [X] T013 Run build `dotnet build Portal/Portal.csproj --no-restore` and fix the result in `quickstart.md`
- [X] T014 Post-fix UI run and record pass in `quickstart.md`
- [X] T015 No schema/env changes for FIX-038
- [X] T016 `FIX-038` only after pre/post trace, backend tests, build and checks pass
- [X] T017 Stage only FIX-038 files and create final commit `fix(FIX-038): generic-calendar-service-parser`
