# Email confirmation page no longer shows success message

**Feature Branch**: `FIX-019-email-confirmation-registration-toast`  
**Created.**: 2026-05-24  
**Status**: Implemented  
**Input description**: “Toast correction of the FIX-016 message at login broke the message when registering a new oneuser. You need to add there a message that the address has been successfully confirmed, but it should not be displayed afterlogin (this has now been corrected)”

## Purpose and boundaries

- **Purpose of the user script**: return a clear confirmation to the new user on the `ConfirmEmail` page that the email address has been successfully confirmed.
- **Outside the region**: Change confirmation email, registration form, login behavior, Google OAuth, profile/role bootstrap, general notification stack redesign.
- **User roles affected**: a new unauthorized user who registers with email/password and opens a confirmation link.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Section 4 "Registration and Entry", US-001/US-002.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-003: Authentication and Account'; bugfix `FIX-019`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-019`, open status, source of the report is the owner of the project.
- **Git workflow**: Dedicated branch `FIX-019-email-confirmation-registration-toast` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: The patch refers to MVP auth onboarding and does not add new markets, roles or integrations.

## Current defect

- **Observable behavior**: After valid email confirmation link, the `ConfirmEmail` page no longer shows the success message because FIX-016 removed the success of `StatusMessage` from the confirmation flow.
- **Expected behaviour**: Immediately after successful email confirmation, the `ConfirmEmail` page shows the page-local message `Email address confirmed.`, and after login, this message does not appear as toast/notification or text in the authorized part of the Portal.
- **Reproducibility**: playback for the new email/password user after clicking on the valid confirmation link.
- **Influence on the user/business**: onboarding looks unfinished; the user sees the Login button without confirming that the link has worked.
- **Probable area of failure**: `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml.cs`, success branch after `ConfirmEmailAsync`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-019-email-confirmation-registration-toast.cs`, filter `FullyQualifiedName~FIX_019_email_confirmation_registration_toast`; expected fail before correction - confirmation page does not contain `Email address confirmed.`.

## UI, navigation and coordination

- **Pages affected**: `Identity/Account/ConfirmEmail`, the first authorized redirect after `Identity/Account/Login`.
- **Shapes affected**: The login form is used in regression trace, the behavior of the form does not change.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the owner has explicitly indicated that the message must be returned to the registration confirmation step, but not after login.
- **Selected and agreed decision**: Set success message as page-local Razor Page model state, not as `[TempData]`; save after-login notification from FIX-016.
- **UILib reference examples**: `UILib/notifications.html` and `UILib/toast_notifications.html` reviewed; new toast framework not added, existing account page inline message used.
- **Component style**: Existing `_AccountLayout.cshtml`, Bootstrap/INSPINIA account card and Login button are saved.
- **Portal UI Conventions: notification convention is respected by the fact that the success text does not fall into the `TempData["StatusMessage"]` and the general `_NotificationStack.cshtml`; tabs/confirmation dialog does not apply.

## User scenarios and verification

### User history 1 - Success message on confirmation page (Priority: P1)

As a new user, I want to see that my email address is confirmed after clicking on the confirmation link so that I can safely log in to Portal.

**Why is this a priority?**: This is a direct regression in registration onboarding.

**Independent verification**: create a new user, confirm email via valid confirmation link and check the text of `Email address confirmed.` on the `ConfirmEmail` page.

**Acceptance scenarios**:

1. **Dano.** The new user received a valid confirmation link, ** when** he opens the link, ** then** the `ConfirmEmail` page shows `Email address confirmed.`.
2. **Dano.** The email has already been confirmed and the user clicks Login, ** when** it logs in to Portal, **then** `Email address confirmed.` does not appear as Portal notification or content after login.

### Border cases

- Invalid confirmation token continues to show `Error confirming your email.`.
- Account bootstrap failure continues to show safe failure message and log in without ZZXPH0Z
- FIX-016 regression is saved: legacy text `Thank you for confirming your email...` is not returned.

## Requirements

### Functional requirements

- **FR-001**: The system MUST show `Email address confirmed.` on the `ConfirmEmail` page after successful email confirmation.
- **FR-002**: The system MUST NOT store a success email-confirmation message in `TempData["StatusMessage"]` or another TempData key that renders after login.
- **FR-003**: The system MUST NOT show `Email address confirmed.` or legacy `Thank you for confirming your email` after the first successful login.
- **FR-004**: The system MUST save safe messages for invalid confirmation and bootstrap failure.

### Authorization and security

- **AUTH-001**: ConfirmEmail remains `[AllowAnonymous]`; login flow does not change.
- **AUTH-002** State-changing POST actions are not added.
- **AUTH-003**: Role/profile bootstrap continues to use Identity APIs.

### Data and models

- **Substances**: `IdentityUser`, `UserProfile`, `IdentityRole`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via EF Core.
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

- **Logated events**: Existing confirmation/bootstrap logs are saved.
- **Runtime service debug panel**: Not used.
- **User errors**: Success, invalid confirmation and bootstrap failure remain page-local account messages.
- **Developer/operational errors**: Bootstrap failure continues to log without confirmation token.

## Criteria for success

### Measurable results

- **SC-001**: UI regression `FIX_019_email_confirmation_registration_toast` passes after correction.
- **SC-002**: Backend auth regression confirms the success page message and the absence of `[TempData]` on `StatusMessage`.
- **SC-003**: Existing FIX-016 regression remains green: after-login notification with confirmation copy is missing.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter ConfirmEmailBootstrapTests`.
- **UI checks**: `Portal.UiTests/FIX-019-email-confirmation-registration-toast.cs`, desktop viewport.
- **Pre-fix UI Verification for Bugfix**: run to production-code fix, fix fail in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: The same test must pass after correction; additionally run FIX-016 UI regression or backend assertion if runtime allows.
- **Git branch/commit for bugfix**: branch `FIX-019-email-confirmation-registration-toast`, commit `fix(FIX-019): email-confirmation-registration-toast`.
- **Launching UI tests**: `GET http://localhost:64921/Chats`; local Portal run is preferred for this test, so that the UI test-generated Identity confirmation token uses the same DataProtection key ring.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: There are no schema changes.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- English customer-facing copy remains the norm for existing auth pages.
- Short success text `Email address confirmed.` next to Login button; new toast framework or shared notification stack for anonymous account page is not required.
- UI token generation for Playwright trace runs in the same host environment as the locally launched Portal.
