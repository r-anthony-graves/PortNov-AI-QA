# Bugfix specification: FIX-089 Quick Setup template name

**Feature Branch**: `FIX-089-quick-setup-template-name`  
**Created.**: 2026-08-14  
**Status**: Draft  
**Input description**: "Quick Setup: compact System Templates buttons and ask selected-template chat name before artifact creation"

## Purpose and boundaries

- **Purpose of the user script**: authorized Portal user can quickly choose a System Template, see compact readable template buttons, provide an informative client-visible chat title, then continue through calendar/confirmation/link creation.
- **Outside the region**: custom-description LLM prompt generation changes, User Templates listing, file attachments, Quick Setup transcript retention policy, public ChatWebApp UI, tariff/quota changes, new frontend framework or pipeline.
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP prompt-based chat setup and public chat link creation.
- **backlog correspondence**: `docs/Feature-Backlog.md` item `FB-071: Quick Setup agent`; bugfix tracked as `FIX-089`.
- **Backlog closeout**: not applicable to backlog feature
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-089`, open until pre/post UI trace, focused tests, build/no-schema checks and final commit complete.
- **Git workflow**: dedicated branch `FIX-089-quick-setup-template-name` created before backlog/spec/tests/production changes; final commit `fix(FIX-089): quick setup template name` is required.
- **MVP/US market/out-of-scope check**: in-scope MVP Quick Setup usability correction; no market-specific regulated behavior change.

## Current defect

- **Observable behavior**: Quick Setup renders System Templates as wide white buttons that consume too much vertical space; selecting a System Template uses the system template label as Chat Template title without asking the user what client-visible chat name should be created.
- **Expected behaviour**: System Templates render as compact phrase-width buttons using success outline styling and wrap across multiple rows; selected-template flow asks for a chat title before calendar name/confirmation, explains in English that this title is shown to clients when they open the link, validates the entered title and uses it for the created Chat Template.
- **Reproducibility**: always on `/QuickSetup` with active System Templates.
- **Influence on the user/business**: dense template catalogs are hard to scan and generated public chats can show internal/system-template labels instead of customer-friendly names.
- **Probable area of failure**: `Portal/Views/QuickSetup/Index.cshtml`, `Portal/wwwroot/css/style.css`, `Portal/wwwroot/js/quick-setup.js`, `Portal/Services/QuickSetup/QuickSetupAgentOrchestrator.cs`, Quick Setup view models/tests.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-089-quick-setup-template-name.cs`; filter `FullyQualifiedName~FIX_089_quick_setup_template_name`; expected fail before production fix because template buttons are not success-outline compact controls and selecting a non-calendar template shows confirmation instead of asking for chat title.

## UI, navigation and coordination

- **Pages affected**: `Quick Setup`.
- **Shapes affected**: Quick Setup chat composer input placeholder/route while selected-template flow awaits chat title.
- **Affected tables/lists**: System Templates inline option list in the chat transcript.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: owner explicitly requested phrase-width multi-row `btn success outline` buttons and selected-template name prompt.
- **Selected and agreed decision**: render template options as wrapping compact `btn btn-outline btn-success` buttons; after selection, ask "What should this chat be called? This title will be shown to clients when they open the link, so choose an informative name." and treat the next composer message as selected-template chat title.
- **UILib reference examples**: `UILib/buttons.html`, `UILib/chat_view.html`, `UILib/form_basic.html`; adapted to existing Quick Setup ibox/chat panel without new dependencies.
- **Component style**: existing `_Layout`, `_Navigation`, ibox, Bootstrap button classes and Font Awesome are reused; Quick Setup remains a scoped chat-like panel.
- **Portal UI Conventions**: follows shared layout/notification guidance; no destructive confirmation dialog or tabs are introduced.

## User scenarios and verification

### User history 1 - Compact template selection (Priority: P1)

User opens Quick Setup and sees System Templates as concise action buttons that wrap naturally instead of full-width rows.

**Why is this a priority?**: it fixes the first visible usability issue in the Quick Setup entry point.

**Independent verification**: open `/QuickSetup` with several active System Templates and assert options use success outline classes, have width close to their phrase content and wrap within the template list.

**Acceptance scenarios**:

1. **Dano.** active System Templates exist, ** when** user opens `/QuickSetup`, **then** each template option uses `btn-outline btn-success` styling.
2. **Dano.** Several template options exist, ** when** they are rendered, ** then** buttons occupy phrase-width, wrap to multiple rows as needed and do not stretch to transcript width.

### User History 2 - Selected-template chat name (Priority: P1)

User selects a System Template and must name the chat before Quick Setup can create artifacts.

**Why is this a priority?**: it prevents client-facing links from showing internal template labels and preserves the "always confirm before artifacts" rule with better naming.

**Independent verification**: select a non-calendar System Template, verify chat-title prompt appears and no confirm button is shown; enter a valid name, then verify confirmation summary uses that name and artifacts are still not created until confirmation.

**Acceptance scenarios**:

1. **Dano.** Selected user a non-calendar System Template, ** when** the template is accepted, **then** Quick Setup asks for chat title and explains it is shown to clients when they open the link.
2. **Dano.** Quick Setup is waiting chat title, ** when ** user enters a blank or too-long title, ** then ** artifacts are not created and a safe validation asks for a title message between 1 and 160 characters.
3. **Dano.** user enters a valid title, ** when** Quick Setup prepares confirmation, **then** confirmation summary names the Chat Template using the entered title.
4. **Dano.** Selected template implies calendar usage, ** when** user enters the chat title, ** Then ** Quick Setup next asks only for Calendar name before confirmation.

### Border cases

- Existing custom-description flow remains unchanged and can still generate titles via LLM.
- Selecting System Template must not call LiteLLM.
- Confirmation button must not be shown before chat title is accepted.
- Fresh GET/page leave reset behavior remains unchanged.
- Raw transcript persistence keeps the selected template, title prompt and user-provided chat title.

## Requirements

### Functional requirements

- **FR-001: Quick Setup MUST render System Template options as compact wrapping `btn-success` outline buttons.
- **FR-002**: Selected System Template flow MUST ask the user for a chat title before calendar-name request or setup confirmation.
- FR-003: The chat-title prompt MUST explain in English that the title is shown to clients when they open the link and should be informative.
- The entered chat title MUST be validated as non-empty and at most 160 characters before it is stored in the selected-template draft.
- **FR-005**: Selected-template flow MUST continue to create artifacts only after setup summary confirmation.
- **FR-006**: Selected-template flow MUST continue using the selected System Template body as the created Chat Template system prompt.
- **FR-007**: Calendar intent for selected templates MUST run after chat title is accepted and before setup confirmation.

### Authorization and security

- **AUTH-001**: no new roles/policies; `/QuickSetup` remains `[Authorize]`.
- **AUTH-002**: existing CSRF-protected POST pattern remains required for message/template/calendar/confirm endpoints.
- **AUTH-003**: no Identity API changes.

### Data and models

- **Substances**: existing `QuickSetupConversation`, `QuickSetupConversationMessage`, `SystemPromptTemplate`, `ChatTemplate`.
- **Changes to ApplicationDbContext/EF Core models**: no schema changes expected; view response may add a non-persisted flag for chat-title input state.
- **Source of business data**: existing MS SQL Quick Setup transcript tables and existing Chat Template tables.
- **Business settings/tariffs/limits**: no change.
- **File configuration**: no env changes.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings: not applicable; no SQL users/logins/role memberships.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It doesn't apply.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: existing Quick Setup selected-template/finalization logs remain sufficient; raw chat title is stored in transcript but not added to Serilog logs.
- **Runtime service debug panel**: not used.
- **User errors**: invalid chat title returns an assistant validation message in the transcript.
- **Developer/operational errors**: focused backend tests and UI trace cover state transitions.

## Criteria for success

- **SC-001**: Focused pre-fix UI test fails on current behavior and post-fix UI test passes for compact buttons plus selected-template title prompt.
- **SC-002**: Selected non-calendar template creates no confirm button until user enters a valid chat title; confirmation summary uses that title.
- **SC-003**: Focused backend Quick Setup tests and Portal build pass; no Database/env changes are introduced.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: focused `Portal.Tests` Quick Setup selected-template flow tests for title prompt, validation, non-calendar confirmation and calendar follow-up order.
- **UI checks**: `Portal.UiTests/FIX-089-quick-setup-template-name.cs`, desktop viewport, compact button geometry/classes, selected-template title prompt and confirmation summary.
- **Pre-fix UI Verification for Bugfix**: run focused FIX-089 UI test before production code changes; expected fail on current full-width/white buttons and missing title prompt.
- **Post-fix UI Verification for Bugfix**: rerun same focused UI test after fix and record pass in `quickstart.md`.
- **Git branch/commit for bugfix**: branch `FIX-089-quick-setup-template-name`; final commit `fix(FIX-089): quick setup template name`.
- **Launching UI tests**: check `http://localhost:64921/Chats`; if needed run `docker compose -f Util/docker-compose.yml up --build -d`; then `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_089_quick_setup_template_name`; stop compose stack if it was started only for this run.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema change; run source diff/no-schema check.
- **Feature Backlog Closeout: Not applicable.

## Assumptions

- User-facing Quick Setup copy remains English as in FB-071.
- The selected System Template label remains stored as template source metadata, but it is no longer used as the created Chat Template title.
- A typed free-text phrase that resembles a template name remains custom-description flow unless it is a real click on a template button.
