# Tasks: FIX-073 Onboarding tour popover polish

**Input data**: `specs/FIX-073-onboarding-tour-popover-polish/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-073-onboarding-tour-popover-polish`

## Phase 1: Setup

- [x] T001 Create a dedicated branch `FIX-073-onboarding-tour-popover-polish` before changing the Bug Backlog/spec/tests/production- code.
- [x] T002 Add a `FIX-073` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-073-onboarding-tour-popover-polish/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.

## Phase 2: Pre-fix UI reproduction

- [x] T004 Add `Portal.UiTests/FIX-073-onboarding-tour-popover-polish.cs` via `UiBrowserLauncher`.
- [x] T005 Check readiness `http://localhost:64921/Chats`; if necessary, raise compose.
- [x] T006 Run pre-fix UI filter `FullyQualifiedName~FIX_073_onboarding_tour_popover_polish` and record expected fail/diagnostic in `quickstart.md`.

## Phase 3: Implementation

- [x] T007 Reduce opacity active tour background while maintaining visible modal page blocking.
- [x] T008 Move Create-page onboarding anchors from form groups to field labels/title elements.
- [x] T009 Replace `End Tour` button markup with warning-colored link `Do not show this tips` with resource-backed copy and existing end-tour endpoint behavior.
- [x] T010 Make `OK` wider and centered in the popover action row while preserving ZZXPH1ZZ/ZZXPH2ZZ left navigation.
- [x] T011 Set ZZXPH0ZZ/ZZXPH1ZZ and `OK` to different action rows.
- [x] T012 `Prev` and `Next` left/right within the navigation row.
- [x] T013 Intercept final-step `Next` to call Portal cleanup and remove stale popover/backdrop.
- [x] T014 Update adjacent resource/backend/UI tests for the new opt-out label/control shape.

## Phase 4: Verification

T015 Run focused backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB067"|OnboardingTour"`.
- [x] T016 Launch `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-073-build/out`.
- [x] T017 Run post-fix UI filter `FullyQualifiedName~FIX_073_onboarding_tour_popover_polish` and record pass in `quickstart.md`.
- [x] T018 Run adjacent onboarding UI regressions `FullyQualifiedName~FIX_071_onboarding_tour_tip_styles` and `FullyQualifiedName~FB_067_onboarding_tour`.
- [x] T019 Check browser launch contract scan for direct `Chromium.LaunchAsync` in the new test.
- [x] T020 Confirm no Database/env-template changes.
- [x] T021 Check out `git diff --check`.

## Phase 5: Closeout

- [x] T022 `docs/Bug-Backlog.md` `FIX-073` to `[x]` with final evidence after checks.
- [ ] T023 Stage only FIX-073 files and create final commit `fix(FIX-073): onboarding tour popover polish`.
