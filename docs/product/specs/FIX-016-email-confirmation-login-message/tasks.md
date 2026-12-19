# FIX-016 email confirmation login message

**Input data**: `specs/FIX-016-email-confirmation-login-message/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-016-email-confirmation-login-message`

## Phase 1: Setup

- [x] T001 Create a dedicated branch `FIX-016-email-confirmation-login-message`.
- [x] T002 Add `FIX-016` to `docs/Bug-Backlog.md`.
- [x] T003 Create spec/plan/quickstart/tasks in `specs/FIX-016-email-confirmation-login-message/`.

## Phase 2: Pre-fix reproduction

- [x] T004 Add `Portal.UiTests/FIX-016-email-confirmation-login-message.cs` with first-login notification regression via `UiBrowserLauncher`.
- [x] T005 Run the pre-fix UI test and write fail/diagnostics to `quickstart.md`.

## Phase 3: Implementation

- [x] T006 Update `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml.cs` to prevent success paths from writing customer-facing messages in TempData.
- [x] T007 Update `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml` to prevent empty success message rendering the placeholder.
- [x] T008 Update `Portal.Tests/Auth/ConfirmEmailBootstrapTests.cs` for lack of success `StatusMessage` and failure behavior.

## Phase 4: Verification and closeout

- [x] T009 Launch `dotnet test Portal.Tests/Portal.Tests.csproj --filter ConfirmEmailBootstrapTests`.
- [x] T010 Launch `dotnet build Portal/Portal.csproj`.
- [x] T011 Start post-fix UI test `FullyQualifiedName~FIX_016_email_confirmation_login_message`.
- [x] T012 Check for forbidden success copy in production UI code.
- [x] T013 Update `quickstart.md` with actual results.
- [x] T014 Close `FIX-016` in `docs/Bug-Backlog.md`.
- [x] T015 Stage only FIX-016 files and commit `fix(FIX-016): email-confirmation-login-message`.
