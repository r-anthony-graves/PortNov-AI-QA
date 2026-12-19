# FIX-043 Calendar confirmation flow

**Input data**: Design documents from `specs/FIX-043-calendar-confirmation-flow/`  
**Preconditions**: `plan.md`, `spec.md`

**Tests**: Pre-fix UI trace, backend coordinator/prompt regressions and post-fix UI trace. UI tests live in `Portal.UiTests/FIX-043-calendar-confirmation-flow.cs` and must launch browsers only through `Portal.UiTests/UiBrowserLauncher.cs`.

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-043-calendar-confirmation-flow` before changing the Bug Backlog/spec/tests/production- code
- [X] T002 Add Bug Backlog item `FIX-043` to `docs/Bug-Backlog.md`
- [X] T003 Create a spec/plan/quickstart/tasks in `specs/FIX-043-calendar-confirmation-flow/`
- [X] T004 Update `AGENTS.md` to current plan pointer on `specs/FIX-043-calendar-confirmation-flow/plan.md`

## Phase 2: Pre-fix reproduction

- [X] T005 Add pre-fix Playwright regression to `Portal.UiTests/FIX-043-calendar-confirmation-flow.cs`
- [X] T006 Add backend regressions to `Portal.Tests/ChatAi/FIX043_CalendarConfirmationFlowTests.cs`
- [X] T007 Add prompt guardrail regression to `Portal.Tests/ChatAi/ChatPromptBuilderTests.cs`
- [X] T008 Run pre-fix UI filter `FullyQualifiedName~FIX_043_calendar_confirmation_flow` and fix expected fail/diagnostic in `quickstart.md`
- [X] T009 UI test uses `UiBrowserLauncher` and no direct Playwright launch

## Phase 3: Fix

- [X] T010 Implement context-aware confirmation parsing in ZZXPH0Z
- [X] T011 Ensure soft phrases require `RequireConfirmationBeforeAdd` plus awaiting/server-confirmation context
- [X] T012 Ensure `RequireConfirmationBeforeAdd = false` path still books without added confirmation
- [X] T013 Update `Portal/Services/ChatAi/ChatPromptBuilder.cs` to forbid provider-authored final appointment confirmation summary before server validation

## Phase 4: Verification

- [X] T014 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX043"|FIX042|FIX041|FIX040|FIX039|FIX038|FB047|FB048" and record the result in "quickstart.md"
- [X] T015 Run build `dotnet build Portal.sln --no-restore` or documented fallback and record the result in `quickstart.md`
- [X] T016 Run post-fix UI filter `FullyQualifiedName~FIX_043_calendar_confirmation_flow` and write pass/diagnostics to `quickstart.md`
- [X] T017 Check no schema/env changes for FIX-043 and no new raw transcript/PII logging
- [X] T018 `FIX-043` only after pre/post trace, backend tests, build and checks pass
- [X] T019 Stage only FIX-043 files and create final commit `fix(FIX-043): calendar-confirmation-flow`

## Dependencies and implementation

1. T005-T009 before any production code changes.
2. T010-T013 implement the smallest deterministic fix.
3. T014-T019 close only after verification is recorded.
