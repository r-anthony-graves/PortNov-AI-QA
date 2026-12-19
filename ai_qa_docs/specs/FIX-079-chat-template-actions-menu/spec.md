# Bugfix: Chat Templates Actions menu

**Feature Branch**: `FIX-079-chat-template-actions-menu`  
**Created.**: 2026-07-24  
**Status**: Completed  
**Input description**: In Chat Templates, replace the current Edit and Delete buttons in Actions 2 with the templatesthis element (call it ActionsMenuButton and document it under that name so you can reuse it), cssenter into the general project file and by clicking on this button show the menu similar to the current User settings menu. ButtonsEdit and Delete bring the icons, but don't bring the color.

## Purpose and boundaries

- **Purpose of the user script**: make the `Actions` column in the `Chat Templates` list more compact through a single trigger menu and prepare the reused Portal pattern `ActionsMenuButton`.
- **Outside the region**: New CRUD actions, routes/controller behavior change, confirmation dialog change, new frontend dependencies/frameworks, Database/schema/config changes.
- **User roles affected**: An authenticated Portal user who manages their chat templates.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Portal template management.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-005: Set up a chat template.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-079`, status open until verification and commit.
- **Git workflow**: Dedicated branch `FIX-079-chat-template-actions-menu` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: UI polish stays inside MVP Portal management flow and uses existing English UI copy.

## Current defect

- **Observable behavior**: `Chat Templates` list renders separate inline `Edit` and colored `Delete` buttons in each row.
- **Expected behaviour**: each row renders one `ActionsMenuButton`; clicking it opens a Bootstrap dropdown like `User settings`; `Edit` and `Delete` are menu items with icons and no inherited button color classes.
- **Reproducibility**: always on `/Chats` when at least one chat template exists.
- **Influence on the user/business**: UI polish/readability issue; destructive color in a dense table distracts from primary scanning.
- **Probable area of failure**: `Portal/Views/Chats/Index.cshtml` action cell and shared Portal CSS.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-079-chat-template-actions-menu.cs`; expected fail/diagnostic before production changes because `[data-actions-menu-button]` is absent and standalone `Edit`/`Delete` buttons are visible.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates` list (`/Chats`).
- **Shapes affected**: existing delete POST form remains antiforgery-protected and shared-confirmation driven.
- **Affected tables/lists**: `Chat Templates` table, `Actions` column.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Owner explicitly requested the three-dot control and dropdown behavior.
- **Selected and agreed decision**: reusable `ActionsMenuButton` partial/model, common CSS in `Portal/wwwroot/css/style.css`, dropdown markup based on existing Bootstrap `User settings` menu.
- **UILib reference examples**: `UILib/menu.html` for the three-dot trigger prototype; `UILib/table_basic.html` for table density; `Portal/Views/Shared/_Navigation.cshtml` user settings dropdown as existing implementation reference.
- **Component style**: existing Razor partial, Bootstrap dropdown, Font Awesome icons, INSPINIA `.dropdown-menu`.
- **Portal UI Conventions**: shared confirmation dialog remains for delete; no native confirm/alert; no new framework or pipeline.

## User scenarios and verification

### User history 1 - Compact row actions (Priority: P1)

Authenticated user opens `Chat Templates`, scans templates, and opens row actions from one compact menu button.

**Why is this a priority?**: this is the full requested user-visible change.

**Independent verification**: Playwright opens `/Chats`, finds seeded template row, clicks `ActionsMenuButton`, and verifies `Edit`/`Delete` menu items.

**Acceptance scenarios**:

1. **Dano.** at least one chat template exists, ** when** user opens `/Chats`, **then** row actions show one `ActionsMenuButton` and no standalone ZZXPH2ZZ/ZZXPH3ZZ buttons.
2. **Dano.** row action menu is closed, ** when** user clicks `ActionsMenuButton`, **then** menu opens with `Edit` and `Delete` items with `fa-pencil` and `fa-trash`.
3. **Dano.** menu is open, ** when** user clicks `Delete`, **then** existing shared confirmation dialog opens for the existing delete POST form.

### Border cases

- Empty templates state remains unchanged.
- Menu aligns right inside narrow actions column and does not resize table rows.
- Delete action keeps antiforgery and shared confirmation wiring.

## Requirements

### Functional requirements

- **FR-001: The system MUST render one reusable `ActionsMenuButton` in each non-empty `Chat Templates` row action cell.
- **FR-002**: `ActionsMenuButton` MUST visually use three centered dots with green border and white background from `UILib/menu.html`, with CSS in common `Portal/wwwroot/css/style.css`.
- **FR-003**: Clicking `ActionsMenuButton` MUST open a Bootstrap dropdown analogous to the `User settings` menu.
- **FR-004**: Menu items MUST include `Edit` and `Delete` with Font Awesome icons and no `btn-*` color classes.
- **FR-005**: `Delete` MUST continue using the shared Portal confirmation dialog and existing `ChatsController.Delete` POST route.
- **FR-006: The reusable pattern MUST be documented as `ActionsMenuButton`.

### Authorization and security

- **AUTH-001**: Existing `ChatsController` authorization/owner checks remain unchanged.
- **AUTH-002**: Delete remains a POST with antiforgery token and shared confirmation before submit.
- **AUTH-003**: No Identity changes.

### Data and models

- **Substances**: no business entity changes; small shared view model for reusable menu rendering.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing chat template list data.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: Not applicable.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: no new server events; existing edit/delete routes keep current behavior.
- **Runtime service debug panel**: Not used.
- **User errors**: existing confirmation/notifications remain unchanged.
- **Developer/operational errors**: UI regression test covers dropdown contract.

## Criteria for success

### Measurable results

- **SC-001**: `Portal.UiTests` `FIX_079_chat_template_actions_menu` passes after implementation.
- **SC-002**: `Portal/Portal.csproj` builds without new errors.
- **SC-003**: Source scan confirms no Database/env/schema changes for this fix.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- **Backend checks**: no backend branching changes; build plus UI delete confirmation wiring check.
- **UI checks**: `Portal.UiTests/FIX-079-chat-template-actions-menu.cs` with desktop viewport; checks component markup, menu items, icons, no colored button classes, shared confirmation dialog.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_079_chat_template_actions_menu` before production changes; expected fail/diagnostic on missing `ActionsMenuButton`.
- **Post-fix UI Verification for Bugfix**: rerun the same filter after implementation and record pass.
- **Git branch/commit for bugfix**: final commit on `FIX-079-chat-template-actions-menu`, stage only fix files.
- **Launching UI tests**: follow standard `/Chats` readiness and compose fallback from `AGENTS.md`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: No Database project changes; source scan/status check only.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Existing Bootstrap dropdown JavaScript is available through the shared layout.
- `ActionsMenuButton` may initially support link items and confirm-form POST items, which covers current `Chat Templates` usage and future common row menus.
