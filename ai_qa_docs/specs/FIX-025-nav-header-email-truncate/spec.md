# Bugfix specification: Long email in nav-header

**Feature Branch**: `FIX-025-nav-header-email-truncate`
**Created.**: 2026-05-25  
**Status**: Draft  
**Input description**: “Long email goes beyond the field. It is necessary if the email is longer than 29 characters to crop after 27 adding to the end of the message.

## Purpose and boundaries

- **Purpose of the user script**: The authorized user sees a compact account email in the sidebar `nav-header`, without leaving a long address outside the header.
- **Outside the region**: Change email source, dropdown routes, profile/subscription/logout flow, topbar, profile page, account email change flow.
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md` sections 4, 5.1 and 6.1: Portal shell must show the correct identity of the current account.
- **backlog correspondence**: Bug Backlog `FIX-025`; associated with 'ZFB-039: Email of the current user in nav-header'.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-025`, status open to pre/post trace and checks.
- **Git workflow**: Dedicated branch `FIX-025-nav-header-email-truncate` is created before changing Bug Backlog/spec/tests/production- code; final commit is mandatory in this branch.
- **MVP/US market/out-of-scope check**: Included in MVP polish authorized Portal UI; does not add new account/team functionality.

## Current defect

- **Observable behavior**: The current user's long email is displayed entirely in the bold identity line and extends beyond the visual area sidebar `nav-header`.
- **Expected behaviour**: If the email is longer than 29 characters, the displayed text is cropped after 27 characters and gets suffix `...`; the email is 29 characters or less in length and appears in full.
- **Reproducibility**: Users with emails longer than 29 characters.
- **Influence on the user/business**: A visible UI defect in the shared navigation shell on each authorized page.
- **Probable area of failure**: `Portal/Views/Shared/_Navigation.cshtml`, formatting display label for current Identity user email.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-025-nav-header-email-truncate.cs`, filter `FIX025`; expected fail before correction: rendered identity label equals full long email instead of truncated value.

## UI, navigation and coordination

- **Pages affected**: Shared authorized layout/sidebar on all Portal pages.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Only display text in the existing sidebar profile header.
- **UI alternatives that require harmonization**: No; the owner clearly set the truncation rule.
- **Selected and agreed decision**: Save existing ZZXPH0ZZ/ZZXPH1ZZ; for email `Length > 29` display `email[..27] + "..."`.
- **UILib reference examples**: `UILib/layouts.html`, `UILib/profile.html`, `UILib/profile_2.html` as reference existing INSPINIA profile header pattern.
- **Component style**: Existing `_Navigation.cshtml`, Bootstrap dropdown and INSPINIA classes are saved.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` is complied with; tabs/confirmation dialog/notifications is not applicable.

## User scenarios and verification

### User Story 1 - Compact Long Email (Priority: P1)

A user with a long email opens the Portal and sees a compactly cropped email in the sidebar header.

**Why is this a priority?**: The defect is visible in the shared navigation shell on each authorized page.

**Independent verification**: The UI test enters under the test user with an email longer than 29 characters and checks for truncated display, no complete overflow text saved by dropdown.

**Acceptance scenarios**:

1. **Dano.** The user logged in with an email longer than 29 characters, ** when** rendered sidebar `nav-header`, ** then** identity line shows the first 27 characters and `...`.
2. **Dano.** e-mail with a length of 29 characters or less, ** when** rendered sidebar `nav-header`, **then** email is displayed in full.
3. **Dano.** The user sees the truncated email, ** when** opens `User settings`, **then** `Profile`, `Subscription`, `Logout` remain available.

### Border cases

- Email is exactly 29 characters not cropped.
- Email longer than 29 characters is trimmed with deterministic rule: 27 characters + `...`.
- If the email is unavailable and the fallback identity name is used, the UI does not return to the literal `Username`.

## Requirements

### Functional requirements

- **FR-001**: The system MUST display the current user's email in its entirety if the email length is not more than 29 characters.
- **FR-002**: The system MUST display the first 27 characters of email plus `...` if the email length is greater than 29 characters.
- **FR-003**: The system MUST NOT display literal `Username`.
- **FR-004**: Existing dropdown behavior and links `Profile`, `Subscription`, `Logout` MUST remain functional.
- **FR-005**: The full meaning of email must continue to be taken only from the current authenticated identity context.

### Authorization and security

- **AUTH-001**: Shared sidebar is only available to authorized users under existing Identity rules.
- **AUTH-002**: Logout POST flow is unchanged.
- **AUTH-003**: Route/query/form data is not used to select the email displayed.

### Data and models

- **Substances**: Existing ASP.NET Core Identity user.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: Existing Identity Data of the current user.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: There are no new runtime logs; email is not logged.
- **Runtime service debug panel**: Not used.
- **User errors**: Not applicable.
- **Developer/operational errors**: UI-test diagnostic captures rendered text without production logging.

## Criteria for success

- **SC-001**: For emails longer than 29 characters, the nav-header identity label shows `email[..27] + "..."`.
- **SC-002**: Long email does not go beyond document/sidebar on desktop and mobile checks.
- **SC-003**: Dropdown `User settings` continues to open and contains existing actions.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- **Backend checks**: Special backend tests are not required if logic remains in Razor partial; no helper/service.
- **UI checks**: `Portal.UiTests/FIX-025-nav-header-email-truncate.cs`, filter `FIX025`, via `UiBrowserLauncher`.
- **Pre-fix UI Verification for Bugfix**: Add UI test to production change, run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FIX025`, record expected fail in quickstart.
- **Post-fix UI Verification for Bugfix**: The same test must pass after changing `_Navigation.cshtml`.
- **Git branch/commit for bugfix**: Final commit to branch `FIX-025-nav-header-email-truncate` with message `fix(FIX-025): nav-header-email-truncate`.
- **Launching UI tests**: Check `http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d`; after tests, stop the stack if it was raised only for FIX-025.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Not applicable.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- The full value of the email is stored in the Identity user and is not changed by this fix.
- The truncation rule refers to the displayed sidebar identity label.
- Tooltip/full-email disclosure is not required to close the bug.
