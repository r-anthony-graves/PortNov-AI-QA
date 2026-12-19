# Tasks: FIX-052 Chat Template Markdown highlight

**Input data**: `specs/FIX-052-chat-template-markdown-highlight/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-052-chat-template-markdown-highlight`

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-052-chat-template-markdown-highlight` before changing the Bug Backlog/spec/tests/production- code.
- [X] T002 Add Bug Backlog `FIX-052` entry to `docs/Bug-Backlog.md`.
- [X] T003 Create `spec.md`, `plan.md`, `quickstart.md`, `tasks.md`.
- [X] T004 Check `docs/Portal-UI-Conventions.md`, `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/notifications.html`.

## Phase 2: Pre-fix reproduction

- [X] T005 Add `Portal.UiTests/FIX-052-chat-template-markdown-highlight.cs` for JSON highlighting and 5px editor spacing diagnostic.
- [X] T006 Run the pre-fix UI test and write fail/diagnostic to `quickstart.md`.

## Phase 3: Implementation

- [X] T007 Vendor local browser assets for `highlight.js` under `Portal/wwwroot/lib/highlightjs`.
- [X] T008 Load highlight CSS on Chat Template editor pages via `Portal/Views/Chats/Create.cshtml` and `Portal/Views/Chats/Edit.cshtml`.
- [X] T009 Load highlight JS before `chat-template-editor.js` via `Portal/Views/Chats/_EditorScripts.cshtml`.
- [X] T010 Update `Portal/wwwroot/js/chat-template-editor.js` to render fenced code with `highlight.js` and safe escaped fallback.
- [X] T011 Add 5px inner spacing to System Prompt textarea/preview in `Portal/wwwroot/css/style.css`.
- [X] T012 Verify observability/security: no prompt body in logs/notifications and unsafe preview content remains inactive.

## Phase 4: Verification and closeout

- [X] T013 Start post-fix UI test `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_052_chat_template_markdown_highlight`.
- [X] T014 Run adjacent FIX-051 UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_051_chat_template_markdown_preview`.
- [X] T015 Run adjacent FB-059 UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB 059"|FullyQualifiedName~FB059"`.
- [X] T016 Start relevant build `dotnet build Portal/Portal.csproj --no-restore`.
- [X] T017 Check no Database/env/schema changes staged for FIX-052 and no direct Playwright launch in FIX-052 test.
- [X] T018 Update `quickstart.md` with actual results.
- [X] T019 Close `FIX-052` in `docs/Bug-Backlog.md`.
- [X] T020 Stage only FIX-052 files and commit `fix(FIX-052): chat template markdown highlight`.
