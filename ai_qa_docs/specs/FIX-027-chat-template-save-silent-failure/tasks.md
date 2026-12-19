# FIX-027 Chat Template Save Silent Failure

**Input data**: `spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-027-chat-template-save-silent-failure`

## Phase 1: Setup

- [x] T001 Check that the current branch is `FIX-027-chat-template-save-silent-failure`.
- [x] T002 Add a `FIX-027` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create `specs/FIX-027-chat-template-save-silent-failure/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`.

## Phase 2: Pre-fix evidence

- [x] T004 Add `Portal.UiTests/FIX-027-chat-template-save-silent-failure.cs` via `UiBrowserLauncher`.
- [x] T005 Check the availability of `http://localhost:64921/Chats`; if necessary, raise the compose stack.
- [x] T006 Run pre-fix UI test filter `FullyQualifiedName~FIX_027_chat_template_save_silent_failure` and write fail evidence to `quickstart.md`.

## Phase 3: Fix and tests

- [x] T007 Add backend regression for MVC object validation boundary to `Portal.Tests/Chats/ChatTemplateValidationTests.cs`.
- [x] T008 Correct `Portal/Models/Chats/ChatTemplateViewModels.cs` to prevent presentation-only tab view models from validating template save.
- [x] T009 Run 'dotnet test Portal.Tests/Portal.Tests.csproj --filter' ChatTemplate|FIX027" -p:StaticWebAssetsEnabled=false`.
- [x] T010 Launch `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- [x] T011 Run post-fix UI test filter `FullyQualifiedName~FIX_027_chat_template_save_silent_failure`.

## Phase 4: Closeout

- [x] T012 Update `quickstart.md` with pre/post evidence, backend/build results, schema/observability notes.
- [x] T013 After successful inspections, close `FIX-027` in `docs/Bug-Backlog.md`.
- [x] T014 Check `git status`, stage only FIX-027 files, create commit `fix(FIX-027): chat template save silent failure`.
