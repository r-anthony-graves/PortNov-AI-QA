# Tasks: Email confirmation registration toast

**Input data**: Design documents from `specs/FIX-019-email-confirmation-registration-toast/`
**Preconditions**: plan.md, spec.md

**Tests**: UI regression is mandatory because the bug is visible in the registration confirmation flow. Backend regression is required for page-local message and `[TempData]` absence.

## Phase 1: Setup

- [x] T001 Check out `docs/Bug-Backlog.md`, `docs/Feature-Backlog.md` and Spec Kit templates.
- [x] T002 Create a dedicated branch `FIX-019-email-confirmation-registration-toast` before changing the Bug Backlog/spec/tests/production- code.
- [x] T003 Add a `FIX-019` entry to `docs/Bug-Backlog.md`.
- [x] T004 Create `spec.md`, `plan.md`, `tasks.md`, `quickstart.md` in `specs/FIX-019-email-confirmation-registration-toast/`.
- [x] T005 Check UI references `UILib/notifications.html` and `UILib/toast_notifications.html`.

## Phase 2: Pre-Fix UI Trace

- [x] T006 Add Playwright UI test `Portal.UiTests/FIX-019-email-confirmation-registration-toast.cs` via `UiBrowserLauncher`.
- [x] T007 Check the readiness of `http://localhost:64921/Chats`; if necessary, lift the Portal locally or through compose.
- [x] T008 Run pre-fix UI test `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_019_email_confirmation_registration_toast`.
- [x] T009 Record pre-fix fail and diagnostic artifacts in `quickstart.md`.

## Phase 3: Implementation

- [x] T010 Update `Portal.Tests/Auth/ConfirmEmailBootstrapTests.cs`: Success branch should show page-local `Email address confirmed.` and not have `[TempData]`.
- [x] T011 Update `Portal/Areas/Identity/Pages/Account/ConfirmEmail.cshtml.cs`: Set success `StatusMessage` without TempData.
- [x] T012 Check that invalid token and bootstrap failure messages are not changed.

## Phase 4: Verification And Closeout

- [x] T013 Launch `dotnet test Portal.Tests/Portal.Tests.csproj --filter ConfirmEmailBootstrapTests`.
- [x] T014 Launch `dotnet build Portal/Portal.csproj`.
- [x] T015 Start post-fix UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_019_email_confirmation_registration_toast`.
- [x] T016 If possible, run adjacent FIX-016 UI regression `FullyQualifiedName~FIX_016_email_confirmation_login_message`.
- [x] T017 Check the absence of direct Playwright browser launch outside `UiBrowserLauncher`.
- [x] T018 Check out no-schema/config/security/observability impacts.
- [x] T019 Update `quickstart.md` with actual results.
- [x] T020 Transfer `FIX-019` to `docs/Bug-Backlog.md` to `[x]` only after successful checks.
- [x] T021 Stage only FIX-019 files and create commit `fix(FIX-019): email-confirmation-registration-toast`.

## Dependencies and implementation

- Setup completed before test/production changes.
- Pre-fix UI trace must be added and run before changing the production code.
- Backend/UI verification and closeout are performed after implementation.
