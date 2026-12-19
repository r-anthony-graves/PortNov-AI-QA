# Tasks: FIX-074 Chat Template edit and onboarding tour follow- ups

**Input data**: `specs/FIX-074-chat-template-tour-polish/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-074-chat-template-tour-polish`

## Phase 1: Setup

- [x] T001 Check the mandatory `/speckit.fix` templates/backlogs and create branch `FIX-074-chat-template-tour-polish`.
- [x] T002 Add a `FIX-074` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `spec.md`, `plan.md`, `quickstart.md` and `tasks.md` for `FIX-074`.

## Phase 2: Pre-fix UI evidence

- [x] T004 Add `Portal.UiTests/FIX-074-chat-template-tour-polish.cs` with diagnostic assertions for validation, tour, tabs, links, delete, inline help and wrapper animation.
- [x] T005 Check readiness `http://localhost:64921/Chats`; start compose stack if needed.
- [x] T006 Run pre-fix UI filter and record expected fail/diagnostic in `quickstart.md`.

## Phase 3: Implementation

- [x] T007 Update `Portal/Models/Chats/ChatTemplateViewModels.cs` and relevant backend tests so Opening message is optional for Bot.
- [x] T008 Update resource-backed inline help keys/text for Opening message and Closing message.
- [x] T009 Update `Portal/Services/Onboarding/OnboardingTourKeys.cs`, `Portal/Resources/OnboardingTourResources.resx`, tour anchors and JS/CSS for requested copy, steps, Esc behavior and suppress-link typography.
- [x] T010 Update `Portal/Views/Chats/_EditorTabs.cshtml` to expose disabled-tab hover text without enabling tabs.
- [x] T011 Update `Portal/Views/Chats/_LinksTab.cshtml` to render public URLs as safe new-tab anchors.
- [x] T012 Remove `animated fadeInRight` from requested `wrapper wrapper-content` sections only.
- [x] T013 Add Chat Templates list Delete button/form using shared confirmation and existing `ChatsController.Delete`.

## Phase 4: Verification

- [x] T014 Run focused backend/resource tests and record result in `quickstart.md`.
- [x] T015 Run Portal build and record result in `quickstart.md`.
- [x] T016 Rerun post-fix FIX-074 UI test and record result in `quickstart.md`.
- [x] T017 Run browser-launch helper, DB-backed inline help, approved Database/env and `git diff --check` scans.
- [x] T018 Close `FIX-074` in `docs/Bug-Backlog.md` only after checks pass or document blocker.
- [x] T019 Stage only FIX-074 files and commit `fix(FIX-074): chat template tour polish`.
