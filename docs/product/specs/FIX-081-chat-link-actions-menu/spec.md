# Feature specification: FIX-081 Chat Template Links actions menu

**Feature Branch**: `FIX-081-chat-link-actions-menu`
**Created.**: 2026-07-24
**Status**: Completed
**Input description**: "Similarly modify the list of links in Chat Templates -> Edit -> Links: in the Actions column, make the same ActionsMenuButton and move the current buttons to the menu."

## Purpose and boundaries

- **Purpose of the user script**: Replace the set of individual buttons in `Chat Templates -> Edit -> Links -> Actions` with the compact reusable `ActionsMenuButton`.
- **Outside the region**: new link actions, changing routes/controller behavior, changing the URL input/copy/open input-group actions, new UI framework or frontend pipeline.
- **User roles affected**: Authorized Portal user managing chat template links.
- **BRD compliance**: Supports MVP script management chat links.
- **backlog correspondence**: associated with `ZFB-006: Chat link management; uses reusable `ActionsMenuButton` from ZZXPH1ZZ/ZZXPH2ZZ.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-081`, closed status, source owner request 2026-07-24.
- **Git workflow**: Dedicated branch `FIX-081-chat-link-actions-menu` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: Fix UI consistency for MVP link management without extending product scope.

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: Links tab still renders a wide `.chat-link-actions-grid` with standalone buttons in `Actions`, unlike the newer Chat Templates list.
- **Expected behaviour**: Links row renders one `ActionsMenuButton`; current actions are available inside dropdown with icons, no `btn-*` color classes, and existing enabled/disabled/confirmation behavior preserved.
- **Reproducibility**: always on `/Chats/Edit/{id}?tab=links` for a template with at least one link.
- **Influence on the user/business**: inconsistent Portal UI, noisy row-level actions and mismatched reusable component usage.
- **Probable area of failure**: `Portal/Views/Chats/_LinksTab.cshtml`; shared component extension in `Portal/Models/Shared/ActionsMenuButtonViewModels.cs` and `_ActionsMenuButton.cshtml`.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-081-chat-link-actions-menu.cs`; run filter `FullyQualifiedName~FIX_081_chat_link_actions_menu`; expected fail because no `[data-actions-menu-button]` exists in link actions cell and legacy `.chat-link-actions-grid` remains.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: `Chat Templates -> Edit -> Links`.
- **Shapes affected**: existing POST actions `RegenerateLink`, `ActivateLink`, `DeactivateLink`, `DeleteLink`; existing modal buttons for Send/QR/Edit.
- **Affected tables/lists**: Links table Actions column.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; owner requested the same `ActionsMenuButton` pattern.
- **Selected and agreed decision**: use shared partial `_ActionsMenuButton` with menu items for `Send Link`, `Create QR`, `Edit Link`, `Regenerate`, activate/deactivate and `Delete Link`.
- **UILib reference examples**: `UILib/menu.html`; existing `ActionsMenuButton` docs in `docs/Portal-UI-Conventions.md`.
- **Component style**: Bootstrap dropdown, Font Awesome icons, shared confirmation dialog.
- **Portal UI Conventions**: follows `ActionsMenuButton`, confirmation dialog and notifications conventions.

## User scripts and check *(required)*

### User history 1 - Link row actions menu (Priority: P1)

The user opens the Links tab and manages the link via the compact actions menu instead of a row full of buttons.

**Why is this a priority?**: This is the visible consistency defect in core link workflow.

**Independent verification**: Playwright opens `/Chats/Edit/{templateId}?tab=links`, finds seeded link row, opens `ActionsMenuButton`, verifies all existing actions and confirmation wiring.

**Acceptance scenarios**:

1. **Dano.** link row in Links tab, ** when** the page is displayed, ** then** Actions cell contains one `ActionsMenuButton` and no legacy action grid.
2. **Dano.** Open menu, ** when** the user views items, **then** `Send Link`, `Create QR`, `Edit Link`, `Regenerate`, ZZXPH4ZZ/ZZXPH5ZZ and `Delete Link` are available with Font Awesome icons and no color classes.
3. **Dano.** destructive/state-changing menu items, ** when** the user clicks `Delete Link` or `Disable Link`, **then** shares confirmation dialog opens.

### Border cases

- Inactive or limit-reached links keep disabled `Send Link` and/or `Create QR`.
- Custom identifier links keep disabled `Regenerate`.
- Active links show `Disable Link`; inactive links show `Resume Activity`.
- URL input-group copy/open actions remain outside this menu and keep existing behavior.

## Requirements * (required)*

### Functional requirements

- **FR-001**: Links Actions cell MUST render one reusable `ActionsMenuButton`.
- **FR-002: Existing standalone row-level action buttons MUST be moved into dropdown menu.
- **FR-003: Menu items MUST preserve existing JS hooks for send, QR and edit modals.
- **FR-004: POST actions MUST preserve antiforgery and shared confirmation where currently used.
- **FR-005**: Menu items MUST NOT include color button classes (Z`btn-primary`, `btn-warning`, `btn-danger`, etc.).

### Authorization and security

- **AUTH-001**: Existing owner-scoped controller authorization remains unchanged.
- **AUTH-002**: State-changing actions remain POST with antiforgery tokens.
- **AUTH-003: Identity APIs don't change.

### Data and models

- **Substances**: existing `ChatTemplate`, `ChatLink`, `ChatLinkServer`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL through EF Core.
- **Business settings/tariffs/limits**: no change.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings: not applicable; environment-specific SQL users/logins/role memberships not affected.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: no new logs required.
- **Runtime service debug panel**: Not used.
- **User errors**: existing modal/notification behavior remains.
- **Developer/operational errors**: Playwright artifacts capture UI contract before/after fix.

## Success criteria * (required)*

### Measurable results

- **SC-001**: `Portal.UiTests/FIX-081-chat-link-actions-menu.cs` fails before production fix and passes after implementation.
- **SC-002**: Links actions cell has exactly one `[data-actions-menu-button]` and zero `.chat-link-actions-grid`.
- **SC-003**: Dropdown exposes all six existing row actions for active random links with correct icons and confirmation wiring.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~Portal.Tests.Chats.ChatLink`.
- **UI checks**: new `Portal.UiTests/FIX-081-chat-link-actions-menu.cs`; adjacent Links action tests as needed.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_081_chat_link_actions_menu`.
- **Post-fix UI Verification for Bugfix**: rerun same filter and selected adjacent Links tests.
- **Git branch/commit for bugfix**: `FIX-081-chat-link-actions-menu`; expected final commit `fix(FIX-081): chat-link-actions-menu`.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; use `docker compose -f Util/docker-compose.yml up --build -d` if Portal is not running or needs refreshed code.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Database project not touched.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- The URL input-group copy/open controls stay in the URL column and are not part of the Actions menu request.
- Existing `ActionsMenuButton` can be extended with generic button attributes to support JS/modal actions.
- Existing link action labels remain unchanged.
