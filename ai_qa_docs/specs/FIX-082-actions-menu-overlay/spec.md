# Feature specification: FIX-082 ActionsMenuButton dropdown overlay

**Feature Branch**: `FIX-082-actions-menu-overlay`
**Created.**: 2026-07-24
**Status**: Completed
**Input description**: “Me now appears as part of the table view; at one line it doesn’t fit, the right scrollbar appears, but you can’t scroll the element. Show the menu outside table view, on top.

## Purpose and boundaries

- **Purpose of the user script**: open row-level `ActionsMenuButton` in the table so that dropdown is displayed on top of the page and does not expand / scroll table view.
- **Outside the region**: Change in menu items, routes/controller behavior, menu colors, new UI framework/frontend pipeline.
- **User roles affected**: Authorized user Portal, working with row-level actions in tables.
- **BRD compliance**: Supports MVP scripts for managing chat templates and chat links.
- **backlog correspondence**: associated with `ZFB-005: Configure the chat template and `ZFB-006: Chat link management; separate `FIX-082`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-082`, closed status, source owner request 2026-07-24.
- **Git workflow**: Dedicated branch `FIX-082-actions-menu-overlay` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: fixing the consistency/usability UI for an existing MVP component without extending the product scope.

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: `ActionsMenuButton` dropdown remains a DOM descendant of the table/table-responsive area. One-line table dropdownbecomes part of the scrollable table view, can create a scrollbar and clipping artifact, and scroll does not give stablepick a point.
- **Expected behaviour**: dropdown is displayed on the outside table view page, on top of adjacent content, does not change the size of table-responsive and keeps trigger/menu alignment.
- **Reproducibility**: always for `ActionsMenuButton` inside constrained table views with few rows / insufficient vertical space.
- **Influence on the user/business**: row actions become hard or impossible to use in sparse tables.
- **Probable area of failure**: shared `Portal/Views/Shared/_ActionsMenuButton.cshtml`, common `Portal/wwwroot/css/style.css`, and shared JS in `Portal/wwwroot/js/script.js`.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-082-actions-menu-overlay.cs`; run filter `FullyQualifiedName~FIX_082_actions_menu_overlay`; expected fail because opened menu remains inside `.table-responsive` and can increase its scrollable extent.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: pages/tables that use `ActionsMenuButton`; direct regression target `Chat Templates -> Edit -> Links`.
- **Shapes affected**: existing menu item forms remain unchanged.
- **Affected tables/lists**: row-level Actions columns.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; owner requested overlay behavior outside table view.
- **Selected and agreed decision**: make shared `ActionsMenuButton` dropdown render as a top-level overlay while open, then restore it after close.
- **UILib reference examples**: `UILib/menu.html` and existing `ActionsMenuButton` docs in `docs/Portal-UI-Conventions.md`.
- **Component style**: Bootstrap dropdown semantics, Font Awesome icons, INSPINIA visual styling.
- **Portal UI Conventions**: update `ActionsMenuButton` convention so dropdown is positioned as overlay and must not participate in table overflow.

## User scripts and check *(required)*

### User Story 1 - Overlay menu in sparse tables (Priority: P1)

The user opens the actions menu at a single line of the Links table and sees the menu on top of the page, without the appearance of a scrollbar inside the table.

**Why is this a priority?**: This blocks the availability of actions in short tables.

**Independent verification**: Playwright opens Links tab with one seeded link, opens `ActionsMenuButton`, verifies menu is outside `.table-responsive`, visible, aligned to trigger and no table overflow expansion happens.

**Acceptance scenarios**:

1. **Dano.** Links table with one row, ** when** the user opens `ActionsMenuButton`, ** then** menu is displayed outside `.table-responsive`.
2. **Dano.** opened menu, ** when scrollable area table container is measured, ** then** open menu does not increase the ZZXPH0ZZ/ZZXPH1ZZ container.
3. **Dano.** Open menu, ** when the user selects the item, **then** the existing menu item behavior is saved.

### Border cases

- Near right viewport edge menu remains visible and right-aligned to trigger.
- Window scroll/resize closes or repositions menu without leaving detached DOM.
- Existing confirmation and modal item clicks continue to work because menu DOM is moved, not cloned.

## Requirements * (required)*

### Functional requirements

- **FR-001**: Opened `ActionsMenuButton` menu MUST render outside table/table-responsive containers.
- **FR-002**: Opened menu MUST NOT increase table container scrollable dimensions.
- **FR-003**: Menu positioning MUST keep the menu visible within the viewport where feasible.
- **FR-004**: Menu item forms, antiforgery tokens, JS hooks and Bootstrap modal triggers MUST keep working.

### Authorization and security

- **AUTH-001**: Existing owner-scoped authorization remains unchanged.
- **AUTH-002**: State-changing actions remain POST with antiforgery tokens.
- **AUTH-003: Identity APIs don't change.

### Data and models

- **Substances**: existing `ChatTemplate`, `ChatLink`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: no change.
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

- **Logated events**: no new logs required.
- **Runtime service debug panel**: Not used.
- **User errors**: no new user-facing errors.
- **Developer/operational errors**: Playwright diagnostic screenshot records before/after menu geometry.

## Success criteria * (required)*

### Measurable results

- **SC-001**: `Portal.UiTests/FIX-082-actions-menu-overlay.cs` fails before production fix and passes after implementation.
- **SC-002**: Opened menu is not a descendant of `.table-responsive`.
- **SC-003**: Opening menu does not increase table container scrollable dimensions.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- **Backend checks**: focused `Portal.Tests` for chat template/link contracts if needed; no backend behavior changes expected.
- **UI checks**: new `Portal.UiTests/FIX-082-actions-menu-overlay.cs`; adjacent `ActionsMenuButton` UI regressions.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_082_actions_menu_overlay`.
- **Post-fix UI Verification for Bugfix**: rerun same filter and selected adjacent menu tests.
- **Git branch/commit for bugfix**: `FIX-082-actions-menu-overlay`; expected final commit `fix(FIX-082): actions-menu-overlay`.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; use `docker compose -f Util/docker-compose.yml up --build -d` if Portal is not running or needs refreshed code.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Database project not touched.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Moving the existing menu node while open is safer than cloning because it preserves forms, antiforgery inputs and item event hooks.
- Shared behavior should apply to both Chat Templates list and Links list.
