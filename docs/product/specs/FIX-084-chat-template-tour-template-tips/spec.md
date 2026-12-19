# Bugfix specification: FIX-084 Chat Template tour template tips

**Feature Branch**: `FIX-084-chat-template-tour-template-tips`  
**Created.**: 2026-07-25  
**Status**: Draft  
**Input description**: In Chat Templates add tour tip to system templates and user templates before the current Save tour tip.

## Purpose and boundaries

- **Purpose of the user script**: The new user in the onboarding tour should see that in the form of Chat Template there are ready-made system/prompt templates and personal user templates, before the tour offers to save template.
- **Outside the region**: Change in saving behavior, catalogs, user template CRUD, inline help, tabs, links, Database schema, env configuration, new UI framework/pipeline.
- **User roles affected**: Authorized user Portal, enrolled in onboarding tour.
- **BRD compliance**: `docs/Product.Name-BRD.md`, setting up AI chat and guided onboarding for MVP.
- **backlog correspondence**: `docs/Feature-Backlog.md` items `FB-060` and `FB-067`; bugfix tracked as `FIX-084`.
- **Backlog closeout**: not applicable to backlog feature
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-084`, status open until pre/post UI trace and checks complete.
- **Git workflow**: dedicated branch `FIX-084-chat-template-tour-template-tips` created before backlog/spec/tests/production changes; final commit `fix(FIX-084): chat template tour template tips` is required.
- **MVP/US market/out-of-scope check**: in-scope MVP polish for Chat Templates onboarding; no market-specific or regulated behavior change.

## Current defect

- **Observable behavior**: on `Chat Templates -> Create`, tour order is `Title`, `Dialog initiator`, then current `Save chat template`; system/prompt templates and user templates sections are skipped.
- **Expected behaviour**: before existing `Save chat template`, tour shows separate steps for system templates and user templates.
- **Reproducibility**: always when the create-page onboarding steps are pending.
- **Influence on the user/business**: new users can miss reusable prompt template capabilities before saving the first chat.
- **Probable area of failure**: `Portal/Services/Onboarding/OnboardingTourKeys.cs`, resource-backed tour text, and create-page Razor anchors.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-084-chat-template-tour-template-tips.cs`; filter `FullyQualifiedName~FIX_084_chat_template_tour_template_tips`; expected fail because the third/fourth create-page tips are missing before Save.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates -> Create` and the same shared editor markup used by Edit.
- **Shapes affected**: Chat Template editor form, System Prompt template selector column.
- **Affected tables/lists**: User Templates list only as a tour anchor target; no row/action behavior changes.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Owner explicitly requested two tips before Save.
- **Selected and agreed decision**: insert two create-page tour steps before existing Save step, anchored to labels/sections for system templates and user templates.
- **UILib reference examples**: `UILib/tour.html`; existing Bootstrap Tour/Portal onboarding pattern from `FB-067` is reused.
- **Component style**: existing Bootstrap Tour popover, INSPINIA/Bootstrap form layout and Font Awesome assets remain unchanged.
- **Portal UI Conventions**: no tabs/confirmation/notification changes; existing tour and form patterns preserved.

## User scenarios and verification

### User Story 1 - Template tips before Save (Priority: P1)

Create chat template and sees prompt template guidance before the Save step.

**Why is this a priority?**: This is the requested ordering bug and the only behavior change.

**Independent verification**: seed onboarding state with shell/index steps already shown, open `/Chats/Create`, click Next through create-page tips, and assert order/title/body before Save.

**Acceptance scenarios**:

1. **Dano.** tour state has `Title` and `Dialog initiator` pending on `/Chats/Create`, ** when** user clicks Next after dialog initiator, **then** the next tip describes system/prompt templates rather than Save.
2. **Dano.** system templates tip is visible, ** when** user clicks Next, ** then** user templates tip is visible.
3. **Dano.** user templates tip is visible, ** when** user clicks Next, **then** the existing `Save chat template` tip is visible with current copy.

### Border cases

- Missing resource for a new step must omit that step rather than show a resource key.
- Missing target anchor should not break the rest of the tour; the UI test verifies real anchors exist.
- Existing shown-step persistence must keep using page/step keys and mark completion only after new displayable steps are shown.

## Requirements

### Functional requirements

- **FR-001**: Portal MUST define create-page onboarding step `system-templates` before `user-templates` and before `save-template`.
- **FR-002**: Portal MUST provide resource-backed title/content for both new steps.
- **FR-003**: Chat Template editor MUST expose stable tour anchors on the system/prompt templates label and user templates label/section.
- **FR-004**: Existing Save tour step key, text, placement and persistence behavior MUST remain compatible.

### Authorization and security

- **AUTH-001**: no new roles/policies; tour remains available only through existing authenticated Portal flow.
- **AUTH-002**: no new POST/state-changing action.
- **AUTH-003**: no Identity API changes.

### Data and models

- **Substances**: `OnboardingTourState`, `OnboardingTourStepState` existing rows may store two new step keys when shown.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL onboarding state.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings: not applicable.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It doesn't apply.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: existing onboarding service warnings for missing resources/lookup failures remain sufficient.
- **Runtime service debug panel**: not used.
- **User errors**: no new user-facing errors.
- **Developer/operational errors**: UI/backend tests cover missing keys/order.

## Criteria for success

- **SC-001**: Create-page tour order is `title`, `bot-initiator`, `system-templates`, `user-templates`, `save-template`.
- **SC-002**: Focused UI test passes after failing pre-fix.
- **SC-003**: Focused onboarding backend/resource tests and Portal build pass; no Database/env changes are introduced.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: focused `Portal.Tests` onboarding/resource tests that validate create-page steps and resource-backed content.
- **UI checks**: `Portal.UiTests/FIX-084-chat-template-tour-template-tips.cs`, desktop viewport via `UiBrowserLauncher`.
- **Pre-fix UI Verification for Bugfix**: run focused FIX-084 UI test before production code changes; expected fail on missing system/user template tips.
- **Post-fix UI Verification for Bugfix**: rerun same focused UI test after fix and record pass in `quickstart.md`.
- **Git branch/commit for bugfix**: branch `FIX-084-chat-template-tour-template-tips`; final commit `fix(FIX-084): chat template tour template tips`.
- **Launching UI tests**: check `http://localhost:64921/Chats`; if needed run `docker compose -f Util/docker-compose.yml up --build -d`; then `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_084_chat_template_tour_template_tips`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema change; diff scan only.
- **Feature Backlog Closeout: Not applicable.

## Assumptions

- The owner's "system templates" refers to the current system/prompt template selector area, even if visible label text is later polished.
- The new user templates tip should be shown even when the list is empty/unavailable because it explains the capability and existing empty state.
- Existing saved user tour states that already completed the create page should not be reset.
