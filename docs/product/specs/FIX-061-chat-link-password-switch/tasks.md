# Tasks: FIX-061 Chat link password switch

**Input data**: `specs/FIX-061-chat-link-password-switch/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-061-chat-link-password-switch`

## Phase 1: Setup

- [x] T001 Check Bug Backlog/specs and assign `FIX-061`.
- [x] T002 Create branch `FIX-061-chat-link-password-switch` before file changes.
- [x] T003 Add open Bug Backlog entry `FIX-061` to `docs/Bug-Backlog.md`.
- [x] T004 Create `specs/FIX-061-chat-link-password-switch/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.
- [x] T005 Check `docs/Portal-UI-Conventions.md` and `UILib/form_advanced.html`.

## Phase 2: Foundational

- [x] T006 Add pre-fix Playwright regression to `Portal.UiTests/FIX-061-chat-link-password-switch.cs`.
- [x] T007 Run pre-fix UI test and record expected fail/diagnostic in `quickstart.md`.
- [x] T008 UI test uses `Portal.UiTests/UiBrowserLauncher.cs` and has no direct `Chromium.LaunchAsync(...)`.

## Phase 3: Fix

- [x] T009 Replace create-link `Password protected` ordinary checkbox in `Portal/Views/Chats/_LinksTab.cshtml` with `onoffswitch` markup.
- [x] T010 Replace inline edit password ordinary checkbox in `Portal/Views/Chats/_LinksTab.cshtml` with `onoffswitch` markup.
- [x] T011 Preserve `.chat-link-password-toggle`, checked/disabled states and MVC binding semantics.

## Final phase.

- [x] T012 Perform `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T013 Perform relevant `Portal.Tests` or document no backend logic change.
- [x] T014 Perform post-fix UI regression `FullyQualifiedName~FIX_061_chat_link_password_switch`.
- [x] T015 Check the absence of direct Playwright launch, native alert/confirm, Database/env/schema changes and secret/PII logging changes.
- [x] T016 Update `quickstart.md` with actual pre/post/build/test results.
- [x] T017 Close `docs/Bug-Backlog.md` item `FIX-061` after successful inspections.
- [x] T018 Stage only FIX-061 files and create final commit `fix(FIX-061): chat link password switch`.
