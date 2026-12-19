# Feature specification: Navigation labels and Dashboard

**Feature Branch**: `FIX-009-navigation-labels-dashboard`
**Created.**: 2026-05-17
**Status**: Closed
**Input description**: "Rename left menu items and reassign fa icons: Chats and Settings (fa)fa-vcard-o) - for chat templates; Conversations (fa fa-commenting-o) - for current Sessions; E-Mail/SMS Templates (fa)fa-paper-plane-o) - for current Templates; current home screen displays Inspinia.Net Core Seed ProjectRemake the screen with Title Dashboard (same style) and add an item on the left menu.

## Purpose and boundaries

- **Purpose of the user script**: Authorized user Portal sees in the left menu agreed names and FontAwesome icons for the main working partitions, and the default/home screen is displayed as `Dashboard`, not as a seed project.placeholder.
- **Outside the region**: New dashboard analytics, change routes/controllers, change page titles for `Chats`, `ChatSessions` and `LinkMessageTemplates`, Database schema, backend business logic.
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md`, the basic Portal UI for managing chat templates, sessions/conversations and sending links.
- **backlog correspondence**: Main communication `docs/Feature-Backlog.md`, `ZFB-014: Sending links to customers; adjacent to 'ZFB-005: Configure the chat template and ‘ZFB-010: Dashboard sessions’.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-009`, closed status 2026-05-17, source of the report - user requirement to rename the sidebar and replace the home seed placeholder.
- **Git workflow**: Dedicated branch `FIX-009-navigation-labels-dashboard` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory in this branch.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP as navigation/usability polish in the mostly authorized Portal UI.

## Current defect

- **Observable behavior**: Sidebar shows old or too technical labels/icons: `Chat Templates`, `Templates`, `Sessions`; a separate `Dashboard` item is missing. Home screen `/Home/Main` shows `INSPINIA .NET Core 3.0 Seed Project` and seed description.
- **Expected behaviour**: Sidebar contains `Dashboard`, `Chats and Settings` with `fa fa-vcard-o`, `Conversations` with `fa fa-commenting-o`, `E-Mail/SMS Templates` with `fa fa-paper-plane-o`. Home Homescreen retains the existing centered INSPINIA wrapper style, but shows title `Dashboard` instead of seed project text.
- **Reproducibility**: Always on authorized Portal pages with shared `_Navigation`.
- **Influence on the user/business**: Navigation looks like an incomplete seed UI and does not use consistent business terminology.
- **Probable area of failure**: `Portal/Views/Shared/_Navigation.cshtml` and `Portal/Views/Home/Main.cshtml`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-009-navigation-labels-dashboard.cs`, filter `FullyQualifiedName~FIX_009_navigation_labels_dashboard`; before correction test failed as expected: `Labels=[Chat Templates, Templates, Sessions]`, icons `fa-comments/fa-envelope/fa-list-alt`, heading `INSPINIA .NET Core 3.0 Seed Project`, `Dashboard` missing.

## UI, navigation and coordination

- **Pages affected**: Shared authorized sidebar, `/Home/Main`.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Add sidebar `Dashboard`; rename only sidebar labels and icons for existing `Chats`, `ChatSessions`, `LinkMessageTemplates`.
- **UI alternatives that require harmonization**: No; labels and icons for the three existing items are specified by the user. The standard Font Awesome `fa fa-dashboard` was chosen for `Dashboard` because the icon was not specified and it is an existing package/convention..
- **Selected and agreed decision**: Sidebar order: `Dashboard`, `Chats and Settings`, `Conversations`, `E-Mail/SMS Templates`, then admin block. Routes remain the same.
- **Component style**: Save `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, Bootstrap grid, INSPINIA centered home title, Font Awesome.
- **Portal UI Conventions**: Tabs/confirmation/notifications does not apply; the change remains in the shared navigation/home screen and does not add a UI framework.

## User scenarios and verification

### User Story 1 - Agreed sidebar labels/icons (Priority: P1)

The user opens the authorized Portal page and sees the business names of the main sections.

**Why is this a priority?**: This is the main part of the report and affects every authorized page.

**Independent verification**: Playwright opens Portal, reads `#side-menu .nav-label`, checks labels and icon classes at the relevant links.

**Acceptance scenarios**:

1. **Dano.** The user is authorized, ** when** sidebar is drawn, ** then** there is a `Chats and Settings` with icon class `fa-vcard-o` and a route to chat templates.
2. **Dano.** The user is authorized, ** when** sidebar is drawn, ** then** there is a `Conversations` item with icon class `fa-commenting-o` and a route to current sessions.
3. **Dano.** The user is authorized, ** when** sidebar is drawn, **then** there is a `E-Mail/SMS Templates` with icon class `fa-paper-plane-o` and a route to current templates.

### User Story 2 - Home screen becomes Dashboard (Priority: P1)

The user navigates to the home/default Portal screen from the left menu.

**Why is this a priority?**: Seed placeholder undermines the feeling of a finished product.

**Independent verification**: Playwright presses sidebar `Dashboard`, checks for visible heading `Dashboard` and no `INSPINIA .NET Core 3.0 Seed Project`.

**Acceptance scenarios**:

1. **Dano.** The user is authorized, ** when** he opens the home/default screen, ** then** heading shows `Dashboard`.
2. **Dano.** The user is authorized, ** when ** sidebar is drawn, ** then ** there is a `Dashboard` point that leads to the home/default screen.

### Border cases

- Sidebar collapsed state from `FIX-008` should not break: labels remain inside `.nav-label`, icons remain Font Awesome.
- Existing routes `/Chats`, `/ChatSessions`, `/Templates` and `/Home/Main` must not be changed.
- Admin menu remains after user-facing navigation items.

## Requirements

### Functional requirements

- **FR-001**: Sidebar MUST show `Dashboard` point for `Home/Main`.
- **FR-002**: Sidebar MUST show `Chats and Settings` for `Chats/Index` with icon class `fa fa-vcard-o`.
- **FR-003**: Sidebar MUST show `Conversations` for `ChatSessions/Index` with icon class `fa fa-commenting-o`.
- **FR-004**: Sidebar MUST show `E-Mail/SMS Templates` for `LinkMessageTemplates/Index` with icon class `fa fa-paper-plane-o`.
- **FR-005**: `/Home/Main` MUST show title/heading `Dashboard` and MUST NOT show seed text `INSPINIA .NET Core 3.0 Seed Project`.

### Authorization and security

- **AUTH-001**: The change does not add endpoints and saves `[Authorize]` to `Home/Main`.
- **AUTH-002: State-changing actions are missing.
- **AUTH-003: Identity flows do not change.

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

- **Logated events**: No new server logs are required; the UI test saves screenshot/html/sidebar diagnostics when failed.
- **User errors**: They don't.
- **Developer/operational errors**: UI regression diagnoses labels, icon classes, heading and URLs.

## Criteria for success

- **SC-001**: Pre-fix UI trace recorded the current old labels/icons and seed home screen.
- **SC-002**: Post-fix UI test `FIX_009_navigation_labels_dashboard` passes 1/1.
- **SC-003**: `dotnet build Portal/Portal.csproj` passes; Database/schema changes are not required.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: Not required because the change is limited to shared Razor/home view without backend branching.
- **UI checks**: `Portal.UiTests/FIX-009-navigation-labels-dashboard.cs`, desktop viewport, sidebar labels/icons, Dashboard navigation, no direct `Chromium.LaunchAsync`.
- **Pre-fix UI Verification for Bugfix**: Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_009_navigation_labels_dashboard` before production fix and record fail/diagnostic trace in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: Repeat the same filter after correction; wait for pass.
- **Git branch/commit for bugfix**: Stage only files belonging to `FIX-009` and create commit `fix(FIX-009): navigation-labels-dashboard`.
- **Launching UI tests**: According to the project standard: check `GET http://localhost:64921/Chats`; if the Portal is not running, pick up `docker compose -f Util/docker-compose.yml up --build -d`, wait for `/Chats`, run the UI test, then stop the compose if it was raised only for the test.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Not applicable.

## Assumptions

- `Dashboard` icon can use existing Font Awesome `fa fa-dashboard`, because user did not specify a custom icon for the new home menu item.
- `PORTAL_UI_BASE_URL` indicates Portal, fallback `http://localhost:64921`.
- UI test uses existing ZZXPH0ZZ/ZZXPH1ZZ from local runsettings/env.
