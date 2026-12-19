# FIX-085 Default System Prompt from Contact Request

**Input data**: `specs/FIX-085-default-system-prompt-contact-request/spec.md`, `plan.md`

- [x] T001 Create a dedicated branch `FIX-085-default-system-prompt-contact-request`.
- [x] T002 Add a `FIX-085` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `spec.md`, `plan.md`, `quickstart.md` and `tasks.md`.
- [x] T004 Add a focused Playwright diagnostic `Portal.UiTests/FIX-085-default-system-prompt-contact-request.cs` that expects `General - Contact request` body on `/Chats/Create`.
- [x] T005 Run pre-fix UI diagnostic and write the expected fail to `quickstart.md`.
- [x] T006 Update `Portal/Services/Chats/ChatTemplateDefaults.cs` to match seeded `General - Contact request`.
- [x] T007 Update focused backend tests in `Portal.Tests/Chats/ChatTemplateDefaultsTests.cs` for default/seed alignment.
- [x] T008 Start focused backend tests.
- [x] T009 Start post-fix focused UI diagnostic.
- [x] T010 Launch Portal build and no-schema/no-env/browser-launch checks.
- [x] T011 Close `FIX-085` in Bug Backlog after checks.
- [x] T012 Stage only FIX-085 files and commit `fix(FIX-085): default system prompt contact request`.
