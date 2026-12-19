# Tasks: FIX-046 runtime confirmation booking

**Input data**: Design documents from `/specs/FIX-046-runtime-confirmation-booking/`
**Preconditions**: plan.md, spec.md

## Phase 1: Setup

- [x] T001 Check the entry in `docs/Bug-Backlog.md` for `FIX-046`.
- [x] T002 Check that the current branch is `FIX-046-runtime-confirmation-booking`.
- [x] T003 Prepare `spec.md`, `plan.md`, `quickstart.md` and `tasks.md`.

## Phase 2: Pre-Fix Evidence

- [x] T004 Add the UI diagnostic trace to `Portal.UiTests/FIX-046-runtime-confirmation-booking.cs`.
- [x] T005 Run pre-fix UI diagnostic and record the result in `quickstart.md`.
- [x] T006 Add backend regressions for semantic confirmation booking and negative confirmation guard.
- [x] T007 Run pre-fix backend regression and record expected fail in `quickstart.md`.

## Phase 3: Implementation

- [x] T008 Persist `AwaitingConfirmation` state when runtime `validate_appointment` returns `requires_confirmation`.
- [x] T009 Add deterministic runtime branch that books after semantic confirmation in server confirmation context.
- [x] T010 Use server-authored confirmation summary/date labels instead of model-authored final confirmation text.
- [x] T011 Preserve FIX-045 follow-up action gate and existing slot-id security.
- [x] T012 Remove or bypass unused legacy server-generated appointment branch only where runtime replacement exists.
- [x] T013 Update `docs/sample_prompt.txt` for server-authored confirmation and semantic approvals.

## Phase 4: Verification

- [x] T014 Run `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX046"|FIX045|FB053|FIX043"`.
- [x] T015 Start post-fix UI diagnostic `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_046_runtime_confirmation_booking`.
- [x] T016 Launch `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T017 Check no changes to `Database/` and new env/secrets.
- [x] T018 Update `quickstart.md` with actual results.
- [x] T019 Close `docs/Bug-Backlog.md` item `FIX-046` after successful inspections.
- [x] T020 Stage only FIX-046 files and create final commit `fix(FIX-046): runtime confirmation booking`.
