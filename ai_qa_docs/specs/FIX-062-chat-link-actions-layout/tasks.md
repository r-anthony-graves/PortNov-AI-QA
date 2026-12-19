# Tasks: FIX-062 Chat link actions layout

**Input data**: `specs/FIX-062-chat-link-actions-layout/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-062-chat-link-actions-layout`

## Phase 1: Setup

- [x] T001 Check clean working tree and create branch `FIX-062-chat-link-actions-layout`.
- [x] T002 Add open Bug Backlog entry `FIX-062` to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-062-chat-link-actions-layout/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.
- [x] T004 Update `AGENTS.md` plan pointer to `specs/FIX-062-chat-link-actions-layout/plan.md`.

## Phase 2: Pre-fix UI reproduction

- [x] T005 Add pre-fix Playwright regression to `Portal.UiTests/FIX-062-chat-link-actions-layout.cs` using `UiBrowserLauncher`.
- [x] T006 Check readiness `http://localhost:64921/Chats`; if needed, start compose stack.
- [x] T007 Run pre-fix UI test with filter `FullyQualifiedName~FIX_062_chat_link_actions_layout` and record expected fail/diagnostic in `quickstart.md`.

## Phase 3: Implementation

- [x] T008 Update `Portal/Views/Chats/_LinksTab.cshtml` Actions cell to render a 2-column x 3-row equal-width labeled action grid.
- [x] T009 Update `Portal/wwwroot/css/style.css` with local grid/button styles; preserve existing button colors/icons.
- [x] T010 Verify confirmation/data attributes and inactive/disabled states still map to existing forms/actions.

## Phase 4: Verification and closeout

- [x] T011 Run relevant `Portal.Tests` ChatLink-focused checks or document no backend logic changes.
- [x] T012 Run temp-output `dotnet build Portal/Portal.csproj`.
- [x] T013 Run post-fix UI test `FullyQualifiedName~FIX_062_chat_link_actions_layout`.
- [x] T014 Run/record adjacent UI regression if practical (`FIX_061_chat_link_password_switch` or `FB_062_chat_link_qr_code`).
- [x] T015 Static check no direct `Chromium.LaunchAsync(...)` in FIX-062 UI test and no native alert/confirm in changed Links markup.
- [x] T016 Confirm no Database/schema/env changes and no new logs/secrets/PII.
- [x] T017 Close `docs/Bug-Backlog.md` item `FIX-062` after successful checks.
- [x] T018 Stage only FIX-062 files and create final commit `fix(FIX-062): chat-link-actions-layout`.
