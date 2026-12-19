# FIX-045 runtime action loop gate

**Input data**: Design documents from `/specs/FIX-045-runtime-action-loop-gate/`
**Preconditions**: plan.md, spec.md

## Phase 1: Setup

- [x] T001 Check the entry in `docs/Bug-Backlog.md` for `FIX-045`.
- [x] T002 Check that the current branch is `FIX-045-runtime-action-loop-gate`.
- [x] T003 Prepare `spec.md`, `plan.md`, `quickstart.md` and `tasks.md`.

## Phase 2: Pre-Fix Evidence

- [x] T004 Add the UI diagnostic trace to `Portal.UiTests/FIX-045-runtime-action-loop-gate.cs`.
- [x] T005 Run pre-fix UI diagnostic and record the result in `quickstart.md`.
- [x] T006 Add backend regressions for follow-up action leak and US `preferred_date_time` parsing.
- [x] T007 Run pre-fix backend regression and record expected fail in `quickstart.md`.

## Phase 3: Implementation

- [x] T008 Add/update US-oriented appointment date-time parser for ISO and US-style values.
- [x] T009 Update runtime appointment parsing/state mapping for `preferred_date_time`
- [x] T010 Update `CalendarServerActionExecutor` to make action arguments `preferred_date_time` work for `find_slots`, `validate_appointment`, `book_appointment`.
- [x] T011 Update runtime envelope validation: `RuntimeActionFollowUp` must not accept `requested_server_action` as visible reply.
- [x] T012 Preserve existing slot-id security and grounding-claim behavior.

## Phase 4: Verification

- [x] T013 Run `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX045"|FB053"`.
- [x] T014 Start post-fix UI diagnostic `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_045_runtime_action_loop_gate`.
- [x] T015 Launch `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T016 Check no changes to `Database/` and new env/secrets.
- [x] T017 Update `quickstart.md` with actual results.
- [x] T018 Close `docs/Bug-Backlog.md` item `FIX-045` after successful inspections.
- [x] T019 Stage only FIX-045 files and create final commit `fix(FIX-045): runtime action loop gate`.
