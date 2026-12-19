# Feature specification: Logout links

**Feature Branch**: `FIX-007-logout-links`
**Created.**: 2026-05-17
**Status**: Closed
**Input description**: "Logout link does not work (top menu and user settings menu)." This localhost page can't be found: http://localhost:64921/Chats/Edit?page=%2F, HTTP ERROR 404.

## Purpose and boundaries

- **Purpose of the user script**: An authorized Portal user must log out from the top menu or `User settings` menu without hitting the 404.
- **Outside the region**: Redesign topbar/sidebar, change registration/login flows, Google OAuth, roles/admin, session retention, Database schema.
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md`, US-002 and Single Account/Authentication Requirements
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-003: Authentication and Account'.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-007`, closed status 2026-05-17, source of the report - user defect logout links in Portal.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP because the correct sign-out is the basic security of the account.

## Current defect

- **Observable behavior**: On `http://localhost:64921/Chats/Edit/...` logout from the top menu or dropdown `User settings` leads to `/Chats/Edit?page=%2F` and shows 404. Dropdown item is currently `href="#"` and does not execute sign-out.
- **Expected behaviour**: Both entry points execute a POST logout with antiforgery token, trigger an Identity sign-out, and return the user to a secure route without 404.
- **Reproducibility**: Expected on authorized MVC pages where topbar/sidebar partials render within the current route context.
- **Influence on the user/business**: The user cannot securely log out of the account through the main Portal UI; this is a security/usability defect.
- **Probable area of failure**: `Portal/Views/Shared/_TopNavbar.cshtml`, `Portal/Views/Shared/_Navigation.cshtml`, logout route generation via `asp-page` from MVC partial and no working logout form in dropdown.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-007-logout-links.cs`, filter `FullyQualifiedName~FIX_007_logout_links`; failed as expected with `TopbarAction=/Identity/Account/Logout?returnUrl=%2FChats%2FEdit%3Fpage%3D%252F` and `ProfileLogoutHref=#` before correction.

## UI, navigation and coordination

- **Pages affected**: Shared topbar/sidebar on authorized Portal pages; direct trace via `Chats/Edit`; existing Identity logout page uses the same MVC logout route.
- **Shapes affected**: Logout POST forms in topbar, `User settings` dropdown, `_LoginPartial` and Identity logout page.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Fix only logout controls; retain external visual style.
- **UI alternatives that require harmonization**: No; logout should remain a regular POST action, not a GET link.
- **Selected and agreed decision**: Use stable MVC logout endpoint with `[Authorize]`, `[HttpPost]`, `[ValidateAntiForgeryToken]` and replace both UI entry point with forms/buttons leading to this endpoint.
- **Component style**: Save `_Layout`, `_Navigation`, `_TopNavbar`, Bootstrap/INSPINIA dropdown and Font Awesome `fa-sign-out`.
- **Portal UI Conventions: Confirmation dialog/tabs/notifications does not apply; state-changing logout remains POST form with antiforgery.

## User scenarios and verification

### User Story 1 - Logout from the top menu (Priority: P1)

The user is on `Chats/Edit` and presses `Log out` in the top panel.

**Why is this a priority?**: This is the main visible logout entry point, now it leads to 404.

**Independent verification**: Playwright opens an authorized page, checks action topbar logout form,click the button and confirm that the user has left the authorized page without 404 and sees the login form or logout.success page.

**Acceptance scenarios**:

1. **Dano.** The user is logged in to `Chats/Edit`, ** when** he presses topbar `Log out`, ** then** POST logout is executed and the current URL does not contain `/Chats/Edit?page=%2F`.
2. **Dano.** Sign-out is complete, ** when ** the user opens `/Chats` again, ** then ** Portal requires login.

### User Story 2 - Logout from the User settings menu (Priority: P1)

The user opens the sidebar dropdown `User settings` and selects `Logout`.

**Why is this a priority?**: The report indicates that both logout entry points should work the same way.

**Independent verification**: Playwright checks for POST form/action in dropdown and logouts through it.

**Acceptance scenarios**:

1. **Dano.** The user is authorized, ** when** he opens `User settings`, ** then** item `Logout` is a working POST submit, not `href="#"`.
2. **Dano.** The user clicked dropdown `Logout`, ** when** sign-out is complete, **then** authorized Portal pages are no longer available without re-entry.

### Border cases

- Logout must work with any MVC route, including `/Chats/Edit/{id}` and `/ChatSessions`.
- State-changing logout should not be converted to GET link.
- ReturnUrl must be local/safe; no external redirect is added.

## Requirements

### Functional requirements

- **FR-001**: Topbar `Log out` MUST send POST to an existing logout endpoint and not to the current MVC route with `page=/`.
- **FR-002**: Dropdown `User settings -> Logout` MUST send the same secure POST logout flow.
- **FR-003**: After logout, the user must be signed out of ASP.NET Core Identity cookie and redirected to a secure local route.
- **FR-004**: Logout controls MUST retain the current visual style of topbar/sidebar.

### Authorization and security

- **AUTH-001**: Logout POST endpoint is only available to an authorized user.
- **AUTH-002**: Logout POST endpoint requires antiforgery token.
- **AUTH-003**: Sign-out is executed via `SignInManager<IdentityUser>.SignOutAsync()`.

### Data and models

- **Substances**: The existing `IdentityUser`.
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

- **Logated events**: Logout endpoint logs `User logged out` without email, token, cookies or PII.
- **User errors**: 404 on logout must disappear; separate notification flows are not required.
- **Developer/operational errors**: UI regression saves screenshot/html/action diagnostics when failed.

## Criteria for success

- **SC-001**: Pre-fix UI trace recorded broken topbar returnUrl and non-working dropdown item before production fix.
- **SC-002**: Post-fix UI test `FIX_007_logout_links` runs for topbar and dropdown logout.
- **SC-003**: Backend security test confirms `[Authorize]`, `[HttpPost]` and `[ValidateAntiForgeryToken]` at logout endpoint.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Logout"`.
- **UI checks**: `Portal.UiTests/FIX-007-logout-links.cs`, desktop viewport, topbar logout, dropdown logout, no `/Chats/Edit?page=%2F`, login required after sign-out.
- **Pre-fix UI Verification for Bugfix**: Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_007_logout_links` before production fix and record fail/diagnostic trace in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: Repeat the same filter after correction; wait for pass.
- **Launching UI tests**: According to the project standard: check `GET http://localhost:64921/Chats`; if the Portal is not running, pick up `docker compose -f Util/docker-compose.yml up --build -d`, wait for `/Chats`, run the UI test, then stop the compose if it was raised only for the test.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Not applicable.

## Assumptions

- `PORTAL_UI_BASE_URL` indicates Portal, fallback `http://localhost:64921`.
- The UI test can see owned chat template to open `Chats/Edit`.
- The fix does not change login/register/account management pages.
