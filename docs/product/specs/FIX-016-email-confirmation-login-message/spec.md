# Email confirmation success text appears as first-login notification

**Feature Branch**: `FIX-016-email-confirmation-login-message`  
**Created.**: 2026-05-24  
**Status**: Implemented  
**Input description**: “When you first log in after a successful registration, a notification appears with the following:Thank you for confirming your email. You may proceed to the login with your credentials. This message is needed.remove.

## Purpose and boundaries

- **Purpose of the user script**: Remove unnecessary success notification after email confirmation, so that the first login after registration leads the user to the Portal without outdated registration copy.
- **Outside the region**: Change registration flow, email delivery, password login, Google OAuth, bootstrap role/profile, redesign auth pages.
- **User roles affected**: a new unauthorized user who registers with email/password and confirms the email.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Section 4 "Registration and Entry" and US-001/US-002.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-003: Authentication and Account'; bugfix `FIX-016`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-016`, open status, source of the report is the owner of the project.
- **Git workflow**: Dedicated branch `FIX-016-email-confirmation-login-message` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: The fix improves MVP auth onboarding and does not add new markets, roles or integrations.

## Current defect

- **Observable behavior**: After successful confirmation, the email success-copy is saved as `StatusMessage` and a notification appears when you first log in to the authorized part of the Portal.
- **Expected behaviour**: A successful confirmation email does not show this text as a notification after login; the user sees the usual first screen of the Portal.
- **Reproducibility**: is reproduced in the email/password registration flow after clicking on the valid confirmation link and subsequent login.
- **Influence on the user/business**: Extra outdated onboarding copy looks like noise and reduces the accuracy of the first input.
- **Probable area of failure**: `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml.cs`, `[TempData] StatusMessage` on the success path.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-016-email-confirmation-login-message.cs`, filter `FullyQualifiedName~FIX_016_email_confirmation_login_message`; expected fail before fix - after-login page contains forbidden confirmation success text in notification/content.

## UI, navigation and coordination

- **Pages affected**: `Identity/Account/ConfirmEmail`, the first authorized redirect after `Identity/Account/Login`.
- **Shapes affected**: The login form is used in verification, the behavior of the form does not change.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the owner explicitly asked to remove the message.
- **Selected and agreed decision**: Do not save success confirmation text in `TempData` and do not show it at the first login; error/bootstrap failure messages save.
- **UILib reference examples**: `UILib/notifications.html` reviewed; no new notification pattern is added, an existing notification stack should simply not receive this success message.
- **Component style**: Existing Razor Pages and account layout are saved.
- **Portal UI Conventions: Notifications Convention is complied with without superfluous success notification; tabs/confirmation dialog is not applicable.

## User scenarios and verification

### User history 1 - Clean first login after email confirmation (Priority: P1)

As a new user, I want to log in to the Portal after confirming my email without any additional success notification so that the first screen is clean and up-to-date.

**Why is this a priority?**: This is a direct user defect in the onboarding flow.

**Independent verification**: Create a new user, confirm email via valid confirmation link, execute login and check for no forbidden text.

**Acceptance scenarios**:

1. **Dano.** The new user has confirmed the email valid link, ** when** it is logged in to the Portal, **then** the `Thank you for confirming your email` text is not displayed.
2. **Dano.** boot confirmationstrap drops, ** when** the user opens the confirm link, **then** the secure error message continues to appear.

### Border cases

- Invalid confirmation token continues to show confirmation error.
- Account bootstrap failure continues to log without token/PII and shows a safe message.
- Login/Register forms and external login flow do not change.

## Requirements

### Functional requirements

- **FR-001**: The system MUST NOT save success email-confirmation copy to `TempData["StatusMessage"]`.
- **FR-002**: The system MUST NOT show `Thank you for confirming your email` after the first successful login.
- **FR-003: The system MUST save safe messages for invalid confirmation and bootstrap failure.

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
- **User errors**: Vulnerable confirmation/bootstrap failure remains a custom safe message.
- **Developer/operational errors**: Bootstrap failure continues to log without confirmation token.

## Criteria for success

### Measurable results

- **SC-001**: UI regression `FIX_016_email_confirmation_login_message` passes after correction.
- **SC-002**: Backend auth regression confirms that success confirmation does not specify `StatusMessage`.
- **SC-003**: `rg` for forbidden success copy does not find customer-facing production string.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter ConfirmEmailBootstrapTests`.
- **UI checks**: `Portal.UiTests/FIX-016-email-confirmation-login-message.cs`, desktop viewport.
- **Pre-fix UI Verification for Bugfix**: run to production-code fix, fix fail in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: The same test must pass after correction.
- **Git branch/commit for bugfix**: branch `FIX-016-email-confirmation-login-message`, commit `fix(FIX-016): email-confirmation-login-message`.
- **Launching UI tests**: `GET http://localhost:64921/Chats`; local Portal run is preferred for this test, so that the UI test-generated Identity confirmation token uses the same DataProtection key ring.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: There are no schema changes.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- You don’t need extra text as a first-login notification or as a separate success paragraph on the confirmation page.
- Error/bootstrap failure copy remains useful and does not apply to the requirement to remove success message.
- UI token generation for Playwright trace runs in the same host environment as the locally launched Portal.
