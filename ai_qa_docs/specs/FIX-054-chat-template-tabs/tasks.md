# Tasks: FIX-054 Chat Template unsaved tabs

**Input data**: `specs/FIX-054-chat-template-tabs/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-054-chat-template-tabs`

## Phase 1: Setup

- [X] T001 Confirm dedicated branch `FIX-054-chat-template-tabs`.
- [X] T002 Add Bug Backlog `FIX-054` entry to `docs/Bug-Backlog.md`.
- [X] T003 Create `spec.md`, `plan.md`, `quickstart.md`, `tasks.md`.
- [X] T004 Check `docs/Portal-UI-Conventions.md`, `UILib/tabs.html`, `UILib/tabs_panels.html`, `UILib/buttons.html`.

## Phase 2: Pre-fix reproduction

- [X] T005 Add `Portal.UiTests/FIX-054-chat-template-tabs.cs` for unsaved tabs, old guard text and Save/Cancel action-row reproduction.
- [X] T006 Run the pre-fix UI test and write fail/diagnostic to `quickstart.md`.

## Phase 3: Implementation

- [X] T007 Update `_EditorTabs.cshtml` to render one Template-tab alert `Save this template to edit additional parameters` for unsaved Create.
- [X] T008 Mark non-Template tabs disabled before save with light text/no hover and prevent click/query-string activation in `_EditorScripts.cshtml`.
- [X] T009 Move main Save/Cancel action row outside Template pane while preserving the same template form submit/cancel behavior.
- [X] T010 Remove old unsaved guard alerts from Links, Client notification templates, Events, Calendars and Webhooks panes.

## Phase 4: Verification and closeout

- [X] T011 Start post-fix UI test `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_054_chat_template_tabs`.
- [X] T012 Run adjacent FB-060 UI regression if available.
- [X] T013 Run the relevant backend tests/build.
- [X] T014 Check no Database/env/schema changes staged for FIX-054 and no direct Playwright launch in FIX-054 test.
- [X] T015 Update `quickstart.md` with actual results.
- [X] T016 Close `FIX-054` in `docs/Bug-Backlog.md`.
- [X] T017 Stage only FIX-054 files and commit `fix(FIX-054): chat template tabs`.
