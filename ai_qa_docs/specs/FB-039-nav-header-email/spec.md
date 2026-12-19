# Feature specification: Email of the current user in nav-header

**Feature Branch**: `FB-039-nav-header-email`
**Created.**: 2026-05-25  
**Status**: Draft  
**Input description**: “Now the placeholder username is displayed in the nav-header, instead you need to output the current user’s email.”

## Purpose and boundaries

- **Purpose of the user script**: In the shared sidebar `nav-header`, the authorized user must see the email of his current account instead of the placeholder `Username`.
- **Outside the region**: Redesign sidebar layout, dropdown menu, profile/subscription/logout routes, topbar, profile page fields, account email change flow.
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md` complies with sections 4 "Review of the decision", 5.1 "Authentication" and 6.1 "Authentication":Portal is the user’s personal account, and the authorized shell must show the correct identity.current account.
- **backlog correspondence**: `docs/Feature-Backlog.md` item `ZFB-039: Email of the current user in nav-header`; associated with `ZFB-003:Authentication and account" and `ZFB-035: User profile settings also affect shared navigation shell`FB-014`.
- **Backlog closeout**: After the successful implementation of the item `FB-039` in `docs/Feature-Backlog.md` should be updated to `[x]` until the finalcommit; if a blocker occurs, the item remains open and the blocker is recorded in the final report.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow: Feature branch ZZXPH0Z is used for specification and further implementation.
- **MVP/US market/out-of-scope check**: The patch is included in the MVP as a polish authorized Portal UI and does not add out-of-scope account/team functionality.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: Shared authorized layout/sidebar on all Portal pages.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: In the existing sidebar profile header, only the identity line text changes from the placeholder to the current user's email.
- **UI alternatives that require harmonization**: No; the owner has explicitly indicated that the current user's email should be displayed instead of `Username`.
- **Selected and agreed decision**: Save the existing INSPINIA/Bootstrap profile dropdown and replace the bold identity label with the account email of the current authorized user.
- **UILib reference examples**: `UILib/layouts.html`, `UILib/profile.html`, `UILib/profile_2.html` are verified as reference for the existing INSPINIA ZZXPH3ZZ/ZZXPH4ZZ pattern; no new UI patterns are introduced.
- **Component style**: `_Layout`, `_Navigation`, Bootstrap dropdown, Font Awesome and INSPINIA sidebar are retained; no new tabs/cards/modals are added.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` is complied with through reuse shared `_Navigation`; tabs/confirmation dialog/notifications is not applicable.

## User scripts and check *(required)*

### User history 1 - Visible current account email (Priority: P1)

An authorized user opens any Portal page and immediately sees the sidebar header email of the account he is logged in to.

**Why is this a priority?**: This is the main account identity cue in the shared navigation shell; the defect is visible on each authorized page.

**Independent verification**: The UI test enters under the test user, opens the Portal page and checks that the profile header displays that user's email and does not display `Username`.

**Acceptance scenarios**:

1. **Dano.** The user logged into the Portal with the email `user@example.test`, ** when** the page with the shared sidebar opens, **then** bold identity line in `nav-header` shows `user@example.test`.
2. **Dano.** The user is logged in to Portal, ** when** sidebar rendered on any authorized page, **then** literal placeholder `Username` is not displayed.
3. **Dano.** The user sees the email in profile header, ** when** he clicks dropdown trigger, **then** the menu `Profile`, `Subscription`, `Logout` continues to open as before.

### Border cases

- If the current Identity user's email is temporarily unavailable, the UI should not fall and should not return to the placeholder `Username`; let's say fallback on the current authenticated user name.
- For different authorized users, the sidebar must show the email of the corresponding current account, without hardcoded value or cross-user leakage.
- The email value is displayed only in an already authorized Portal shell and should not be included in new logs or diagnostic artifacts unnecessarily.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST display the email of the current authorized user in the bold identity line inside the sidebar `nav-header`.
- **FR-002**: The system MUST NOT display literal placeholder `Username` in an authorized sidebar.
- **FR-003**: The displayed value must refer to the current authenticated session and must not be hardcoded or shared by all users.
- **FR-004**: Existing profile dropdown behavior and links `Profile`, `Subscription`, `Logout` MUST remain functional.
- **FR-005**: If the current user’s email cannot be retrieved, the system MUST use a secure fallback from the current authenticated identity and not show demo placeholder.

### Authorization and security

- **AUTH-001**: Shared sidebar is only available to authorized users under existing Identity rules.
- **AUTH-002**: State-changing actions do not change; logout remains an existing POST flow with current server-side protections.
- **AUTH-003: User identity data should only be read from the current authenticated identity context; other people's email addresses should not be displayed.
- **AUTH-004**: No new logs are required with the user's email; if diagnostic output is needed for the test, the user should not store excess PII outside of test-only artifacts.

### Data and models

- **Substances**: Existing ASP.NET Core Identity user; displayed attribute is current account email.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: Existing Identity Data of the current user.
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

- **Logated events**: There are no new runtime events; the change only fixes the current account identity display in the UI.
- **Runtime service debug panel**: Not used.
- **User errors**: Not applicable; unavailable email uses secure fallback without visible error.
- **Developer/operational errors**: UI diagnostic can fix rendered identity text in test-only artifact without adding runtime logs.

## Success criteria * (required)*

### Measurable results

- **SC-001**: In 100% verified authorized sessions, the sidebar identity line shows the current user's email.
- **SC-002**: In 0 verified authorized sidebar renderings remains literal placeholder `Username`.
- **SC-003**: Profile dropdown still opens in one click/tap and contains existing actions `Profile`, `Subscription`, `Logout`.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- **Backend checks**: Special backend tests are not required if the implementation is limited to shared Razor navigation andcurrent Identity context; if helper/service is added for identity display, add the appropriate test to `Portal.Tests`.
- **UI checks**: Add/update feature-specific Playwright UI test to `Portal.UiTests`; the test must use `Portal.UiTests/UiBrowserLauncher.cs`,Open an authorized Portal page, check the current test user's email, no `Username`, and save dropdown links.UILib references: `layouts.html`, `profile.html`, `profile_2.html`.
- **Launching UI tests**: Check `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d`, wait for the `/Chats`, run the UI test, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Not applicable; there is no schema diff.
- **Feature Backlog Closeout**: After successful checks, update `FB-039` to `docs/Feature-Backlog.md` on `[x]` and include this change in the final commit; if the item remains `[ ]`, specify the blocker.

## Assumptions

- Portal Identity accounts use email as the primary login/account identifier.
- The requirement is limited to an existing sidebar profile header and does not require email to be displayed on topbar or other pages.
- The current user’s email is already available from the existing authenticated identity context; new tables, settings, and provider integration are not required.
