# Tasks: FIX-060 QR preview error message

**Input data**: `specs/FIX-060-qr-preview-error-message/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-060-qr-preview-error-message`

## Phase 1: Setup

- [x] T001 Check clean working tree and create branch `FIX-060-qr-preview-error-message`.
- [x] T002 Add open Bug Backlog entry `FIX-060` to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-060-qr-preview-error-message/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.
- [x] T004 Check UI convention docs and `UILib/notifications.html`.

## Phase 2: Foundational

- [x] T005 Add pre-fix Playwright regression to `Portal.UiTests/FIX-060-qr-preview-error-message.cs`.
- [x] T006 Run pre-fix UI test and record expected fail/diagnostic in `quickstart.md`.
- [x] T007 UI test uses `Portal.UiTests/UiBrowserLauncher.cs` and has no direct `Chromium.LaunchAsync(...)`.

## Phase 3: Fix

- [x] T008 Make a minimum UI-state fix in `Portal/Views/Chats/_ChatLinkQrCodeModal.cshtml` and `Portal/wwwroot/js/chat-link-qr-code.js`.
- [x] T009 Preserve real image failure behavior and Portal notification convention.

## Final phase.

- [x] T010 Perform `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T011 Perform adjacent backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~FB062`.
- [x] T012 Perform post-fix UI regression `FullyQualifiedName~FIX_060_qr_preview_error_message`.
- [x] T013 Perform adjacent FB-062 UI regression `FullyQualifiedName~FB_062_chat_link_qr_code`.
- [x] T014 Check the absence of direct Playwright launch, native alert/confirm, Database/env/schema changes and secret/PII logging changes.
- [x] T015 Update `quickstart.md` with actual pre/post/build/test results.
- [x] T016 Close `docs/Bug-Backlog.md` item `FIX-060` after successful inspections.
- [x] T017 Stage only FIX-060 files and create final commit `fix(FIX-060): qr preview error message`.
