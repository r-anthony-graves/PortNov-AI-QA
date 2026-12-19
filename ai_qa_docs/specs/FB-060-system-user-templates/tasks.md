# FB-060 System Templates and User Templates for System Prompt

**Input data**: Design documents from `/specs/FB-060-system-user-templates/`
**Preconditions**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/)

**Tests**: Backend tests for DB-backed user prompt templates, owner scoping, validation, soft deletestale/missing handling and logging redaction. Feature-specific Playwright UI tests in `Portal.UiTests/FB-060-system-user-templates.cs` because of UI behaviorChanges in Chat Templates editor.
**Observability**: Serilog/error-handling checks for user template list/create/load/delete paths and explicit verification that prompt/template bodies are not logged.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: You can run in parallel if the files are different and there is no dependency.
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`, `US4`, `US5`).
- The description specifies the exact path to the file or explicitly states that the task does not change the files.

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Prepare the context of the feature and check agreed limits without changing behavior.

- [X] T001 Check that `specs/FB-060-system-user-templates/spec.md` fixes the agreed UI/navigation solution, soft delete clarification, UILib references and no unresolved clarification markers
- [X] T002 Check constitution gates, Database/SSDT workflow and no-new-frontend-pipeline constraints in `specs/FB-060-system-user-templates/plan.md`
- [X] T003 [P] Check `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/table_basic.html`, `UILib/buttons.html`, `UILib/modal_window.html`, `UILib/sweetalert.html`, `UILib/notifications.html`, `UILib/toast_notifications.html`, `UILib/tabs.html`, and `UILib/tabs_panels.html`and confirm implementation will adapt references without copying demo pages wholesale
- [X] T004 [P] Inspect existing Chat Templates editor markup/scripts in `Portal/Views/Chats/_Editor.cshtml`, `Portal/Views/Chats/_EditorScripts.cshtml`, `Portal/wwwroot/js/chat-template-editor.js`, and `Portal/wwwroot/css/style.css`
- [X] T005 [P] Inspect existing system prompt catalog service/model/tests in `Portal/Services/Chats/SystemPromptTemplateCatalogService.cs`, `Portal/Models/Chats/ChatTemplateModels.cs`, `Portal/Data/ApplicationDbContext.cs`, and `Portal.Tests/Chats/FB059_SystemPromptTemplateCatalogTests.cs`
- [X] T006 [P] Inspect current Database project scope and unrelated local security files in `Database/Database.sqlproj`, `Database/dbo/Tables/SystemPromptTemplates.sql`, `Database/Security/RoleMemberships_1.sql`, and `Database/Security/test_1.sql`; do not stage unrelated `Database/Security/*` files for FB-060

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: Create a common DB/EF/service framework that all user stories need.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T007 [P] Add backend schema/model tests for `dbo.UserPromptTemplates`, filtered owner/name uniqueness, rowversion, soft delete and EF mapping in `Portal.Tests/Chats/FB060_UserPromptTemplateTests.cs`
- [X] T008 Create SQL table `dbo.UserPromptTemplates` with owner FK, non-blank constraints, rowversion, `DeletedUtc`, filtered unique owner/name index and owner list index in `Database/dbo/Tables/UserPromptTemplates.sql`
- [X] T009 Update Database project Build include for `dbo/Tables/UserPromptTemplates.sql` in `Database/Database.sqlproj`
- [X] T010 Add `UserPromptTemplate` EF entity with owner navigation and rowversion in `Portal/Models/Chats/ChatTemplateModels.cs`
- [X] T011 Add `DbSet<UserPromptTemplate>` and fluent configuration matching Database constraints/indexes in `Portal/Data/ApplicationDbContext.cs`
- [X] T012 Add user prompt template option/detail/request/result view models to `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T013 Create `IUserPromptTemplateService`, result records and initial owner-scoped list method in `Portal/Services/Chats/UserPromptTemplateService.cs`
- [X] T014 Register `UserPromptTemplateService` in dependency injection in `Portal/Program.cs`
- [X] T015 Inject `IUserPromptTemplateService`, add user template hydration for Create/Edit GET and invalid POST paths, and add authenticated `GET /Chats/UserTemplates` JSON list route in `Portal/Controllers/ChatsController.cs`
- [X] T016 Add safe fallback `EmptyUserPromptTemplateService` for controller tests and disabled-service scenarios in `Portal/Controllers/ChatsController.cs`
- [X] T017 [P] Add shared feature test helpers for seeding owner, plan quota and user prompt template schema in `Portal.UiTests/FB-060-system-user-templates.cs`

**Checkpoint**: Database/EF/service foundation exists and user stories can be implemented.

---

## Phase 3: User History 1 - Separate System and User Templates (Priority: P1)

**Purpose**: The user sees `System Templates` as a general system directory and a separate owner-scoped ZZXPH1Z list, including empty state.
**Independent verification**: Open create/edit screen and verify labels, empty states, existing system replacement confirmation and no new navigation.

### Tests / Verification for User History 1

- [X] T018 [P] [US1] Add backend tests for owner-scoped active non-deleted user template list and `GET /Chats/UserTemplates` JSON response, including inactive/deleted exclusion and cross-user isolation in `Portal.Tests/Chats/FB060_UserPromptTemplateTests.cs`
- [X] T019 [P] [US1] Add Playwright tests for `System Templates` label, `User Templates` empty/list states and unchanged system template Confirm/Cancel replacement flow in `Portal.UiTests/FB-060-system-user-templates.cs`
- [X] T020 [P] [US1] Add manual UI check notes for US1 desktop/mobile labels, empty state and system catalog behavior in `specs/FB-060-system-user-templates/quickstart.md`

### Implementation of user history 1

- [X] T021 [US1] Extend `ChatTemplateEditorViewModel` with hydrated user template options and load-failed state in `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T022 [US1] Rename current prompt selector label/placeholder to `System Templates`/`Select system template` and preserve encoded system option payload in `Portal/Views/Chats/_Editor.cshtml`
- [X] T023 [US1] Render `User Templates` single-select list, empty/unavailable state, and disabled action buttons below `System Templates` in `Portal/Views/Chats/_Editor.cshtml`
- [X] T024 [US1] Update editor initialization to distinguish system selector and user template list data attributes without changing existing system replacement semantics in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T025 [US1] Add scoped styling for user template list, empty state and action row in `Portal/wwwroot/css/style.css`
- [X] T026 [US1] Add safe Serilog events for user template list hydration success/failure with counts only in `Portal/Services/Chats/UserPromptTemplateService.cs` and `Portal/Controllers/ChatsController.cs`

**Checkpoint**: US1 is functional and independently verifiable with labels, user list visibility and existing system replacement flow.

---

## Phase 4: User Story 2 - Save the current System Prompt as a personal template (Priority: P1)

**Purpose**: The user saves the current editor value as an owner-scoped user prompt template through modal form.
**Independent verification**: edit prompt, save with valid unique name, see item in `User Templates`, reopen another create/edit page as same owner and see the same user template.

### Tests / Verification for User History 2

- [X] T027 [P] [US2] Add backend tests for create validation: required name, max name length, required body, duplicate active owner/name and cross-user duplicate allowance in `Portal.Tests/Chats/FB060_UserPromptTemplateTests.cs`
- [X] T028 [P] [US2] Add backend tests that create trims name/body, saves current editor body, returns refreshed owner list and does not log prompt body in `Portal.Tests/Chats/FB060_UserPromptTemplateTests.cs`
- [X] T029 [P] [US2] Add Playwright tests for `Save current prompt` modal open/cancel, empty name/body validation, successful save and list refresh in `Portal.UiTests/FB-060-system-user-templates.cs`

### Implementation of user history 2

- [X] T030 [US2] Implement `CreateAsync` validation, duplicate detection and safe result messages in `Portal/Services/Chats/UserPromptTemplateService.cs`
- [X] T031 [US2] Add authenticated antiforgery POST route for creating user prompt templates in `Portal/Controllers/ChatsController.cs`
- [X] T032 [US2] Render `Save current prompt` modal form with `Template name`, antiforgery token and validation container in `Portal/Views/Chats/_Editor.cshtml`
- [X] T033 [US2] Implement modal open/cancel/submit AJAX flow and current editor body capture in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T034 [US2] Implement user template list refresh after successful create and duplicate/error notification behavior in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T035 [US2] Add safe create success/failure logging without `SystemPrompt` or template body in `Portal/Services/Chats/UserPromptTemplateService.cs` and `Portal/Controllers/ChatsController.cs`

**Checkpoint**: US2 is functional and independently verifiable with save modal, validation and refreshed personal list.

---

## Phase 5: User Story 3 - Upload a personal template to System Prompt (Priority: P1)

**Purpose**: User selects personal template, confirms replacement and gets selected body in the `System Prompt` editor without saving chat template yet.
**Independent verification**: select user template, Cancel leaves prompt unchanged; Confirm fully replaces editor text; Save persists final current prompt text only.

### Tests / Verification for User History 3

- [X] T036 [P] [US3] Add backend tests for owner-scoped template detail/body load, stale missing template, deleted template and cross-user denial in `Portal.Tests/Chats/FB060_UserPromptTemplateTests.cs`
- [X] T037 [P] [US3] Add Playwright tests for no-selection load feedback, stale/missing template error, Cancel leaves prompt unchanged, Confirm replaces editor text, and unsafe user-template markdown remains sanitized/non-executable in preview after load in `Portal.UiTests/FB-060-system-user-templates.cs`
- [X] T038 [P] [US3] Add Playwright regression that loaded user template can be manually edited and saved as final `ChatTemplate.SystemPrompt` with no selected template id persistence in `Portal.UiTests/FB-060-system-user-templates.cs`

### Implementation of user history 3

- [X] T039 [US3] Implement `GetDetailAsync` owner-scoped active non-deleted body lookup in `Portal/Services/Chats/UserPromptTemplateService.cs`
- [X] T040 [US3] Add authenticated GET/JSON route for loading selected user template detail in `Portal/Controllers/ChatsController.cs`
- [X] T041 [US3] Implement `Load to system prompt` selection guard, fetch, shared confirmation dialog and editor replacement in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T042 [US3] Ensure load confirmation Cancel/close/Esc/backdrop leaves editor content and selection unchanged in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T043 [US3] Verify Create/Edit save paths still persist only final `model.SystemPrompt.Trim()` and no selected user template id in `Portal/Controllers/ChatsController.cs`
- [X] T044 [US3] Add safe load success/failure logging without prompt body in `Portal/Services/Chats/UserPromptTemplateService.cs` and `Portal/Controllers/ChatsController.cs`

**Checkpoint**: US3 is functional and independently verifiable with personal template load/replacement and final prompt persistence.

---

## Phase 6: User Story 4 - Delete Personal Template (Priority: P2)

**Purpose**: User soft-deletes selected personal template after confirmation; current prompt and saved chat templates are unchanged.
**Independent verification**: delete Cancel keeps item visible; Confirm sets `DeletedUtc`, item disappears, owner list excludes it and prompt text remains unchanged.

### Tests / Verification for User History 4

- [X] T045 [P] [US4] Add backend tests for soft delete setting `DeletedUtc`, owner-scoped delete, missing/deleted template handling and active owner/name reuse after delete in `Portal.Tests/Chats/FB060_UserPromptTemplateTests.cs`
- [X] T046 [P] [US4] Add Playwright tests for delete no-selection feedback, Cancel keeps item, Confirm removes item from list and preserves editor prompt in `Portal.UiTests/FB-060-system-user-templates.cs`

### Implementation of user history 4

- [X] T047 [US4] Implement `SoftDeleteAsync` with `DeletedUtc`, `UpdatedUtc`, rowversion/concurrency handling and refreshed owner list in `Portal/Services/Chats/UserPromptTemplateService.cs`
- [X] T048 [US4] Add authenticated antiforgery POST route for deleting selected user prompt template in `Portal/Controllers/ChatsController.cs`
- [X] T049 [US4] Implement delete selection guard, shared confirmation dialog with template name, AJAX delete and list refresh in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T050 [US4] Add safe delete success/failure logging without prompt body in `Portal/Services/Chats/UserPromptTemplateService.cs` and `Portal/Controllers/ChatsController.cs`
- [X] T051 [US4] Verify deleted templates are excluded from create duplicate checks and owner list queries in `Portal/Services/Chats/UserPromptTemplateService.cs`

**Checkpoint**: US4 is functional and independently verifiable with soft delete and unchanged prompt text.

---

## Phase 7: User Story 5 - Work with the new layout without losing prompt editing flow (Priority: P2)

**Purpose**: `Opening message`/`Completion message` move above templates/prompt block and `System Prompt` editor height becomes 400px without overlap or loss of existing validation.
**Independent verification**: desktop/mobile layout shows message row above templates/prompt block, editor height is 400px, bot opening message validation still works.

### Tests / Verification for User History 5

- [X] T052 [P] [US5] Add Playwright tests for `Opening message`/`Completion message` row above templates/prompt block, editor height 400px and desktop/mobile no horizontal overflow in `Portal.UiTests/FB-060-system-user-templates.cs`
- [X] T053 [P] [US5] Add Playwright test that bot initiator still requires `OpeningMessage` and validation failure preserves `SystemPrompt` editor content in `Portal.UiTests/FB-060-system-user-templates.cs`
- [X] T054 [P] [US5] Add manual UI smoke checklist for desktop/mobile/error/empty states and keyboard reachability in `specs/FB-060-system-user-templates/quickstart.md`

### Implementation of user history 5

- [X] T055 [US5] Move `Opening message` and `Completion message` row above the templates/prompt block in `Portal/Views/Chats/_Editor.cshtml`
- [X] T056 [US5] Increase `SystemPrompt` editor height from 300px to 400px in `Portal/Views/Chats/_Editor.cshtml` and `Portal/wwwroot/js/chat-template-editor.js`
- [X] T057 [US5] Adjust responsive spacing, button wrapping and list/editor column behavior for no-overlap desktop/mobile layout in `Portal/wwwroot/css/style.css`
- [X] T058 [US5] Verify existing `OpeningMessage` required-if-bot validation remains unchanged in `Portal/Models/Chats/ChatTemplateViewModels.cs`

**Checkpoint**: US5 is functional and independently verifiable with the new layout and 400px editor height.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, schema workflow, documentation and closeout.

- [X] T059 [P] Update `specs/FB-060-system-user-templates/quickstart.md` with actual backend, build, Database and UI test commands/results or blockers
- [X] T060 [P] Verify no new environment variables, integrations or secrets are required and no `.env.example` changes are needed in `Portal/.env.example`, `Util/.env.portal.example`, and repository root `.env.example` if present
- [X] T061 [P] Verify no EF migrations were added and Database project remains source of truth by checking `Database/Database.sqlproj` and repository migration folders
- [X] T062 [P] Verify `Database/Database.sqlproj` includes only application schema for FB-060 and does not include `Database/Security/RoleMemberships_1.sql`, `Database/Security/test_1.sql`, SQL users/logins or role memberships
- [X] T063 [P] Verify UI implementation adapts `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/table_basic.html`, `UILib/buttons.html`, `UILib/modal_window.html`, `UILib/sweetalert.html`, `UILib/notifications.html`, `UILib/toast_notifications.html`, `UILib/tabs.html`, and `UILib/tabs_panels.html` without adding UILib demo dependencies or frontend pipeline in `Portal/Views/Chats/_Editor.cshtml`, `Portal/wwwroot/js/chat-template-editor.js`, and `Portal/wwwroot/css/style.css`
- [X] T064 [P] Verify browser launch contract: `Portal.UiTests/FB-060-system-user-templates.cs` uses `Portal.UiTests/UiBrowserLauncher.cs` and contains no direct `playwright.Chromium.LaunchAsync(...)`
- [X] T065 [P] Run backend tests with `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB060|UserPromptTemplate"` and record results in `specs/FB-060-system-user-templates/quickstart.md`
- [X] T066 Run app build with `dotnet build Portal/Portal.csproj --no-restore` and record results in `specs/FB-060-system-user-templates/quickstart.md`
- [X] T067 Run Visual Studio MSBuild with SSDT for Database/full solution using `MSBuild.exe Portal.sln /restore:false`; explicitly do not use `dotnet build Portal.sln` as full-solution DB validation, and record results/blocker in `specs/FB-060-system-user-templates/quickstart.md`
- [X] T068 Verify Database schema compare/sync plan is additive, includes `dbo.UserPromptTemplates`, excludes SQL users/logins/role memberships, preserves existing `ChatTemplates.SystemPrompt` data and hides soft-deleted rows; record result in `specs/FB-060-system-user-templates/quickstart.md`
- [X] T069 Check Portal readiness at `http://localhost:64921/Chats`; if needed start compose with `docker compose -f Util/docker-compose.yml up --build -d`, and record whether compose was started in `specs/FB-060-system-user-templates/quickstart.md`
- [X] T070 Run UI tests with `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_060|Feature=FB060"` and record results in `specs/FB-060-system-user-templates/quickstart.md`
- [X] T071 If compose was started only for UI tests, stop it with `docker compose -f Util/docker-compose.yml down` and record cleanup in `specs/FB-060-system-user-templates/quickstart.md`
- [X] T072 Perform manual smoke scenario from `specs/FB-060-system-user-templates/quickstart.md`, including desktop/mobile overlap checks, keyboard access, empty states, validation errors, duplicate name, stale template, load/delete Cancel/Confirm and prompt preservation
- [X] T073 Verify observability and security: logs/TempData/notifications do not contain full `SystemPrompt`, system template body, user template `Body`, secrets or excessive PII; record result in `specs/FB-060-system-user-templates/quickstart.md`
- [X] T074 Verify navigation/layout/sidebar/topbar and existing Chat Template tabs remain unchanged in `Portal/Views/Shared/_Navigation.cshtml`, `Portal/Views/Shared/_TopNavbar.cshtml`, `Portal/Views/Chats/_EditorTabs.cshtml`, and `Portal/Views/Chats/_EditorScripts.cshtml`
- [X] T075 After all checks pass, update only `FB-060` from `[ ]` to `[x]` in `docs/Feature-Backlog.md`; if blocked, leave `[ ]` and document blocker in `specs/FB-060-system-user-templates/quickstart.md`

---

## Dependencies and implementation

- **Phase 1 Setup**: no dependencies.
- **Phase 2 Foundational**: depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundation; first visible increment separating system/user catalogs.
- **US2 (Phase 4)**: depends on Foundation and US1 user list surface.
- **US3 (Phase 5)**: depends on US2 because it loads saved personal templates.
- **US4 (Phase 6)**: depends on US2 because it deletes saved personal templates; can run after US2 and in parallel with US3 after shared service/list contracts exist.
- **US5 (Phase 7)**: depends on US1 editor surface; can run after US1 and in parallel with US2/US3/US4 if file coordination is managed.
- **Final Phase**: after selected user stories, with full closeout only after US1-US5.

## Dependency Graph

```text
Setup -> Foundation -> US1 -> US2 -> US3 -> Final
                            \-> US4 -> Final
                 \-> US5 ----------------^
```

## Parallel Execution Examples

### Setup / Foundation

```text
T003, T004, T005, T006 can run in parallel.
T007 can be authored while T008/T009 define the SQL project changes.
T010/T011 can run after T008 schema shape is agreed.
T017 can be prepared independently from production code once UI test seed strategy is clear.
```

### US1

```text
T018, T019 and T020 can run in parallel.
T021 and T022 can run before T023.
T025 can run in parallel with T024 if data hooks are coordinated.
```

### US2

```text
T027, T028 and T029 can run in parallel.
T030 and T031 can run in parallel with T032.
T033/T034 can proceed after T032 markup is available.
```

### US3

```text
T036, T037 and T038 can run in parallel.
T039 and T040 can run before T041.
T043 can be verified independently because runtime persistence should remain unchanged.
```

### US4 / US5

```text
T045 and T046 can run in parallel.
T047/T048 can run in parallel with T049 after service contract is stable.
T052, T053 and T054 can run in parallel; T055/T056/T057 are separate implementation files but need final visual QA together.
```

## Implementation strategy

### MVP first

1. Complete Setup and Foundation.
2. Deliver US1 so users can distinguish `System Templates` and `User Templates`.
3. Add US2 so users can save personal prompts.
4. Stop and verify US1+US2 independently.

### Incremental delivery

1. Add US3 load flow and verify replacement semantics.
2. Add US4 soft delete and verify prompt preservation.
3. Add US5 layout/editor height change and visual regression checks.
4. Run backend/UI/Database checks.
5. Update `docs/Feature-Backlog.md` only after successful verification.

## Independent Test Criteria

- **US1**: Create/Edit template pages show `System Templates`, `User Templates`, empty/list states and preserved system template replacement behavior without new navigation.
- **US2**: Current editor prompt can be saved with a unique name; validation errors preserve editor text; saved template appears for the same owner across Create/Edit.
- **US3**: Selected user template load requires confirmation; Cancel leaves prompt unchanged; Confirm fully replaces editor text; final saved prompt remains plain `ChatTemplate.SystemPrompt`.
- **US4**: Delete requires confirmation; Cancel keeps item; Confirm soft-deletes, hides item and preserves current/saved prompts.
- **US5**: `Opening message`/`Completion message` row appears above template/prompt block; editor height is 400px; desktop/mobile layout has no overlap or horizontal overflow.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add SQL Server users/logins/server principals/role memberships to `Database.sqlproj` or DACPAC/schema sync.
- Do not stage unrelated existing `Database/Security/*` files for FB-060.
- Do not add a new UI framework, icon pack, package manager, SPA or frontend build pipeline.
- Do not log full prompt text, system template body or user template body.
- Keep Chat Templates tabs/sidebar/topbar/breadcrumbs unchanged.
- Use shared Portal confirmation dialog and notification stack; do not use native `confirm`/`alert`.
- Backlog feature `FB-060` is complete only after successful checks and updating its row in `docs/Feature-Backlog.md` to `[x]` before final commit.
