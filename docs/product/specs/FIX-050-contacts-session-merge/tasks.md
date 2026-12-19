# Tasks: FIX-050 Contacts session merge

**Input data**: `specs/FIX-050-contacts-session-merge/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-050-contacts-session-merge`

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-050-contacts-session-merge` before changing the Bug Backlog/spec/tests/production- code.
- [X] T002 Add Bug Backlog `FIX-050` entry to `docs/Bug-Backlog.md`.
- [X] T003 Create `spec.md`, `plan.md`, `quickstart.md`, `tasks.md`.
- [X] T004 Check `docs/Portal-UI-Conventions.md` and `UILib/table_basic.html` for table conventions.

## Phase 2: Pre-fix reproduction

- [X] T005 Add `Portal.UiTests/FIX-050-contacts-session-merge.cs` for English headers and split contact diagnostic.
- [X] T006 Run the pre-fix UI test and write fail/diagnostic to `quickstart.md`.

## Phase 3: Backend regression

- [X] T007 Add backend regression to `Portal.Tests/Contacts` for one session where name/phone/email come in different turns/state.
- [X] T008 Make sure that regression fails or covers the defect before production fix.

## Phase 4: Implementation

- [X] T009 Update `Portal/Views/Contacts/Index.cshtml` and FB-057 UI assertions on English headers.
- [X] T010 Update `ContactExtractionService` so that the candidate uses the accumulated session structured state / appointment draft for name and contact values.
- [X] T011 Update `ContactMergeService` so that owner/session-linked contacts participate in merge when phone/email key appears.
- [X] T012 Existing logs remain ids/counts/status only, without secrets and unnecessary PII.

## Phase 5: Verification and closeout

- [X] T013 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX050"|FB057_Contact"`.
- [X] T014 Start post-fix UI test `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_050_contacts_session_merge`.
- [X] T015 Start relevant build `dotnet build Portal/Portal.csproj --no-restore`.
- [X] T016 Update `quickstart.md` with actual results.
- [X] T017 Close `FIX-050` in `docs/Bug-Backlog.md`.
- [ ] T018 Stage only FIX-050 files and commit `fix(FIX-050): contacts session merge`.
