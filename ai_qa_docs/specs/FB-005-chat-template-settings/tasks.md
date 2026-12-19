# Tasks: Setting up a chat template

> **PARTIALLY SUPERSEDED BY FB-028 (2026-05-13)**: historical required-field builder, field validation/criticality/retry controls and `ChatTemplateRequiredFields` were removed from MVP. Retain only the simple template concepts: title, system prompt, dialog initiator, opening message, completion message and links. New feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState`.
**Input**: design artifacts from `/specs/FB-005-chat-template-settings/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/chats-mvc-contract.md, quickstart.md

## Phase 1: Setup

- [X] T001 Verify current git/worktree context and protect unrelated Database changes in repository root
- [X] T002 Inspect existing Portal MVC layout, navigation, DbContext, auth and test patterns in Portal/
- [X] T003 Verify .gitignore covers .NET build outputs in .gitignore

## Phase 2: Foundational

- [X] T004 Add `ChatTemplates` schema object in Database/dbo/Tables/ChatTemplates.sql
- [X] T005 Add `ChatTemplateRequiredFields` schema object in Database/dbo/Tables/ChatTemplateRequiredFields.sql
- [X] T006 Add chat template EF/domain models and enums in Portal/Models/Chats/ChatTemplateModels.cs
- [X] T007 Add chat template editor/list view models in Portal/Models/Chats/ChatTemplateViewModels.cs
- [X] T008 Register chat template DbSets and model configuration in Portal/Data/ApplicationDbContext.cs

## Phase 3: User Story 1 - Creating a Chat Template (P1)

**Goal**: user can create a chat template with base settings.

**Independent Test**: create valid template, reject Bot without opening message, return to list.

- [X] T009 [P] [US1] Add validation tests for base template create rules in Portal.Tests/Chats/ChatTemplateValidationTests.cs
- [X] T010 [US1] Implement `ChatsController` list/create GET/POST actions in Portal/Controllers/ChatsController.cs
- [X] T011 [US1] Implement `/Chats` list view in Portal/Views/Chats/Index.cshtml
- [X] T012 [US1] Implement create editor view in Portal/Views/Chats/Create.cshtml
- [X] T013 [US1] Add `Chat Templates` sidebar entry using `/Chats` route in Portal/Views/Shared/_Navigation.cshtml

## Phase 4: User Story 2 - Configure mandatory fields (P1)

**Goal**: user can add/edit/remove/order required fields inline with validation settings.

**Independent Test**: save email and US phone fields, reject invalid regex, preserve user input.

- [X] T014 [P] [US2] Add required-field validation and ordering tests in Portal.Tests/Chats/ChatTemplateValidationTests.cs
- [X] T015 [US2] Add required-field mapping and server validation helpers in Portal/Controllers/ChatsController.cs
- [X] T016 [US2] Add inline required fields editor markup and lightweight add/remove/reorder script in Portal/Views/Chats/Create.cshtml
- [X] T017 [US2] Reuse inline required fields editor on edit page in Portal/Views/Chats/Edit.cshtml

## Phase 5: User Story 3 - Editing and Safe Save (P2)

**Goal**: owner can edit existing template; other users cannot access it.

**Independent Test**: edit own completion message; direct URL for another user's template returns non-disclosing result.

- [X] T018 [P] [US3] Add ownership authorization tests in Portal.Tests/Chats/ChatTemplateAuthorizationTests.cs
- [X] T019 [US3] Implement edit GET/POST ownership-safe actions in Portal/Controllers/ChatsController.cs
- [X] T020 [US3] Implement edit editor view in Portal/Views/Chats/Edit.cshtml
- [X] T020A [US3] Implement owner-only Delete POST action and Delete button in Portal/Controllers/ChatsController.cs and Portal/Views/Chats/Edit.cshtml

## Phase 6: Polish & Cross-Cutting

- [X] T021 [P] Add schema text tests for FB-005 SQL objects in Portal.Tests/Chats/ChatTemplateSchemaTests.cs
- [X] T022 Add Serilog-safe logging for create/update/access denied/save failures in Portal/Controllers/ChatsController.cs
- [X] T023 Run `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore`
- [X] T024 Run `dotnet build Portal/Portal.csproj --no-restore`
- [X] T025 Verify unauthenticated `/Chats` smoke behavior and document pending authenticated visual QA in specs/FB-005-chat-template-settings/tasks.md
- [X] T026 Verify local DB schema sync/post-sync objects for FB-005 against the inherited FB-004 target database
- [X] T027 Update tasks.md checkboxes and final implementation notes in specs/FB-005-chat-template-settings/tasks.md

## Implementation Notes

- `dotnet build Portal/Portal.csproj --no-restore` passed after stopping the local dev server that was locking `Portal.exe`.
- `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore` passed: 96 tests.
- Local dev server started at `http://localhost:5085`; unauthenticated `/Chats` and `/Chats/Create` return Identity redirects, and `/Identity/Account/Login` returns 200.
- FB-005 local DB schema sync/post-sync verification completed against the inherited FB-004 target: local SQL Server catalog `portal`; `dbo.ChatTemplates` and `dbo.ChatTemplateRequiredFields` exist after applying the Database project table scripts.
- Full authenticated visual/manual create/edit QA still requires signing into a configured DB-backed account; unauthenticated route smoke check is complete.
- Delete chat template was added after owner confirmation; it archives the template with `IsArchived = true` and removes it from `/Chats`.
- UI labels were synchronized after owner review: sidebar, breadcrumbs and list title use `Chat Templates`; create page title uses `Create chat template`; list primary action uses `New template`; route remains `/Chats`.

## Dependencies

- Phase 1 before Phase 2.
- Phase 2 blocks all user stories.
- US1 and US2 are both P1; implement US1 first because create flow hosts the editor.
- US3 depends on the data and editor foundation from US1/US2.
- Polish follows all user stories.

## Parallel Opportunities

- T009, T014, T018 and T021 can be authored around different test concerns.
- SQL files T004/T005 can be written independently from view model T007 after model names are agreed.
- Views can be adjusted after controller contracts stabilize.

## Implementation Strategy

Start with schema and EF model consistency, then deliver MVP create/list flow, then required-field editor, then edit/ownership hardening. Keep every change inside the agreed MVC/Razor, Identity, EF Core and Database project boundaries.
