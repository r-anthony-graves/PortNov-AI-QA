# Bugfix specification: FIX-073 Onboarding tour popover polish

**Feature Branch**: `FIX-073-onboarding-tour-popover-polish`
**Created.**: 2026-07-23
**Status**: Draft
**Input description**: "1 tour overlay is too dark to increase transparency; 2 as elements to whichrefers to the footnote you need to use the title and not the textbox itself; 3 if you have 3 tips and click on the next button on the lasttip is hidden but overlay remains visible; 4 instead of the End Tour button make link - Do not show this tips the same color(orange); 5 Make the OK button wider and centered.

## Purpose and boundaries

- **Purpose of the user script**: onboarding tour looks easier and more predictable: background does not darken the pageexcessively, Create-page tips are tied to field labels, the final `Next` completely closes the tour, opt-out is decorated aslink, ZZXPH1ZZ/ZZXPH2ZZ is spaced by left/right, and `OK` is visually centered, clickable and placed on a separate row fromZZXPH4ZZ/ZZXPH5ZZ.ZZ
- **Outside the region**: Changes in steps, business state machine enrollment/completion, endpoints/controllers, Database schema, registration/login flow, manual restart UI, Bootstrap Tour vendored assets, frontend build pipeline.
- **User roles affected**: A new authorized Portal user that is available onboarding tour from `FB-067`.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP self-service onboarding to set up the first chat template.
- **backlog correspondence**: `docs/Feature-Backlog.md`: `FB-067: Onboarding tour`; follow-up `FIX-071`.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-073`, status open to pre/post trace, focused tests, build and final commit.
- **Git workflow**: dedicated branch `FIX-073-onboarding-tour-popover-polish` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory, expected `fix(FIX-073): onboarding tour popover polish` message.

## Current defect

- **Observable behavior**: modal overlay tour is too dark; on `/Chats/Create` anchors stand on form group/control area instead of of offield title; on a three-step tour final `Next` can remove the popover while leaving `.tour-backdrop`; opt-out rendered asorange `End Tour` button; `OK` remains narrow and right-aligned.
- **Expected behaviour**: overlay has lighter opacity; Create tips anchor to labels/title elements for `Title`, `Dialog initiator` and `Opening message`; final `Next` performs the same full cleanup as closing the current tour view; opt-out is a warning-colored link with text `Do not show this tips`; `Prev`/`Next` and `OK` are rendered on separate action rows; `Prev` is aligned left and `Next` right; `OK` is wider and centered in the popover actions.
- **Reproducibility**: enroll/seed a user with previous portal-shell and index steps shown, then open `/Chats/Create` to show the three-step tour.
- **Influence on the user/business**: Onboarding looks heavy, target association feels imprecise, final navigation can leave the page blocked/visually inconsistent, and control hierarchy does not match owner-approved tour style.
- **Probable area of failure**: `Portal/wwwroot/css/style.css` tour styles, `Portal/wwwroot/js/portal-onboarding-tour.js` popover template/click handling, and `Portal/Views/Chats/_Editor.cshtml` anchor placement.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-073-onboarding-tour-popover-polish.cs`, filter `FullyQualifiedName~FIX_073_onboarding_tour_popover_polish`, expected fail to production fix with diagnostics for opacity, anchors, opt-out control type/text, `OK` geometry and final `Next` cleanup.

## UI, navigation and coordination

- **Pages affected**: authenticated Portal layout with onboarding tour; `/Chats/Create`; adjacent `/Chats`.
- **Shapes affected**: Create chat template form labels for `Title`, `Dialog initiator`, `Opening message`; field values/validation/save behavior do not change.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: The owner clearly indicated the required UI changes.
- **Decision chosen**: keep Bootstrap Tour popover from `UILib/tour.html` adaptation, adjust local template/CSS only, move Create anchors to labels, and intercept last-step `Next` before plugin default leaves stale backdrop.
- **UILib reference examples**: `UILib/tour.html` remains the reference for multi-step `Prev`/`Next` popover controls; owner-requested Portal-specific layout uses left navigation, centered `OK`, and second-row opt-out link.
- **Component style**: existing Bootstrap/INSPINIA button/link colors and local `portal-onboarding-tour.js` remain in use.
- **Portal UI Conventions**: no tabs/modal/confirmation/notification changes.

## User scenarios and verification

### User history 1 - Polished Create-page tour controls (Priority: P1)

A new user opens `/Chats/Create` and sees a readable multi-step tour with lighter background, label-associated tips, centered wider `OK`, and an orange opt-out link.

**Independent verification**: Playwright opens `/Chats/Create` for an eligible onboarding user and asserts the visual/DOM contract for the visible first tip.

**Acceptance scenarios**:

1. **Dano.** Create-page tour is open, ***** background visible, **then** its opacity is lighter than the previous dark modal overlay.
2. **Dano.** Create-page tour is open, **when** anchors are inspected, **then** `chat-template-title`, `chat-template-bot-initiator` and ZZXPH2Z are attached to field labels/title elements, not the textbox/select/textarea or full form group.
3. **Dano.** tour popover is open, ** when** actions render, ** then** opt-out is a link named `Do not show this tips` using warning orange, and no `End Tour` button is rendered.
4. **Dano.** **ZZXPH0ZZ/ZZXPH1ZZ and `OK` render, **then** navigation and `OK` are on different rows.
5. **Dano.** ZZXPH0ZZ/ZZXPH1ZZ render, then `Prev` is left-aligned and `Next` is right-aligned in the navigation row.
6. **Dano.** `OK` renders, then it is wider than the compact default and centered horizontally inside the popover actions.

### User Story 2 - Final Next Full Closes Tour (Priority: P1)

A three-step Create tour with `Next`. On the last step, clicking `Next` closes the current tour view completely and does not leave overlay/backdrop DOM visible.

**Independent verification**: Playwright navigates to the third Create tip, clicks `Next`, then asserts both `.portal-onboarding-tour-popover` and `.tour-backdrop` are gone/hidden.

**Acceptance scenarios**:

1. **Dano.** The user is on the third tip, **when** presses `Next`, **then** popover and modal background are both cleaned up.
2. **Dano.** tour closed from final `Next`, ** when** page remains loaded, **then** no stale overlay blocks or visually covers the page.

## Requirements

- **FR-001**: Onboarding tour background opacity MUST be reduced from the current dark overlay while preserving modal page blocking during an active tip.
- **FR-002**: Create-page tour anchors for `Title`, `Dialog initiator` and `Opening message` MUST be attached to field title/label elements.
- **FR-003**: Clicking `Next` on the last available step MUST invoke the same cleanup path as closing the current tour view, removing popover and background.
- **FR-004**: Opt-out action MUST render as a link with text `Do not show this tips`, use warning orange, and still call the existing end-tour endpoint.
- **FR-005**: ZZXPH0ZZ/ZZXPH1ZZ navigation and `OK` action MUST render on separate rows.
- **FR-006**: In multi-step tour popovers, `Prev` MUST align left and `Next` MUST align right within the navigation row.
- **FR-007**: `OK` action MUST render wider than the compact default and centered in its own row.
- **FR-008**: Existing ZZXPH0ZZ/ZZXPH1ZZ, `OK`, step-shown persistence and global opt-out persistence MUST remain functional.
- **FR-009**: User-visible opt-out text MUST remain resource-backed to keep future localization via resx possible.
- **FR-010**: Fix MUST NOT change Database schema, auth, plan/quota logic, routes/controllers or frontend dependencies.

## Criteria for success

- **SC-001**: Pre-fix UI trace reproduces the owner-reported visual/control defects.
- **SC-002**: Post-fix UI trace passes for `/Chats/Create` multi-step tour and proves final `Next` cleanup.
- **SC-003**: Adjacent `FB-067` and `FIX-071` onboarding UI regressions still pass.
- **SC-004**: Focused onboarding backend/resource tests and `dotnet build Portal/Portal.csproj --no-restore` pass; no Database/env-template changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-073-build/out`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB067"|OnboardingTour"`.
- **UI checks**: new `Portal.UiTests/FIX-073-onboarding-tour-popover-polish.cs`; adjacent `Portal.UiTests/FIX-071-onboarding-tour-tip-styles.cs` and `Portal.UiTests/FB-067-onboarding-tour.cs`.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_073_onboarding_tour_popover_polish`; expected fail before production fix.
- **Post-fix UI Verification for Bugfix**: same filter must pass after fix.
- **Git branch/commit for bugfix**: final commit on `FIX-073-onboarding-tour-popover-polish`, message `fix(FIX-073): onboarding tour popover polish`.

## Assumptions

- "Title" in the owner request means the visible field label/title, not the whole `.form-group` container.
- `Do not show this tips` is intentionally kept exactly as owner-provided text.
- Lighter backdrop should still leave `.tour-backdrop` visible and page controls unavailable while a tip is active.
