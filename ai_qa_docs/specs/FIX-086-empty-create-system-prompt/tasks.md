# FIX-086 Empty Create System Prompt

**Input data**: `specs/FIX-086-empty-create-system-prompt/spec.md`, `plan.md`

- [x] T001 Create a dedicated branch `FIX-086-empty-create-system-prompt`.
- [x] T002 Add a `FIX-086` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `spec.md`, `plan.md`, `quickstart.md` and `tasks.md`.
- [x] T004 Add focused Playwright diagnostic `Portal.UiTests/FIX-086-empty-create-system-prompt.cs`, which expects empty `SystemPrompt` on `/Chats/Create`.
- [x] T005 Run pre-fix UI diagnostic and write the expected fail to `quickstart.md`.
- [x] T006 `Portal/Controllers/ChatsController.cs` so GET Create no longer assigns a default System Prompt.
- [x] T007 Update obsolete `Portal.UiTests/FIX-085-default-system-prompt-contact-request.cs` to align with the superseding empty-default behavior.
- [x] T008 Focused backend tests in `Portal.Tests/Chats/FB059_SystemPromptTemplateCatalogTests.cs` for empty create default.
- [x] T009 Start focused backend tests.
- [x] T010 Start post-fix focused UI diagnostic.
- [x] T011 Launch Portal build and no-schema/no-env/browser-launch checks.
- [x] T012 Close `FIX-086` in Bug Backlog after checks.
- [x] T013 Stage only FIX-086 files and commit `fix(FIX-086): empty create system prompt`.
