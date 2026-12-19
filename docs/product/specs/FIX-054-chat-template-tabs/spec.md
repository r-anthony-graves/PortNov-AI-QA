# Feature: Chat Template unsaved tabs

**Feature Branch**: `FIX-054-chat-template-tabs`
**Created.**: 2026-07-03
**Status**: Draft
**Input description**: "On the Chat Templates page -> Create/Edit chat template, the current implementation displays messages in theall tabs if template is not saved; you need to show the message only on tab Template, switch to other tabsdisabled, Save/Cancel on all tabs”

## Purpose and boundaries

- **Purpose of the user script**: The owner of Portal on Create/Edit chat template understands that additional options are available after saving the template, without repetitive guard messages in each tab.
- **Outside the region**: changes in the composition of tabs, routes, backend save logic, tabular data Links/Events/Calendars/Webhooks, Database schema, tariffs/capabilities, new frontend dependencies.
- **User roles affected**: Authorized owner of the Portal account.
- **BRD compliance**: `docs/Product.Name-BRD.md`, setting up AI chat and prompt authoring.
- **backlog correspondence**: related `ZFB-060: System Templates and User Templates for System Prompt'; the underlying editor is associated with `FB-005`.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, `FIX-054`, source - owner review Create/Edit chat template tabs.
- **Git workflow**: dedicated branch `FIX-054-chat-template-tabs`; final commit is mandatory with `fix(FIX-054): chat template tabs` message.
- **MVP/US market/out-of-scope check**: The fix improves admin UX MVP without extending the product scope.

## Current defect

- **Observable behavior**: additional tabs are available on the unsaved Create page and individual tabs are displayed inside.`Save the chat template before creating links/configuring ...` messages; `Save` and `Cancel` are inside Template pane and disappear after switching to another tab.
- **Expected behaviour**: Before saving, only `Template` shows `Save this template to edit additional parameters`; all other tab headers disabled, visually lighter and without hover effect; `Save` and `Cancel` are available on all editor tabs.
- **Reproducibility**: always on `Portal/Views/Chats/Create.cshtml` via shared `_EditorTabs`; Save/Cancel issue is played on saved Edit when switching to non-Template tab.
- **Influence on the user/business**: The interface duplicates noisy messages, looks like a set of errors, and hides the main save / cancel actions when working with tabs.
- **Probable area of failure**: `Portal/Views/Chats/_EditorTabs.cshtml`, `_Editor.cshtml`, `_EditorScripts.cshtml`, tab partial guard alerts.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-054-chat-template-tabs.cs`, filter `FullyQualifiedName~FIX_054_chat_template_tabs`, expected fail before production fix.

## UI, navigation and coordination

- **Pages affected**: `Portal/Views/Chats/Create.cshtml`, `Portal/Views/Chats/Edit.cshtml` via shared `_EditorTabs`.
- **Shapes affected**: Save/Cancel action row moves outside Template pane while still submitting the same form.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: owner explicitly requested disabled additional tabs before save and a single Template-tab message.
- **Selected and agreed decision**: keep existing tab labels/order/hrefs; add unsaved-disabled state to non-Template tab headers; prevent click/query-string activation for unsaved additional tabs; render one Template-pane info alert; keep global Save/Cancel row below tab content.
- **UILib reference examples**: `UILib/tabs.html`, `UILib/tabs_panels.html`, `UILib/buttons.html`.
- **Component style**: Bootstrap/INSPINIA `nav nav-tabs`, `tab-content`, `btn btn-primary`, `btn btn-white`, Font Awesome icons.
- **Portal UI Conventions**: follows Tabs guidance: stable href/pane ids, synchronized active state, disabled pre-entity tabs visible but unavailable, no extra framework.

## User scenarios and verification

### User Story 1 - Unsaved tabs guard (Priority: P1)

Create chat template and sees one clear message in Template, while additional tabs are unavailable until the template is saved.

**Why is this a priority?**: This is the main owner-reported defect.

**Independent verification**: UI test opens `/Chats/Create`, checks the single message, verifies old repeated messages are absent, and verifies non-Template tabs cannot activate by click or `?tab=` query.

**Acceptance scenarios**:

1. **Dano.** unsaved Create page, **when** page renders, **then** Template tab shows `Save this template to edit additional parameters`.
2. **Dano.** unsaved Create page, ** when** user clicks Links/Events/Calendars/Webhooks, **then ** Template remains active and no old `Save the chat template before...` messages appear.

### User history 2 - Persistent editor actions (Priority: P1)

`Save` and `Cancel` actions after switching to any tab.

**Why is this a priority?**: owner explicitly requested Save/Cancel on all tabs, not only the first.

**Independent verification**: UI test opens saved Edit page, switches through all tab headers and checks shared Save/Cancel action row remains visible.

**Acceptance scenarios**:

1. **Dano.** Save Edit page, ** when** user opens Links tab, ** Then** Save and Cancel are still visible.
2. **Dano.** Save and Cancel remain visible without changing tab-specific forms.

### Border cases

- `?tab=links` on unsaved Create must resolve back to Template.
- Saved template tabs remain navigable even if inner controls are disabled by capability/service state.
- Tab-specific Save buttons for Links/Events/Calendars/Webhooks remain unchanged.
- No old unsaved guard strings should be rendered in non-Template panes.

## Requirements

### Functional requirements

- **FR-001**: Unsaved Create MUST render exactly one unsaved-template info message in Template tab with text `Save this template to edit additional parameters`.
- **FR-002**: Unsaved Create MUST mark all non-Template tab headers disabled with lighter text, `aria-disabled=true`, and no hover visual change.
- **FR-003**: Unsaved Create MUST prevent click and query-string activation of non-Template tabs.
- **FR-004**: Links, Client notification templates, Events, Calendars and Webhooks panes MUST NOT render their old `Save the chat template before...` messages.
- **FR-005**: Save and Cancel actions for the main Chat Template form MUST remain visible outside the active tab pane on Create and Edit.
- **FR-006**: Existing tab labels, ids, hrefs, tab-specific forms and POST routes MUST remain unchanged.

### Authorization and security

- **AUTH-001**: Existing authenticated owner-only Chat Templates access remains unchanged.
- **AUTH-002**: Existing POST/CSRF behavior remains unchanged; global Save still submits the same antiforgery-protected template form.
- **AUTH-003**: No Identity APIs are changed.

### Data and models

- **Substances**: existing `ChatTemplate` and tab view models.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL via EF Core.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: not applicable; FIX-054 does not owe stage/include `Database/Security/*`.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: No need.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: server logging does not change.
- **Runtime service debug panel**: not used.
- **User errors**: one Template-tab info alert; tab-specific operation errors remain existing notifications/validation.
- **Developer/operational errors**: UI regression captures tab disabled and action-row contract.

## Criteria for success

- **SC-001**: Pre-fix UI test fails on current repeated messages/clickable tabs/action-row placement; post-fix same test passes.
- **SC-002**: Adjacent Chat Template UI regression remains passing.
- **SC-003**: `dotnet build Portal/Portal.csproj --no-restore` passes; no Database/env changes are staged for FIX-054.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: run relevant `Portal.Tests` filters covering Chat Template editor/save behavior if available.
- **UI checks**: `Portal.UiTests/FIX-054-chat-template-tabs.cs`; adjacent `Portal.UiTests/FB-060-system-user-templates.cs` if runtime is available.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_054_chat_template_tabs` before production fix.
- **Post-fix UI Verification for Bugfix**: rerun same filter and adjacent UI regression after production fix.
- **Git branch/commit for bugfix**: commit only FIX-054 files on `FIX-054-chat-template-tabs`.
- **Launching UI tests**: follow `AGENTS.md` readiness flow for `http://localhost:64921/Chats`; use `UiBrowserLauncher`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema changes; verify no Database files staged for FIX-054.
- **Feature Backlog Closeout: Not applicable.

## Assumptions

- Existing branch `FIX-054-chat-template-tabs` remains the correct dedicated branch after the previous reverted attempt.
- Save/Cancel means the main Chat Template editor actions; tab-specific Save buttons remain local to their own panes.
