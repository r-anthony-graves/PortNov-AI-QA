# Tasks: Sessions pagination Next

**Input**: design documents from `specs/FIX-006-sessions-pagination-next/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

## Phase 1: Setup

- [x] T001 Check `docs/Bug-Backlog.md` and assign `FIX-006`
- [x] T002 Create a `specs/FIX-006-sessions-pagination-next/spec.md`
- [x] T003 Create plan/research/data-model/contracts/quickstart/tasks for FIX-006

## Phase 2: Foundational

- [x] T004 Confirm that auth, owner scope, forms, layout and Database do not change
- [x] T005 Add pre-fix Playwright UI test to `Portal.UiTests/FIX-006-sessions-pagination-next.cs`
- [x] T006 Perform pre-fix UI run and record the result in `quickstart.md`

## Phase 3: User Story 1 - Go to the next page of Sessions

- [x] T007 Fix the pagination URL generation in `Portal/Views/ChatSessions/Index.cshtml`
- [x] T008 Add route compatibility if necessary to `Portal/Controllers/ChatSessionsController.cs`
- [x] T009 Check to save query filters and `PageSize`
- [x] T010 Verify that existing PII-safe logging Page/PageSize is preserved without new secrets/PII

## Final Phase

- [x] T011 Launch `dotnet build Portal/Portal.csproj`
- [x] T012 Launch `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatSessionDashboard"`
- [x] T013 Start post-fix UI test filter `FullyQualifiedName~FIX_006_sessions_pagination_next`
- [x] T014 Update `quickstart.md` with actual pre/post results
- [x] T015 Update `docs/Bug-Backlog.md` status after checks or explicitly leave the blocker
- [x] T016 Verify that feature-specific UI test uses `UiBrowserLauncher` and does not call `Chromium.LaunchAsync(...)` directly
