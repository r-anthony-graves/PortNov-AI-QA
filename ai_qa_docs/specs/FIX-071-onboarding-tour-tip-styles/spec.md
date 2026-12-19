# Bugfix specification: FIX-071 Onboarding tour tip styles

**Feature Branch**: `FIX-071-onboarding-tour-tip-styles`
**Created.**: 2026-07-22
**Status**: Draft
**Input description**: “For all tour tips, remove the green progress bar and white target element backlight in the background; the element for which the tip is displayed does not need to be highlighted. Do it by fix process.

## Purpose and boundaries

- **Purpose of the user script**: The onboarding tour shows pure popover tips with no green progress bar and no visual highlighting of the target element with white background.
- **Outside the region**: Change the text of tips, order of buttons, enrollment/state persistence, registration/login flow, manual restart UI, Bootstrap Tour vendored assets, Database schema, resource/localization keys, frontend build pipeline.
- **User roles affected**: A new authorized Portal user who is already available onboarding tour from `FB-067`.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP self-service onboarding to create the first chat template.
- **backlog correspondence**: `docs/Feature-Backlog.md`: `FB-067: Onboarding tour`; bugfix `FIX-071`.
- **Backlog closeout: not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-071`, status open to pre/post trace, focused tests, build and final commit.
- **Git workflow**: dedicated branch `FIX-071-onboarding-tour-tip-styles` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory, expected `fix(FIX-071): onboarding tour tip styles` message.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP as polish/correctness fix for the completed onboarding flow `FB-067`.

## Current defect

- **Observable behavior**: Each onboarding tour tip shows the green Bootstrap progress bar inside the popover; when the active tip target element on the page is additionally highlighted with white highlight/background.
- **Expected behaviour**: Popover does not contain progress bar/progress text; the target element remains visually normal without white backlight.
- **Reproducibility**: Playable for tips created through current Bootstrap Tour defaults when the tour opens on `/Chats` or `/Chats/Create`.
- **Influence on the user/business**: Onboarding looks noisy and visually does not match the owner-approved lightweight tip style; white backlighting is distracting and can be perceived as a change in the control itself.
- **Probable area of failure**: `Portal/wwwroot/js/portal-onboarding-tour.js` inherits Bootstrap Tour defaults `showProgressBar/showProgressText` and explicitly sets `backdrop: true` on tour/steps, causing progress UI and highlight/backdrop layers.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-071-onboarding-tour-tip-styles.cs`, filter `FullyQualifiedName~FIX_071_onboarding_tour_tip_styles`, expected fail to production fix: visible tour creates ZZXPH2ZZ/ZZXPH3ZZ and/or ZZXPH4ZZ/ZZXPH5ZZ.

## UI, navigation and coordination

- **Pages affected**: authenticated Portal layout with onboarding tour; `/Chats`; `/Chats/Create`.
- **Shapes affected**: existing Create chat template form only as a tour anchor surface; form values/validation/save behavior does not change.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the owner explicitly requested that progress bar and target highlight be removed.
- **Selected and agreed decision**: keep existing Bootstrap Tour popover and button layout from `FB-067`, but disable progress UI and backdrop/highlight behavior for all onboarding tour steps. Add CSS guard only for cleanup/defense if the plugin leaves highlight/progress nodes.
- **UILib reference examples**: checked `UILib/tour.html`; Portal remains adapted to its popover/Prev/Next style while owner-requested deviation removes Bootstrap Tour progress/highlight visuals.
- **Component style**: existing `_Layout`, `_OnboardingTour`, `_Navigation`, Bootstrap/INSPINIA popover/buttons and local `portal-onboarding-tour.js` remain in use.
- **Portal UI Conventions**: no tabs/modal/confirmation/notification changes; existing warning/orange `End Tour` button remains unchanged.

## User scenarios and verification

### User Story 1 - Clean tour tip without progress/highlight (Priority: P1)

The new user opens the onboarding tour tip and sees only popover with a hint and matched buttons, without green progress bar and without target element white highlight.

**Why is this a priority?**: This is a user-visible defect and affects all onboarding tips.

**Independent verification**: Playwright UI test opens `/Chats/Create` for an eligible onboarding user and asserts the visible tour popover has no progress UI and the page contains no visible Bootstrap Tour target highlight/background layers.

**Acceptance scenarios**:

1. **Dano.** Onboarding tour step is open, ** when** popover is displayed, **then** there is no `.progress`, `.progress-bar` or progress text inside it.
2. **Dano.** The onboarding tour step is open next to the target element, **When** the page is darkened/shows the tip, **then** the target element is not highlighted with a white background/highlight layer.
3. **Dano.** `/Chats/Create` contains several tour steps, ** when** the user passes ZZXPH1ZZ/ZZXPH2ZZ, **then** no progress bar and highlight is saved for subsequent steps.

### Border cases

- Single-step `/Chats` tour and multi-step `/Chats/Create` tour must both suppress progress/highlight.
- End Tour, OK, Prev and Next semantics remain unchanged.
- Missing/unusable anchors continue to be skipped by existing code.
- Mobile viewport cleanup remains safe and does not leave stale backdrop/highlight DOM.

## Requirements

### Functional requirements

- **FR-001**: Onboarding tour MUST set Bootstrap Tour progress options so progress bar and progress text are not rendered for all onboarding steps.
- **FR-002**: Onboarding tour MUST disable target backdrop/highlight behavior so ZZXPH0ZZ/ZZXPH1ZZ are not visible while tips are displayed.
- **FR-003**: Existing ZZXPH0ZZ/ZZXPH1ZZ, `OK`, `End Tour` button order, warning style and click behavior MUST remain unchanged.
- **FR-004**: Existing per-user shown-step persistence and global `End Tour` opt-out MUST remain unchanged.
- Fix MUST NOT change resource-backed localized tour content or introduce new resource keys.

### Authorization and security

- **AUTH-001**: Existing authenticated-only onboarding tour endpoints remain unchanged.
- **AUTH-002**: Existing CSRF and owner-scoped state mutation remain unchanged.
- **AUTH-003**: No new user/role/Identity operations are introduced.

### Data and models

- **Substances**: existing `OnboardingTourState` and `OnboardingTourStepState`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL tour state only.
- **Business settings/tariffs/limits**: No change.
- **File configuration**: No change.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings: not applicable.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: No need.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: existing onboarding tour state logs remain sufficient.
- **Runtime service debug panel**: not used.
- **User errors**: existing graceful client cleanup remains unchanged if tour cannot load/save.
- **Developer/operational errors**: UI regression captures the visual contract; no new logs are required.

## Criteria for success

- **SC-001**: Pre-fix UI trace reproduces the progress/highlight defect; post-fix UI trace passes for `/Chats/Create` multi-step tour.
- **SC-002**: Adjacent `FB-067` onboarding UI regression still passes for buttons/state persistence.
- **SC-003**: `dotnet build Portal/Portal.csproj --no-restore` succeeds; no Database/env-template changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-071-build/out`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB067"|OnboardingTour"`.
- **UI checks**: `Portal.UiTests/FIX-071-onboarding-tour-tip-styles.cs` plus adjacent `Portal.UiTests/FB-067-onboarding-tour.cs`.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_071_onboarding_tour_tip_styles`; expected fail before production fix.
- **Post-fix UI Verification for Bugfix**: same filter must pass after fix; adjacent `FullyQualifiedName~FB_067_onboarding_tour` should pass or any unrelated blocker must be documented.
- **Git branch/commit for bugfix**: final commit on `FIX-071-onboarding-tour-tip-styles`, message `fix(FIX-071): onboarding tour tip styles`.
- **Launching UI tests**: standard `/Chats` readiness check, compose fallback if needed, browser via `UiBrowserLauncher`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema/env changes; confirm via git diff.
- **Feature Backlog Closeout: Not applicable to bugfix.

## Assumptions

- The requested "green progress bar" is Bootstrap Tour's progress bar generated from `showProgressBar`.
- The requested "white background highlight" is Bootstrap Tour's backdrop/highlight layer generated by `backdrop: true`.
- Removing target highlight does not mean changing existing form/sidebar visual styles or disabling the popover itself.
