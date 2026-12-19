# Tasks: FIX-048 chatwebapp list formatting

**Input data**: Design documents from `/specs/FIX-048-chatwebapp-list-formatting/`  
**Preconditions**: plan.md, spec.md

## Phase 1: Setup

- [x] T001 Check the entry in `docs/Bug-Backlog.md` for `FIX-048`.
- [x] T002 Check that the current branch is `FIX-048-chatwebapp-list-formatting`.
- [x] T003 Prepare `spec.md`, `plan.md`, `quickstart.md` and `tasks.md`.
- [x] T004 Check `docs/Portal-UI-Conventions.md` and `UILib/chat_view.html`; fix that a new UI/navigation pattern is not required.

## Phase 2: Pre-Fix Evidence

- [x] T005 Add UI regression to `Portal.UiTests/FIX-048-chatwebapp-list-formatting.cs`.
- [x] T006 Run pre-fix UI regression and record expected fail/diagnostic in `quickstart.md`.

## Phase 3: Implementation

- [x] T007 Update `ChatWebApp/wwwroot/css/chat.css` so non-attachment `.chat-message p` preserves newline-separated plain text.
- [x] T008 Verify streamed and realtime appended messages use the same paragraph styling without unsafe HTML rendering.

## Phase 4: Verification

- [x] T009 Start post-fix UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_048_chatwebapp_list_formatting`.
- [x] T010 Launch `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`.
- [x] T011 Check no changes to `Database/` and `.env.example`.
- [x] T012 Update `quickstart.md` with actual results.
- [x] T013 Close `docs/Bug-Backlog.md` item `FIX-048` after successful checks.
- [x] T014 Stage only FIX-048 files and create final commit `fix(FIX-048): chatwebapp list formatting`.
