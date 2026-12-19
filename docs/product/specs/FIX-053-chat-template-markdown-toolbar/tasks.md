# Tasks: FIX-053 Chat Template Markdown toolbar

**Input data**: `specs/FIX-053-chat-template-markdown-toolbar/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-053-chat-template-markdown-toolbar`

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-053-chat-template-markdown-toolbar` before changing the Bug Backlog/spec/tests/production- code.
- [X] T002 Add Bug Backlog `FIX-053` entry to `docs/Bug-Backlog.md`.
- [X] T003 Create `spec.md`, `plan.md`, `quickstart.md`, `tasks.md`.
- [X] T004 Check `docs/Portal-UI-Conventions.md`, `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/notifications.html`.

## Phase 2: Pre-fix reproduction

- [X] T005 Add `Portal.UiTests/FIX-053-chat-template-markdown-toolbar.cs` for Code button and toolbar alignment diagnostic.
- [X] T006 Run the pre-fix UI test and write fail/diagnostic to `quickstart.md`.

## Phase 3: Implementation

- [X] T007 Update `Portal/wwwroot/js/chat-template-editor.js` to allow `cmdCode` and `Ctrl+K`.
- [X] T008 Update `Portal/wwwroot/js/chat-template-editor.js` to mark the `View/Edit` button group for right alignment.
- [X] T009 Update `Portal/wwwroot/css/style.css` to keep formatting buttons left and align `View/Edit` right in the System Prompt toolbar.
- [X] T010 Verify links/images/quote remain blocked and preview/sanitizer/highlight behavior remains unchanged.

## Phase 4: Verification and closeout

- [X] T011 Start post-fix UI test `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_053_chat_template_markdown_toolbar`.
- [X] T012 Run adjacent FIX-051 UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_051_chat_template_markdown_preview`.
- [X] T013 Run adjacent FIX-052 UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_052_chat_template_markdown_highlight`.
- [X] T014 Run adjacent FB-059 UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB 059"|FullyQualifiedName~FB059"`.
- [X] T015 Start relevant build `dotnet build Portal/Portal.csproj --no-restore`.
- [X] T016 Check no Database/env/schema changes staged for FIX-053 and no direct Playwright launch in FIX-053 test.
- [X] T017 Update `quickstart.md` with actual results.
- [X] T018 Close `FIX-053` in `docs/Bug-Backlog.md`.
- [X] T019 Stage only FIX-053 files and commit `fix(FIX-053): chat template markdown toolbar`.
