# FIX-076 runtime autobook after validation

**Input data**: Design documents from `/specs/FIX-076-runtime-autobook-after-validation/`  
**Preconditions**: branch `FIX-076-runtime-autobook-after-validation`, `spec.md`, `plan.md`

## Phase 1: Setup

- [x] T001 Check the next `FIX-076` number for `docs/Bug-Backlog.md` and `specs/FIX-*`.
- [x] T002 Create dedicated branch `FIX-076-runtime-autobook-after-validation` before changing files.
- [x] T003 Add a `FIX-076` entry to `docs/Bug-Backlog.md`.
- [x] T004 Create `spec.md`, `plan.md`, `tasks.md` and `quickstart.md`.

## Phase 2: Pre-Fix Evidence

- [x] T005 Add the UI diagnostic trace to `Portal.UiTests/FIX-076-runtime-autobook-after-validation.cs` before changing the production code.
- [x] T006 Check `http://localhost:64921/Chats`; if necessary, raise the compose stack.
- [x] T007 Run pre-fix UI diagnostic filter `FullyQualifiedName~FIX_076_runtime_autobook_after_validation` and record the result in `quickstart.md`.
- [x] T008 Add backend regression `Portal.Tests/ChatAi/FIX076_RuntimeAutobookAfterValidationTests.cs`.
- [x] T009 Run pre-fix backend `dotnet test Portal.Tests/Portal.Tests.csproj --filter FIX076` and write expected fail to `quickstart.md`.

## Phase 3: Implementation

- [x] T010 Implement deterministic no-confirmation validation-to-booking bridge in `Portal/Services/ChatAi/ChatOrchestrationService.cs`.
- [x] T011 Preserve existing `RequiresConfirmation` server-authored confirmation path.
- [x] T012 Ensure duplicate/unavailable booking results remain server-authored and no model-authored success text is persisted.
- [x] T013 Add sanitized debug/decision trace if existing server-action logs do not expose the auto-book transition sufficiently.

## Phase 4: Verification

- [x] T014 Run `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX076"|FIX046|FIX047|FIX045|FB053"`.
- [x] T015 Start post-fix UI diagnostic `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_076_runtime_autobook_after_validation`.
- [x] T016 Launch `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T017 Check browser-launch helper/no direct Chromium launch for FIX-076 UI test.
- [x] T018 Check no changes to `Database/` and `.env.example`.
- [x] T019 Update `quickstart.md` with actual pre/post results.
- [x] T020 Close `docs/Bug-Backlog.md` item `FIX-076` after successful inspections.
- [x] T021 Stage only FIX-076 files and create final commit `fix(FIX-076): runtime autobook after validation`.
