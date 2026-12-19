# Fetch specification: Navbar-minimalize condition

**Feature Branch**: `FIX-008-navbar-minimalize-state`
**Created.**: 2026-05-17
**Status**: Closed
**Input description**: "The navbar-minimalize button does not save the state, after the menu collapse it again becomes the same.labels when clicking on any link from the left menu. Replace the symbol with fa fa-toggle-left.fa fa fa-toggle-right for display

## Purpose and boundaries

- **Purpose of the user script**: An authorized Portal user can turn off the left menu, click on sidebar links and save the compact state without reappearing labels.
- **Outside the region**: Redesign sidebar/topbar, change menu items, new profile settings, Database schema, backend routes.
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md`, the basic Portal UI for chat and template management.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-014: Sending links to customers because the defect manifests itself when navigating the Portal sidebar, including new transitions of the current feature.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-008`, closed status 2026-05-17, source of the report - user defect `navbar-minimalize`.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP as usability regression in mostly authorized Portal navigation.

## Current defect

- **Observable behavior**: The user clicks `navbar-minimalize`, the sidebar is visually folded, but when you click on any link on the left menu, the page is reloaded and the sidebar is again shown from the labels.
- **Expected behaviour**: After folding, the state is stored in the browser and applied on the next Portal page;When the condition is disclosed, it is also preserved. The topbar button icon shows `fa fa-toggle-left` to hide the menu and`fa fa-toggle-right` for menu display action.
- **Reproducibility**: It is always expected to be on desktop viewport when switching between authorized Portal pages via `_Navigation`.
- **Influence on the user/business**: The user loses the selected compact navigation at each transition; this prevents re-working with Portal dashboard/sidebar..
- **Probable area of failure**: `Portal/wwwroot/js/script.js` click handler for `.navbar-minimalize` switches `body.mini-navbar`, but does not update `localStorage["collapse_menu"]`; `_TopNavbar.cshtml` uses the outdated `fa-bars` icon.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-008-navbar-minimalize-state.cs`, filter `FullyQualifiedName~FIX_008_navbar_minimalize_state`; failed as expected after sidebar navigation: `BodyClasses=skin-2 pace-done`, `CollapseMenu=off`, `IconClasses=fa fa-bars`, `body.mini-navbar` has not been restored.

## UI, navigation and coordination

- **Pages affected**: Shared authorized layout/topbar/sidebar on the Portal pages; direct trace via `/Chats` -> `/ChatSessions`.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Only the behavior of the topbar button `navbar-minimalize` and the Font Awesome icon inside it.
- **UI alternatives that require harmonization**: No; the user explicitly specified the icon classes.
- **Selected and agreed decision**: Save collapsed state in existing localStorage key `collapse_menu`; update icon state on load and after click; use `fa-toggle-left` when the button hides labels, `fa-toggle-right` when the button shows labels.
- **Component style**: Save `_Layout`, `_Navigation`, `_TopNavbar`, INSPINIA/Bootstrap button style and Font Awesome.
- **Portal UI Conventions: Tabs/confirmation/notifications does not apply; the change remains in shared topbar/sidebar and does not add a new UI framework.

## User scenarios and verification

### User Story 1 - Save folded sidebar after transition (Priority: P1)

The user folds the left menu to `/Chats`, then selects `Sessions` to the sidebar.

**Why is this a priority?**: This is the main defect from the report; the selected menu state is lost immediately during navigation.

**Independent verification**: Playwright opens `/Chats`, cleans the old `collapse_menu`, presses `.navbar-minimalize`, goes to the sidebar link and checks `body.mini-navbar`.

**Acceptance scenarios**:

1. **Dano.** The user is authorized to `/Chats`, ** when** he presses `navbar-minimalize`, ** then** `body` gets `mini-navbar`, and `localStorage["collapse_menu"]` becomes `on`.
2. **Dano.** sidebar is folded, ** when** the user clicks on the `Sessions` link, **then** the new page saves `body.mini-navbar` and the labels remain hidden.

### User Story 2 - The icon matches the action of the button (Priority: P1)

The user sees in topbar a clear action icon to hide or display the menu.

**Why is this a priority?**: This is an additional requirement of the owner.

**Independent verification**: The same Playwright test checks icon classes before collapse, after collapse/navigation and after redisclosure.

**Acceptance scenarios**:

1. **Dano.** The sidebar is opened, **when** the page is loaded, **then** the button contains `fa fa-toggle-left`.
2. **Dano.** The sidebar is folded, ** when** the page is loaded or the state has just changed, **then** the button contains `fa fa-toggle-right`.

### Border cases

- If localStorage is not available, the visual toggle behavior of the current page should continue to work without error.
- Mobile/body-small behavior should not break; persistence is applied only when the desktop layout actually receives `mini-navbar`.
- Existing skin.config `collapse_menu` key must remain compatible.

## Requirements

### Functional requirements

- **FR-001**: Click on `.navbar-minimalize` MUST record `collapse_menu=on` when the sidebar is folded.
- **FR-002**: Click on `.navbar-minimalize` MUST record `collapse_menu=off` when the sidebar is opened.
- **FR-003**: When loading a Portal page, the system MUST apply the stored `collapse_menu=on` to the desktop layout and restore the collapsed sidebar.
- **FR-004**: The Topbar button MUST use `fa fa-toggle-left` to hide labels and `fa fa-toggle-right` for display labels.
- **FR-005**: A change MUST NOT add new frontend dependencies or change sidebar links/routes.

### Authorization and security

- **AUTH-001**: The change does not add new endpoints or change authorization.
- **AUTH-002**: State is stored only in browser localStorage and does not contain PII/secrets.
- **AUTH-003**: Existing Identity flows are unchanged.

### Data and models

- **Substances**: There are no new business entities.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: Doesn't change.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: No new server logs are required; the UI test saves screenshot/html/localStorage/icon diagnostics when failed.
- **User errors**: JavaScript must fail-soft when localStorage is not available and not block navigation.
- **Developer/operational errors**: UI regression diagnoses `collapse_menu`, body classes, icon classes and URLs.

## Criteria for success

- **SC-001**: Pre-fix UI trace recorded no recovery after sidebar navigation collapsed state.
- **SC-002**: Post-fix UI test `FIX_008_navbar_minimalize_state` passes and confirms persistence + icon classes.
- **SC-003**: `dotnet build Portal/Portal.csproj` passes; Database/schema changes are not required.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: Not required because the change is limited to shared Razor/JS without backend branching.
- **UI checks**: `Portal.UiTests/FIX-008-navbar-minimalize-state.cs`, desktop viewport, `/Chats` -> sidebar `Sessions`, collapsed persistence, icon update, no direct `Chromium.LaunchAsync`.
- **Pre-fix UI Verification for Bugfix**: Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_008_navbar_minimalize_state` before production fix and record fail/diagnostic trace in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: Repeat the same filter after correction; wait for pass.
- **Launching UI tests**: According to the project standard: check `GET http://localhost:64921/Chats`; if the Portal is not running, pick up `docker compose -f Util/docker-compose.yml up --build -d`, wait for `/Chats`, run the UI test, then stop the compose if it was raised only for the test.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Not applicable.

## Assumptions

- `PORTAL_UI_BASE_URL` indicates Portal, fallback `http://localhost:64921`.
- UI test uses existing ZZXPH0ZZ/ZZXPH1ZZ from local runsettings/env.
- Desktop viewport is the main path for reported sidebar labels issue.
