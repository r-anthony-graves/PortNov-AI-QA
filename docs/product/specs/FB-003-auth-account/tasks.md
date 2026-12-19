# Tasks: Authentication and account

**Input**: design documents from `/specs/FB-003-auth-account/`  
**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/auth-account-contract.md](contracts/auth-account-contract.md), [quickstart.md](quickstart.md)

**Tests**: FB-003 affects backend Identity branches, email delivery failure, account bootstrap and Google OAuth linking, so tasks include unit/backend tests and manual account UI checks.  
**Observability**: The feature requires Serilog/error handling checks for registration, confirmation email, login and Google OAuth without writing passwords, tokens, SMTP/OAuth secrets.

**Organization: Tasks are grouped by user story so that each slice can be implemented and verified independently after foundational phase.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`).
- Each task specifies a specific path to the file or explicitly states that the files do not change.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Prepare documentation, test structure and guardrails without changing runtime behavior.

- [X] T001 Verify that the UI/navigation solution for FB-003 is fixed in `specs/FB-003-auth-account/spec.md`
- [X] T002 Check Constitution Check and Planning Decision for rollback email delivery failure in `specs/FB-003-auth-account/plan.md`
- [X] T003 [P] Create a `Portal.Tests/Auth` catalog for Identity/account behavior tests
- [X] T004 [P] Create a `Portal/Services/EmailTemplates` directory for account email templates
- [X] T005 [P] Check that `specs/FB-003-auth-account/contracts/auth-account-contract.md` covers registration, confirmation, password login and Google OAuth flows

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: General auth/email contracts without which user stories should not begin.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T006 Check `Portal/Program.cs`: Identity registered with `RequireConfirmedAccount = true`, default route `{controller=Home}/{action=Main}/{id?}` does not change
- [X] T007 Check `Database/dbo/Tables/AspNetUsers.sql`, `Database/dbo/Tables/AspNetUserLogins.sql`, `Database/dbo/Tables/AspNetRoles.sql`, `Database/dbo/Tables/AspNetUserRoles.sql`, `Database/dbo/Tables/UserProfile.sql`: no new schema changes required for FB-003
- [X] T008 Check the absence of EF migrations directory in `Portal/` and `Portal.Tests/Settings/NoEfMigrationsTests.cs`
- [X] T009 [P] Create a test fake email sender for account tests in `Portal.Tests/Auth/FakeEmailSender.cs`
- [X] T010 [P] Create test helper classes for Identity user manager/sign-in scenarios in `Portal.Tests/Auth/AuthTestHelpers.cs`
- [X] T011 Add observability checklist for auth events and secret-safe logging to `specs/FB-003-auth-account/quickstart.md`
- [X] T012 Check that new tasks do not add plaintext SMTP/OAuth secrets to `Portal/Program.cs`, `Portal/appsettings.json`, `Portal/appsettings.Development.json`

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Email Registration and Confirmation (Priority: P1)

**Goal**: the new user registers with email/password, receives a full HTML confirmation letter, confirms the email, receives `UserProfile` and the role of `user`.

**Independent Test**: register a new email, check HTML confirmation email, open link, verify `EmailConfirmed = true`, the presence of `UserProfile` and the role of `user`; simulate the failure of sending email and check rollback created user.

### Tests / Verification for User Story 1

- [X] T013 [P] [US1] Add tests for HTML confirmation template content and URL encoding to `Portal.Tests/EmailTemplates/AccountEmailTemplatesTests.cs`
- [X] T014 [P] [US1] Add test for registration email delivery failure rollback to `Portal.Tests/Auth/RegisterEmailDeliveryFailureTests.cs`
- [X] T015 [P] [US1] Add test for idempotent confirmation flow without duplicate ZZXPH0ZZ/role membership to `Portal.Tests/Auth/ConfirmEmailBootstrapTests.cs`
- [X] T016 [US1] Prepare a manual check of Register/ConfirmRegister/ConfirmEmail desktop/mobile/error states in `specs/FB-003-auth-account/quickstart.md`

### Implementation for User Story 1

- [X] T017 [P] [US1] Create a `AccountEmailTemplates.BuildEmailConfirmationMessage` in `Portal/Services/EmailTemplates/AccountEmailTemplates.cs`
- [X] T018 [US1] Connect HTML confirmation template to `Portal/Areas/Identity/Pages/Account/Register.cshtml.cs`
- [X] T019 [ZUS1] Implement the rollback of a newly created Identity user via `_userManager.DeleteAsync(user)` when `_emailSender.SendEmailAsync` fails in `Portal/Areas/Identity/Pages/Account/Register.cshtml.cs`
- [X] T020 [US1] Add user-facing registration error for email delivery failure to `Portal/Areas/Identity/Pages/Account/Register.cshtml.cs`
- [X] T021 [US1] Update `Portal/Services/EmailService.cs`: SMTP failure logged through Serilog without confirmation token/SMTP secret and no exception is swallowed
- [X] T022 [US1] Make `ConfirmEmailModel.createUserProfile` idempotent for `UserProfile` and the role of `user` in `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml.cs`
- [X] T023 [US1] Check that `Portal/Areas/Identity/Pages/Account/Register.cshtml` does not change the composition of the email/password/confirm password fields and saves the current account layout

**Checkpoint**: US1 operates independently: registration, email confirmation, rollback for delivery failure and account bootstrap are verifiable separately.

---

## Phase 4: User Story 2 - Email and Password Login (Priority: P1)

**Goal**: A confirmed user logs in via email/password, an unconfirmed or incorrect login gets a secure error without disclosing unnecessary details.

**Independent Test: Confirm your account, execute a successful login, then check invalid password and unconfirmed account branches.

### Tests / Verification for User Story 2

- [X] T024 [P] [US2] Add tests for confirmed/unconfirmed password login behavior to `Portal.Tests/Auth/PasswordLoginTests.cs`
- [X] T025 [P] [US2] Add tests for neutral invalid login messaging to `Portal.Tests/Auth/PasswordLoginErrorTests.cs`
- [X] T026 [US2] Prepare a manual check Login page desktop/mobile/error states in `specs/FB-003-auth-account/quickstart.md`

### Implementation for User Story 2

- [X] T027 [US2] Check and update `Portal/Areas/Identity/Pages/Account/Login.cshtml.cs` if necessary so that password login uses `PasswordSignInAsync` without custom password handling
- [X] T028 [US2] Add Serilog login success/failure events without password/token logging to `Portal/Areas/Identity/Pages/Account/Login.cshtml.cs`
- [X] T029 [US2] Check `Portal/Areas/Identity/Pages/Account/Login.cshtml`: existing form fields and account layout preserved, no sidebar/topbar/navigation changes

**Checkpoint**: US2 works independently: password login baseline is verified and does not break US1.

---

## Phase 5: User Story 3 - Google OAuth and Account Linking (Priority: P2)

**Goal**: User logs in via Google; verified Google email links to existing local account, Google-only account gets prompted to use Google when password login.

**Independent Test**: configure Google OAuth credentials outside tracked files, pass external login for existing local user, new Google user, Google-only password-login and unverified/missing email branches.

### Tests / Verification for User Story 3

- [X] T030 [P] [US3] Add tests for verified Google email linking to an existing user in `Portal.Tests/Auth/GoogleAccountLinkingTests.cs`
- [X] T031 [P] [US3] Add tests for rejected Google login without verified email to `Portal.Tests/Auth/GoogleAccountLinkingTests.cs`
- [X] T032 [P] [US3] Add tests for Google-only account password-login hint to `Portal.Tests/Auth/GoogleOnlyPasswordLoginTests.cs`
- [X] T033 [US3] Update the manual Google OAuth verification in ZZXPH0Z

### Implementation for User Story 3

- [X] T034 [US3] Add `Microsoft.AspNetCore.Authentication.Google` PackageReference to `Portal/Portal.csproj`
- [X] T035 [US3] Register Google authentication provider with `Portal/Program.cs` by reading ClientId/ClientSecret only from approved bootstrap/secret configuration
- [X] T036 [US3] Add external login actions/handlers for Challenge and Callback to `Portal/Areas/Identity/Pages/Account/Login.cshtml.cs`
- [X] T037 [US3] Implement verified-email lookup and linking existing Identity user through Identity APIs in ZZXPH0Z
- [X] T038 [US3] Create a Google-only Identity user without local password with verified Google email without existing user in ZZXPH0Z
- [X] T039 [US3] Reject Google OAuth response without email or verified email claim in ZZXPH0Z
- [X] T040 [US3] Draw Google sign-in action on existing Login page without new navigation entries in `Portal/Areas/Identity/Pages/Account/Login.cshtml`
- [X] T041 [US3] Draw Google sign-in action on existing Register page without new navigation entries in `Portal/Areas/Identity/Pages/Account/Register.cshtml`
- [X] T042 [US3] Add a Google-only password-login hint to `Portal/Areas/Identity/Pages/Account/Login.cshtml.cs`
- [X] T043 [US3] Add Serilog events for Google OAuth success/failure/linking without provider token/OAuth secret logging in `Portal/Areas/Identity/Pages/Account/Login.cshtml.cs`

**Checkpoint**: US3 runs independently on top of ZZXPH1ZZ/ZZXPH2ZZ: Google OAuth/linking checked without schema changes.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final quality, safety, UI and documentation check.

- [X] T044 Update `specs/FB-003-auth-account/quickstart.md` with actual commands and post-implementation inspection results
- [X] T045 [P] Check no new secrets/connection strings/tokens in `Portal/Program.cs`, `Portal/appsettings.json`, `Portal/appsettings.Development.json`, `Portal/Services/EmailService.cs`
- [X] T046 [P] Check no schema changes and EF migrations for FB-003 in `Database/`, `Portal/`, `Portal.Tests/Settings/NoEfMigrationsTests.cs`
- [X] T047 Run `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore` or write blocker to `specs/FB-003-auth-account/quickstart.md`
- [X] T048 Run `dotnet build Portal/Portal.csproj --no-restore` or write blocker to `specs/FB-003-auth-account/quickstart.md`
- [X] T049 Check the full `dotnet build Portal.sln --no-restore` through an SSDT environment or write an existing `Database.sqlproj` blocker to `specs/FB-003-auth-account/quickstart.md`
- [X] T050 Check UI manually: Register/Login/ConfirmRegister/ConfirmEmail desktop/mobile/error states, no overlays, keyboard access for basic actions; file task does not change
- [X] T051 Check observability manually: registration, confirmation email sent/failed, email confirmed, password login success/failure, Google OAuth success/failure/linking login without secrets/tokens; file task does not change
- [X] T052 Verify that `Portal/Views/Shared/_Navigation.cshtml`, `Portal/Views/Shared/_TopNavbar.cshtml`, `Portal/Views/Shared/_Layout.cshtml` and default route are not changed; file task does not change
- [X] T053 Update `specs/FB-003-auth-account/tasks.md`, noting performed checks and documented blockers after implementation

---

## Dependencies & Execution Order

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: Depends on Setup; blocks all user story phases.
- **US1 Registration and confirmation email**: It depends on the Foundational; MVP first scope.
- **US2 Entrance by email and password**: It depends on Foundational and uses a confirmed account from US1 for end-to-end manual checks, but backend branch checks can be written in parallel after Foundational.
- **US3 Google OAuth and Account Linking**: Depends on Foundational; for full manual flow requires a ZZXPH0ZZ/ZZXPH1ZZ baseline and a secure Google credential path.
- **Final Phase**: After the selected user stories

## Parallel Execution Examples

### After Phase 2

```text
Task A: T013, T014, T015 tests for US1
Task B: T024, T025 tests for US2
Task C: T030, T031, T032 tests for US3
```

### Within US1

```text
Task A: T017 email template helper
Task B: T014 rollback test
Task C: T016 quickstart manual checks
```

### Final Verification

```text
Task A: T045 secrets scan
Task B: T046 schema/migrations no-change check
Task C: T050 UI manual verification
```

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / US1.
4. Run US1 tests and manual confirmation email check.

### Incremental Delivery

1. Add US2 password login verification after US1.
2. Add US3 Google OAuth only after safe credential path is available.
3. Run Final Phase checks before handoff.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add Google ClientSecret, SMTP password or provider tokens to tracked files.
- Do not change the sidebar/topbar/layout/default route.
- Google OAuth UI is limited to existing Login/Register account pages; no new navigation entries are added.
- All operations of users/roles/external logins are performed via ASP.NET Core Identity APIs.
