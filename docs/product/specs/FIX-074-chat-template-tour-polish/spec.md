# Bugfix specification: FIX-074 Chat Template edit and onboarding tour follow- ups

**Feature Branch**: `FIX-074-chat-template-tour-polish`  
**Created.**: 2026-07-23  
**Status**: Implemented  
**Input description**: "Owner request: multiple Chat Templates -> Edit/Create, Links, onboarding tour and wrapper animation fixes."

## Purpose and boundaries

- **Purpose of the user script**: Remove annoying and blocking details in the first chat setup path: Bot-initiatedTemplate can be saved without Opening message, tour tips survive password-manager Escape and use the requestedcopy/steps, disabled tabs explain why they are unavailable, links are clickable, page refresh has no content animation,list delete is available with confirmation, and Opening/Closing message fields have localized inline help.
- **Outside the region**: new frontend pipeline/framework, Database changes beyond removing the obsolete Bot/OpeningMessage check constraint, changes to public ChatWebApp runtime behavior beyond opening links in a new tab, auth/Identity redesign, billing/plan logic, onboarding enrollment storage changes, DB-backed inline help.
- **User roles affected**: Authorized Portal user creating or editing Chat Templates; newly registered Portal user seeing onboarding tour.
- **BRD compliance**: `docs/Product.Name-BRD.md`, self-service setup of AI-managed chats and sharing client links.
- **backlog correspondence**: `docs/Feature-Backlog.md`: `FB-005`, `FB-006`, `FB-063`, `FB-067`.
- **Backlog closeout: not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-074`, open until pre/post trace, focused tests, build/schema checks and final commit.
- **Git workflow**: dedicated branch `FIX-074-chat-template-tour-polish` created before Bug Backlog/spec/tests/production changes; final commit required with message `fix(FIX-074): chat template tour polish`.
- **MVP/US market/out-of-scope check**: fixes improve the MVP first-chat setup path without expanding product scope.

## Current defect

- **Observable behavior**: Edit validation still requires `OpeningMessage` for Bot; pressing Esc after browser password-save prompt also closes the first tour tip; `Do not show this tips` is bold/oversized; tour copy is outdated and misses Save/Links/Create link guidance; disabled unsaved tabs have no hover explanation; Links URLs are plain text; `wrapper wrapper-content animated fadeInRight` animates content on refresh; Chat Templates list has no Delete action; Opening/Completion message inline help is missing.
- **Expected behaviour**: Bot can be selected without requiring an Opening message; Escape must not hide onboarding tips; opt-out copy is smaller normal-weight text; tour copy and steps match the owner-provided text; disabled tabs show `To edit settings save the template.` on hover; links are anchors opening client chat in a new tab; content wrappers on Chat Templates, Dashboard, Contacts, Calendars, Chat Sessions, Dialog Export and Usage & Limits do not animate on reload; list Delete uses shared Portal confirmation and existing delete endpoint; Opening/Closing help buttons use resource-backed inline help.
- **Reproducibility**: always in the described UI flows.
- **Influence on the user/business**: first-run onboarding can disappear accidentally, Chat Template save/edit can be blocked unnecessarily, and sharing/deleting templates requires extra navigation or manual copy.
- **Probable area of failure**: `ChatTemplateEditorViewModel` validation/resources/tests; `Portal/Views/Chats/*`; `Portal/wwwroot/js/portal-onboarding-tour.js`; `Portal/wwwroot/css/style.css`; wrapper classes in Razor views.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-074-chat-template-tour-polish.cs`, filter `FullyQualifiedName~FIX_074_chat_template_tour_polish`, expected fail/diagnostic before production changes.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates` list, `Chat Templates -> Create/Edit -> Template`, `Chat Templates -> Edit -> Links`, authenticated pages Dashboard, Contacts, Calendars, Chat Sessions, Dialog Export, Usage & Limits for wrapper animation check.
- **Shapes affected**: Chat Template editor; no new fields.
- **Affected tables/lists**: Chat Templates list and Chat Links list.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No, owner supplied exact behavior/copy.
- **Selected and agreed decision**: reuse Portal tabs, shared confirmation dialog, notification stack, resource-backed inline help and Bootstrap Tour adaptation; no new dependencies.
- **UILib reference examples**: reviewed `UILib/tour.html`, `UILib/buttons.html`, `UILib/tabs.html`, `UILib/table_basic.html`, `UILib/modal_window.html`, `UILib/notifications.html`, `UILib/form_basic.html`.
- **Component style**: keep existing INSPINIA/Bootstrap `ibox`, `table`, `btn`, Font Awesome icons and shared partials.
- **Portal UI Conventions**: Delete uses `data-confirm-form`; tabs keep stable headers/panes and disabled guard; notifications remain TempData stack.

## User scenarios and verification

### Save and explain Chat Template fields (Priority: P1)

User edits a bot-initiated chat template without an Opening message and can understand Opening/Closing message purpose from inline help.

**Independent verification**: UI or controller test posts Edit with `DialogInitiator=Bot` and empty `OpeningMessage`; Playwright verifies inline help buttons/text.

**Acceptance scenarios**:

1. **Dano.** existing template, when** user selects Bot and clears Opening message then saves, then** template saves without validation error.
2. **Dano.** Template tab, ** when** user clicks Opening/Closing help, ** then** popover shows the owner-provided help text from resources.

### User history 2 - Guided tour stays useful (Priority: P1)

New user sees requested tour copy and steps, and accidental Esc from browser password prompt does not dismiss the tour.

**Independent verification**: Playwright seeds eligible onboarding state, navigates through Chat Templates/Create/Edit/Links and asserts copy, Esc behavior and step order.

**Acceptance scenarios**:

1. **Dano.** first tour tip visible, ** when** user presses Esc, ** then ** popover remains visible.
2. **Dano.** tour flows from Chat Templates to Create/Edit/Links, ** when** each requested target is reached, **then** the requested title/content is visible.
3. **Dano.** opt-out link visible, ** when** user inspects it, ** then** text is smaller and normal-weight.

### User Story 3 - Links and list actions are effective (Priority: P2)

User can open a generated chat link directly from the Links list and delete templates from the Chat Templates list after confirmation.

**Independent verification**: Playwright checks link anchor target and list Delete confirmation modal/POST path.

**Acceptance scenarios**:

1. **Dano.** saved template with link, ** when** user opens Links tab, **then** link URL is clickable with `target="_blank"`.
2. **Dano.** Chat Templates list row, ** when** user clicks Delete, **then** shared confirmation dialog appears and confirmed action archives/deletes the owned template.

### Border cases

- Unsaved additional tabs remain visible/disabled and show the hover message without activating.
- Wrapper animation removal must not affect dropdown/profile menu animations.
- Public link anchor must be safe for missing/invalid URL values and should not expose hidden/deleted links.
- Inline help missing-resource behavior remains fail-closed.

## Requirements

- **FR-001**: `OpeningMessage` MUST be optional for Bot-initiated templates on Create/Edit and in view-model validation.
- **FR-002**: Existing bot runtime behavior MUST continue to handle missing opening text gracefully.
- **FR-003**: Tour Escape key handling MUST keep an active onboarding popover/backdrop visible.
- **FR-004**: `Do not show this tips` MUST render normal-weight and smaller than body/action button text.
- **FR-005**: Tour titles/content MUST match the exact owner-provided copy for Chat Templates, New template, Title, Chat initiator, Save, Links and Create link tips.
- **FR-006**: Tour MUST include a Save button tip, then a Links tab tip while the Template tab is active, then a Create button tip after the Links tab is active.
- **FR-007**: Disabled unsaved tabs MUST show hover text `To edit settings save the template.` and remain inaccessible.
- **FR-008**: Links list URLs MUST be clickable anchors opening in a new tab/window with safe `rel`.
- **FR-009**: `wrapper wrapper-content` on requested sections MUST not include `animated fadeInRight`.
- **FR-010**: Chat Templates list MUST provide Delete action with shared Portal confirmation and existing authorized POST delete behavior.
- **FR-011**: Opening message and Closing message MUST have resource-backed inline help buttons with the owner-provided text.
- **FR-012**: Fix MUST NOT add env-template, frontend dependency or DB-backed inline help changes; Database change MUST be limited to removing obsolete `CK_ChatTemplates_BotOpeningMessage`.

## Authorization and security

- Existing `[Authorize]` controller behavior and owner scoping remain in place.
- Delete remains POST + antiforgery through existing action.
- New external public link anchors use `target="_blank"` with `rel="noopener noreferrer"`.

## Data and models

- **Substances**: existing `ChatTemplate`, `ChatLink`, onboarding tour state.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL via EF Core.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

## Database and Database Project

- **Affected Database Project Objects**: `Database/dbo/Tables/ChatTemplates.sql`.
- **SQL security bindings**: not applicable; SQL users/logins/role memberships not added.
- **Expected schema diff**: drop obsolete `CK_ChatTemplates_BotOpeningMessage` so Bot-initiated templates can persist without `OpeningMessage`.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: no new data mutation beyond existing Chat Template delete/archive endpoint.
- **Remote target database for sync**: It doesn't apply.
- **Checking plan after schema sync**: publish Database project / schema compare should remove only `CK_ChatTemplates_BotOpeningMessage`; post-sync save Bot template with empty Opening message.

## Observations and errors

- **Logated events**: no new logging required; existing delete/save diagnostics remain.
- **Runtime service debug panel**: not applicable.
- **User errors**: existing validation/TempData notification patterns.
- **Developer/operational errors**: build/tests and no-secret/schema-diff checks.

## Criteria for success

- **SC-001**: Pre-fix UI trace captures current failures/diagnostics.
- **SC-002**: Post-fix UI trace passes for validation, tour, links, delete, inline help and wrapper animation assertions.
- **SC-003**: Focused backend/resource tests pass and Portal builds with 0 errors.
- **SC-004**: Database diff is limited to the obsolete Bot opening-message constraint; no env-template/frontend-pipeline changes are staged.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-074-build/out`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "ChatTemplateValidation"|ChatTemplateAuthorization|InlineHelp|OnboardingTour|FIX074"`.
- **UI checks**: `Portal.UiTests/FIX-074-chat-template-tour-polish.cs`; adjacent `FB-067`, `FIX-071`, `FIX-073`, `FIX-054`, `FB-063`, and Chat Links UI tests where relevant.
- **Pre-fix UI Verification for Bugfix**: run FIX-074 Playwright filter before production changes and record expected fail/diagnostic in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: rerun same filter after implementation and record pass.
- **Git branch/commit for bugfix**: current branch must be `FIX-074-chat-template-tour-polish`; final commit `fix(FIX-074): chat template tour polish`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: verify only `Database/dbo/Tables/ChatTemplates.sql` changed and only removes `CK_ChatTemplates_BotOpeningMessage`.

## Assumptions

- The requested text `Do not show this tips` is intentional and must stay exact.
- The owner request for "Closing message" maps to existing `CompletionMessage` label text change/help wording.
- One `FIX-074` tracks the owner-provided package because all items affect the same first-chat-template onboarding/edit path.
