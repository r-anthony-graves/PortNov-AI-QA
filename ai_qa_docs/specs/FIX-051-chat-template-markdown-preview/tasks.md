# Tasks: FIX-051 Chat Template Markdown preview

**Input data**: `specs/FIX-051-chat-template-markdown-preview/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-051-chat-template-markdown-preview`

## Phase 1: Setup

- [X] T001 Create a dedicated branch `FIX-051-chat-template-markdown-preview` before changing the Bug Backlog/spec/tests/production- code.
- [X] T002 Add Bug Backlog `FIX-051` entry to `docs/Bug-Backlog.md`.
- [X] T003 Create `spec.md`, `plan.md`, `quickstart.md`, `tasks.md`.
- [X] T004 Check `docs/Portal-UI-Conventions.md`, `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/notifications.html`.

## Phase 2: Pre-fix reproduction

- [X] T005 Add `Portal.UiTests/FIX-051-chat-template-markdown-preview.cs` for fenced code, soft line break and sanitizer diagnostic.
- [X] T006 Run the pre-fix UI test and write fail/diagnostic to `quickstart.md`.

## Phase 3: Implementation

- [X] T007 Vendor local browser assets for `markdown-it` and DOMPurify under `Portal/wwwroot/lib`.
- [X] T008 Load new assets on Chat Template editor pages via `Portal/Views/Chats/_EditorScripts.cshtml`.
- [X] T009 Update `Portal/wwwroot/js/chat-template-editor.js` to render preview with `markdown-it` `breaks: true`, DOMPurify sanitizer and safe fallback.
- [X] T010 Verify toolbar restrictions, preset replacement and default View mode remain unchanged.
- [X] T011 Verify observability/security: no prompt body in logs/notifications and unsafe preview content remains inactive.

## Phase 4: Verification and closeout

- [X] T012 Start post-fix UI test `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_051_chat_template_markdown_preview`.
- [X] T013 Run adjacent FB-059 UI regression `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB 059"|FullyQualifiedName~FB059"`.
- [X] T014 Start relevant build `dotnet build Portal/Portal.csproj --no-restore`.
- [X] T015 Check no Database/env/schema changes staged for FIX-051 and no direct Playwright launch in FIX-051 test.
- [X] T016 Update `quickstart.md` with actual results.
- [X] T017 Close `FIX-051` in `docs/Bug-Backlog.md`.
- [X] T018 Stage only FIX-051 files and commit `fix(FIX-051): chat template markdown preview`.
