# FIX-059 Portal content width cap

**Feature Branch**: `FIX-059-wrapper-content-width`
**Created.**: 2026-07-06  
**Status**: Implemented  
**Input description**: Now pages grow infinitely wide, you need to limit the growth for content inside the wrapper-content 1600px, then the content should not scale and remain in the center of the page.

## Purpose and boundaries

- **Purpose of the user script**: An authorized Portal user on a wide desktop viewport sees the workspace of the page with a readable maximum width, rather than a grid stretched over the entire width of the screen.
- **Outside the region**: New navigation, new UI framework, changing sidebar/topbar/footer, changing individual pages, ChatWebApp, backend/runtime behavior, Database schema.
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Portal usability for MVP business users.
- **backlog correspondence**: Bugfix is associated with the current `FB-061` UI context and the common Portal UI shell; no separate `FB-XXX` is created.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-059`, owner report 2026-07-06.
- **Git workflow**: Dedicated branch `FIX-059-wrapper-content-width` created before changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: Fix improves readability of authorized Portal UI without product extension.

## Current defect

- **Observable behavior**: On wide screens, the content of pages inside `.wrapper-content` continues to stretch along with viewport.
- **Expected behaviour**: `.wrapper-content` is limited to 1600px and then remains in the center of the available area of the page.
- **Reproducibility**: On a wide desktop viewport, such as `/Chats` at 2200px.
- **Influence on the user/business**: The crawlability and visual density of Portal work pages are deteriorating.
- **Probable area of failure**: Shared Inspinia CSS for ZZXPH0ZZ/ZZXPH1ZZ.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-059-wrapper-content-width.cs`, filter `FullyQualifiedName~FIX_059_wrapper_content_width`, expected fail on `wrapperWidth > 1600px`.

## UI, navigation and coordination

- **Pages affected**: All authorized Portal pages that use `div.wrapper.wrapper-content`.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Only through a shared page container; components do not change.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the owner explicitly set cap 1600px and centered behavior.
- **Selected and agreed decision**: Shared CSS cap for `.wrapper-content`: max-width 1600px, centered within `#page-wrapper`, width responsive below cap.
- **UILib reference examples**: `UILib/layouts.html`, `UILib/empty_page.html`; used as reference for the existing INSPINIA page shell.
- **Component style**: `_Layout`, `_Navigation`, `_TopNavbar`, Bootstrap grid, ibox and Font Awesome are saved; only shared CSS sizing changes.
- **Portal UI Conventions**: Tabs/confirmation/notifications is not applicable; the general layout convention `wrapper wrapper-content` is retained.

## User scenarios and verification

### Wide desktop content remains readable (Priority: P1)

The user opens any authorized Portal page on a wide monitor and sees content limited to 1600px in the center of the workspace.

**Why is this a priority?**: This is a direct owner-reported UI defect for all Portal pages.

**Independent verification**: Open `/Chats` at viewport 2200px and check the bounding box `.wrapper-content`.

**Acceptance scenarios**:

1. **Dano.** The user is authorized to Portal, ** when * `/Chats` is opened on viewport width 2200px, ** then * `.wrapper-content` has rendered width no more than 1600px.
2. **Dano.** the same wide viewport, ** when * measured gaps from `.wrapper-content` to content area `#page-wrapper`, ** then * left and right gaps are approximately equal.

### Border cases

- On viewport less than 1600px, the `.wrapper-content` remains responsive and does not create horizontal overflow.
- Collapsed sidebar/mini navbar must not break centering.
- Topbar/footer remain full-width in `#page-wrapper` because the request relates to content inside `wrapper-content`.

## Requirements

### Functional requirements

- **FR-001**: Portal MUST limit rendered width `.wrapper-content` to a maximum of 1600px.
- **FR-002**: Portal MUST center `.wrapper-content` inside the available content area `#page-wrapper` when viewport is wider than cap.
- **FR-003**: Portal MUST keep responsive behavior below 1600px without horizontal overflow.

### Authorization and security

- **AUTH-001**: Authorization does not change; pages remain available on existing policies/routes.
- **AUTH-002** State-changing actions are not added.
- **AUTH-003: Identity APIs don't change.

### Data and models

- **Substances**: Nope.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: Not applicable.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: Not applicable; users/logins/server principals/role memberships are not added.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: No new events; CSS-only fix.
- **Runtime service debug panel**: Not used.
- **User errors**: Not applicable.
- **Developer/operational errors**: UI regression test diagnostics capture rendered ZZXPH0Z

## Criteria for success

- **SC-001**: At 2200px viewport `.wrapper-content` rendered width <= 1600px.
- **SC-002**: On wide viewport `.wrapper-content` visually centered; left/right gaps differ by no more than 2px.
- **SC-003**: There is no document horizontal overflow on 390px mobile viewport.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: Not applicable; CSS-only change.
- **UI checks**: `Portal.UiTests/FIX-059-wrapper-content-width.cs`, desktop 2200px and mobile 390px.
- **Pre-fix UI Verification for Bugfix**: Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_059_wrapper_content_width` before CSS fix; expect to fail.
- **Post-fix UI Verification for Bugfix**: The same test must pass after the CSS fix.
- **Git branch/commit for bugfix**: Work is on `FIX-059-wrapper-content-width`; final commit message `fix(FIX-059): wrapper content width`.
- **Launching UI tests**: Check `GET http://localhost:64921/Chats`; if the Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d`, wait for `/Chats`, run the UI test, stop the stack if it was raised only for the test.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Not applicable.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- 1600px refers to rendered width `.wrapper-content` including padding.
- Centering occurs within the `#page-wrapper` workspace, not relative to the entire browser window with sidebar.
- Existing full-width topbar/footer is not included in the scope owner request.
