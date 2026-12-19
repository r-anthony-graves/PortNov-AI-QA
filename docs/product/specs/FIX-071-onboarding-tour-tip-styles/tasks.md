# Tasks: FIX-071 Onboarding tour tip styles

**Input data**: `specs/FIX-071-onboarding-tour-tip-styles/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-071-onboarding-tour-tip-styles`

## Phase 1: Setup

- [x] T001 Create a dedicated branch `FIX-071-onboarding-tour-tip-styles` before changing the Bug Backlog/spec/tests/production- code.
- [x] T002 Add a `FIX-071` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-071-onboarding-tour-tip-styles/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.

## Phase 2: Pre-fix UI reproduction

- [x] T004 Add `Portal.UiTests/FIX-071-onboarding-tour-tip-styles.cs` via `UiBrowserLauncher`.
- [x] T005 Check readiness `http://localhost:64921/Chats`; if necessary, raise compose or documented local fallback.
- [x] T006 Run pre-fix UI filter `FullyQualifiedName~FIX_071_onboarding_tour_tip_styles` and record expected fail/diagnostic in `quickstart.md`.

## Phase 3: Implementation

- [x] T007 Turn off Bootstrap Tour progress UI in `Portal/wwwroot/js/portal-onboarding-tour.js`.
- [x] T008 Disable target backdrop/highlight behavior for all onboarding tour steps in `Portal/wwwroot/js/portal-onboarding-tour.js`.
- [x] T009 Add defensive CSS cleanup/suppression in `Portal/wwwroot/css/style.css` without changing existing popover/buttons.
- [x] T010 Confirm resource-backed content, state persistence, End Tour and OK/Prev/Next behavior remain unchanged.

## Phase 4: Verification

T011 Run focused backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB067"|OnboardingTour"`.
- [x] T012 Launch `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-071-build/out`.
- [x] T013 Run post-fix UI filter `FullyQualifiedName~FIX_071_onboarding_tour_tip_styles` and record pass in `quickstart.md`.
- [x] T014 Run adjacent onboarding UI regression ZZXPH0Z or document environment blocker.
- [x] T015 Check browser launch contract scan for direct `Chromium.LaunchAsync` in the new test.
- [x] T016 Confirm no Database/env-template changes.
- [x] T017 Check out `git diff --check`.

## Phase 5: Closeout

- [x] T018 `docs/Bug-Backlog.md` `FIX-071` to `[x]` with final evidence after checks.
- [x] T019 Stage only FIX-071 files and create final commit `fix(FIX-071): onboarding tour tip styles`.
