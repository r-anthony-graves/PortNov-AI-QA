# FIX-047 runtime appointment action routing

**Input data**: Design documents from `/specs/FIX-047-runtime-appointment-action-routing/`
**Preconditions**: plan.md, spec.md

## Phase 1: Setup

- [x] T001 Check the entry in `docs/Bug-Backlog.md` for `FIX-047`.
- [x] T002 Check that the current branch is `FIX-047-runtime-appointment-action-routing`.
- [x] T003 Prepare `spec.md`, `plan.md`, `quickstart.md` and `tasks.md`.

## Phase 2: Pre-Fix Evidence

- [x] T004 Add the UI diagnostic trace to `Portal.UiTests/FIX-047-runtime-appointment-action-routing.cs`.
- [x] T005 Run pre-fix UI diagnostic and record the result in `quickstart.md`.
- [x] T006 Add backend regressions for exact date/time routing, availability lookup and offered-slot selection.
- [x] T007 Run pre-fix backend regression and record expected fail in `quickstart.md`.

## Phase 3: Implementation

- [x] T008 Add deterministic appointment action routing/coercion in runtime before calendar server action execution.
- [x] T009 Route exact date/time with complete appointment fields to `validate_appointment`.
- [x] T010 Route availability/list requests without exact selected time to `find_slots`.
- [x] T011 Route selected offered slots to `validate_appointment`.
- [x] T012 Preserve FIX-045 follow-up action gate and FIX-046 semantic confirmation booking.
- [x] T013 Update runtime prompt contract and `docs/sample_prompt.txt` with action policy guidance and non-empty `assistant_message` rule.

## Phase 4: Verification

- [x] T014 Run `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX047"|FIX046|FIX045|FB053"`.
- [x] T015 Start post-fix UI diagnostic `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_047_runtime_appointment_action_routing`.
- [x] T016 Launch `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T017 Check no changes to `Database/` and new env/secrets.
- [x] T018 Update `quickstart.md` with actual results.
- [x] T019 Close `docs/Bug-Backlog.md` item `FIX-047` after successful inspections.
- [x] T020 Stage only FIX-047 files and create final commit `fix(FIX-047): runtime appointment action routing`.
