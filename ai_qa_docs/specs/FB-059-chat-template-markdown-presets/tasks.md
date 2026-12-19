# Markdown editor and prompt templates for Chat Templates

**Input data**: Design documents from `/specs/FB-059-chat-template-markdown-presets/`  
**Preconditions**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/)

**Tests**: Backend tests are required for DB-backed prompt template catalog, EF/Database consistency, validation/hydration and loggingboundaries. Feature-specific Playwright UI tests in `Portal.UiTests/FB-059-chat-template-markdown-presets.cs` because UI behavior changes in Chat Templateseditor.  
**Observability**: Serilog/error-handling checks for catalog load/apply/save paths and explicit verification that prompt bodies/preset bodies are not logged.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: You can run in parallel if the files are different and there is no dependency.
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`).
- The description specifies the exact path to the file or explicitly states that the task does not change the files.

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Prepare a feature structure and check agreed limits without changing behavior.

- [X] T001 Check that `specs/FB-059-chat-template-markdown-presets/spec.md` fixes the agreed UI/navigation solution, global read-only catalog scope, UILib references and no unresolved clarification markers
- [X] T002 Constitution gates and Database/SSDT workflow in `specs/FB-059-chat-template-markdown-presets/plan.md`
- [X] T003 [P] Check `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/grid_options.html`, `UILib/buttons.html`, `UILib/modal_window.html`, `UILib/sweetalert.html`, `UILib/notifications.html`, `UILib/tabs.html`, `UILib/tabs_panels.html` and confirm the implementation will adapt references without copying demo pages
- [X] T004 [P] Inspect existing Chat Templates editor markup/scripts in `Portal/Views/Chats/_Editor.cshtml`, `Portal/Views/Chats/_EditorScripts.cshtml`, `Portal/Views/Chats/Create.cshtml`, and `Portal/Views/Chats/Edit.cshtml`
- [X] T005 [P] Inspect existing chat template model/controller/database mappings in `Portal/Models/Chats/ChatTemplateModels.cs`, `Portal/Models/Chats/ChatTemplateViewModels.cs`, `Portal/Data/ApplicationDbContext.cs`, `Portal/Controllers/ChatsController.cs`, and `Database/dbo/Tables/ChatTemplates.sql`
- [X] T006 [P] Inspect existing Playwright feature test patterns and `UiBrowserLauncher` usage in `Portal.UiTests/FB-058-calendar-public-ics.cs` and `Portal.UiTests/UiBrowserLauncher.cs`

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: Create a common DB/EF/service/static-asset framework that all user stories need.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T007 Create SQL table `dbo.SystemPromptTemplates` with constraints, active ordered index and rowversion in `Database/dbo/Tables/SystemPromptTemplates.sql`
- [X] T008 Update Database project build includes for `SystemPromptTemplates.sql` and seed script in `Database/Database.sqlproj`
- [X] T009 Create idempotent baseline seed for global read-only prompt presets, including `Leasing - Schedule viewing`, in `Database/Scripts/SeedSystemPromptTemplates.sql`
- [X] T010 Update post-deployment seed chain to include prompt template seed in `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T011 Add `SystemPromptTemplate` EF entity with no owner/user relationship in `Portal/Models/Chats/ChatTemplateModels.cs`
- [X] T012 Add `DbSet<SystemPromptTemplate>` and fluent configuration matching Database constraints/indexes in `Portal/Data/ApplicationDbContext.cs`
- [X] T013 Add prompt template option/catalog view models to `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T014 Create read-only catalog result/service abstraction and implementation in `Portal/Services/Chats/SystemPromptTemplateCatalogService.cs`
- [X] T015 Register `SystemPromptTemplateCatalogService` in dependency injection in `Portal/Program.cs`
- [X] T016 Copy Bootstrap-Markdown local assets from UILib into `Portal/wwwroot/lib/bootstrap-markdown/bootstrap-markdown.js`, `Portal/wwwroot/lib/bootstrap-markdown/markdown.js`, and `Portal/wwwroot/lib/bootstrap-markdown/bootstrap-markdown.min.css`
- [X] T017 Add baseline backend test file for schema/model/catalog safety in `Portal.Tests/Chats/FB059_SystemPromptTemplateCatalogTests.cs`

**Checkpoint**: Database/EF/catalog/static editor foundation exists and user stories can be implemented.

---

## Phase 3: User Story 1 - Edit Template settings in compact Markdown UI (Priority: P1)

**Purpose**: Compact layout and Markdown View/Edit editor for `System Prompt`, with limited toolbar and preserved existing fields.  
**Independent verification**: open create/edit template settings and verify desktop/mobile layout, default View mode, 300px height, `View/Edit` label, hidden/disabled link/image/code/quote insert actions, and normal prompt editing.

### Tests / Verification for User History 1

- [X] T018 [P] [US1] Add Playwright test coverage for desktop layout, mobile stack, editor height and `View/Edit` label in `Portal.UiTests/FB-059-chat-template-markdown-presets.cs`
- [X] T019 [P] [US1] Add Playwright assertions that link/image/code/quote toolbar actions and shortcuts are absent/unusable in `Portal.UiTests/FB-059-chat-template-markdown-presets.cs`
- [X] T020 [P] [US1] Add Playwright security test that View mode sanitizes or contains unsafe Markdown payloads with scripts, event handlers, unsafe links and active embeds in `Portal.UiTests/FB-059-chat-template-markdown-presets.cs`
- [X] T021 [P] [US1] Add manual UI smoke checklist for US1 layout, unsafe Markdown preview and UILib conformance to `specs/FB-059-chat-template-markdown-presets/quickstart.md`

### Implementation of user history 1

- [X] T022 [US1] Add page-specific Bootstrap-Markdown stylesheet section to `Portal/Views/Chats/Create.cshtml`
- [X] T023 [US1] Add page-specific Bootstrap-Markdown stylesheet section to `Portal/Views/Chats/Edit.cshtml`
- [X] T024 [US1] Update first row and message row Bootstrap grid layout in `Portal/Views/Chats/_Editor.cshtml`
- [X] T025 [US1] Replace plain `SystemPrompt` textarea markup with Markdown editor-compatible markup and stable test hooks in `Portal/Views/Chats/_Editor.cshtml`
- [X] T026 [US1] Create feature-specific editor wrapper for Bootstrap-Markdown initialization in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T027 [US1] Initialize default View mode, 300px height, Font Awesome icons and `View/Edit` text/title in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T028 [US1] Hide/disable `cmdUrl`, `cmdImage`, `cmdCode`, `cmdQuote` and their shortcut paths in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T029 [US1] Implement sanitized/contained Markdown preview rendering for scripts, event handlers, unsafe links and active embeds in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T030 [US1] Load Bootstrap-Markdown scripts and `chat-template-editor.js` only for Chat Template editor pages via `Portal/Views/Chats/_EditorScripts.cshtml`
- [X] T031 [US1] Add any reusable editor layout polish without global theme regression in `Portal/wwwroot/css/style.css`

**Checkpoint**: US1 is functional and independently verifiable without prompt preset replacement.

---

## Phase 4: User History 2 - Apply the prompt template preset as a starting sample (Priority: P1)

**Purpose**: The user selects global DB-backed preset, confirms replacement, and gets the preset Markdown body in the editor while retaining free manual editing.  
**Independent verification**: active catalog row appears in dropdown; Cancel keeps current prompt; Confirm fully replaces editor text; empty/error catalog states do not block manual editing.

### Tests / Verification for User History 2

- [X] T032 [P] [US2] Add backend tests for active catalog lookup, deterministic ordering, inactive exclusion and empty catalog behavior in `Portal.Tests/Chats/FB059_SystemPromptTemplateCatalogTests.cs`
- [X] T033 [P] [US2] Add backend tests for catalog load failure logging redaction without preset body in `Portal.Tests/Chats/FB059_SystemPromptTemplateCatalogTests.cs`
- [X] T034 [P] [US2] Add Playwright tests for prompt preset dropdown visibility and `Leasing - Schedule viewing` option in `Portal.UiTests/FB-059-chat-template-markdown-presets.cs`
- [X] T035 [P] [US2] Add Playwright tests for confirmation Cancel/Confirm prompt replacement semantics in `Portal.UiTests/FB-059-chat-template-markdown-presets.cs`

### Implementation of user history 2

- [X] T036 [US2] Hydrate active prompt template options for Create GET and invalid Create POST in `Portal/Controllers/ChatsController.cs`
- [X] T037 [US2] Hydrate active prompt template options for Edit GET and invalid Edit POST in `Portal/Controllers/ChatsController.cs`
- [X] T038 [US2] Render prompt template selector left of the Markdown editor with empty/error states in `Portal/Views/Chats/_Editor.cshtml`
- [X] T039 [US2] Render preset option data as safe encoded JSON/payload for client-side replacement in `Portal/Views/Chats/_Editor.cshtml`
- [X] T040 [US2] Implement prompt template selection and `window.Portal.confirm` replacement flow in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T041 [US2] Ensure Cancel/close/Esc/backdrop leaves editor text unchanged and selector returns to safe state in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T042 [US2] Add recoverable notification/warning behavior for missing or failed catalog state in `Portal/Views/Chats/_Editor.cshtml` and `Portal/wwwroot/js/chat-template-editor.js`
- [X] T043 [US2] Add safe Serilog events for catalog load success/failure and replacement metadata without prompt body in `Portal/Services/Chats/SystemPromptTemplateCatalogService.cs` and `Portal/Controllers/ChatsController.cs`

**Checkpoint**: US2 is functional and independently verifiable with preset selection/replacement.

---

## Phase 5: User Story 3 - Save the final prompt without changing the runtime contract (Priority: P2)

**Purpose**: final edited prompt is saved as `ChatTemplate.SystemPrompt`; selected preset id is not persisted or required by runtime.  
**Independent verification**: apply preset, edit text, save, reopen and verify final edited prompt persists; validation failure keeps prompt; runtime prompt builder still reads saved `SystemPrompt`.

### Tests / Verification for User History 3

- [X] T044 [P] [US3] Add backend tests that Create/Edit save only final `SystemPrompt` text and do not require/persist selected preset id in `Portal.Tests/Chats/FB059_SystemPromptTemplateCatalogTests.cs`
- [X] T045 [P] [US3] Add backend tests that bot initiator still requires `OpeningMessage` and invalid POST rehydrates prompt template catalog in `Portal.Tests/Chats/FB059_SystemPromptTemplateCatalogTests.cs`
- [X] T046 [P] [US3] Add backend regression tests that owner-scoped Create/Edit authorization remains enforced for template settings save paths in `Portal.Tests/Chats/FB059_SystemPromptTemplateCatalogTests.cs`
- [X] T047 [P] [US3] Add Playwright test for apply preset, manual edit, save, reopen and final prompt persistence in `Portal.UiTests/FB-059-chat-template-markdown-presets.cs`
- [X] T048 [P] [US3] Add Playwright test that validation failure preserves current editor prompt text in `Portal.UiTests/FB-059-chat-template-markdown-presets.cs`

### Implementation of user history 3

- [X] T049 [US3] Ensure `ChatTemplateEditorViewModel` excludes required selected preset persistence and keeps current posted prompt on validation errors in `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T050 [US3] Verify Create and Edit POST paths save only `model.SystemPrompt.Trim()` as the final prompt in `Portal/Controllers/ChatsController.cs`
- [X] T051 [US3] Ensure editor replacement updates underlying textarea before POST submit in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T052 [US3] Verify runtime prompt construction remains based on saved `ChatTemplate.SystemPrompt` without preset dependency in `Portal/Services/ChatAi/ChatPromptBuilder.cs` and `Portal/Services/ChatAi/ChatRuntimePromptContractBuilder.cs`

**Checkpoint**: US3 is functional and independently verifies save/runtime contract.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, schema workflow, documentation and closeout.

- [X] T053 [P] Verify no new environment variables or secrets are required and no `.env.example` changes are needed in `Portal/.env.example` and `Util/.env.portal.example`
- [X] T054 [P] Verify no EF migrations were added and Database project remains source of truth by checking `Database/Database.sqlproj` and repository migration folders
- [X] T055 [P] Verify UI implementation preserves `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/grid_options.html`, `UILib/buttons.html`, `UILib/modal_window.html`, `UILib/sweetalert.html`, `UILib/notifications.html`, `UILib/tabs.html`, and `UILib/tabs_panels.html` references without copying demo dependencies into Portal
- [X] T056 [P] Verify browser launch contract: `Portal.UiTests/FB-059-chat-template-markdown-presets.cs` uses `Portal.UiTests/UiBrowserLauncher.cs` and contains no direct `playwright.Chromium.LaunchAsync(...)`
- [X] T057 [P] Run backend tests with `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB059|SystemPromptTemplate|PromptTemplateCatalog"` and record results in `specs/FB-059-chat-template-markdown-presets/quickstart.md`
- [X] T058 Run app build with `dotnet build Portal/Portal.csproj --no-restore` and record results in `specs/FB-059-chat-template-markdown-presets/quickstart.md`
- [X] T059 Run Visual Studio MSBuild with SSDT for Database/full solution using `MSBuild.exe Portal.sln /restore:false` and record results or blocker in `specs/FB-059-chat-template-markdown-presets/quickstart.md`
- [X] T060 Verify Database schema compare/sync plan is additive, includes `dbo.SystemPromptTemplates`, excludes SQL users/logins/role memberships and preserves existing `ChatTemplates.SystemPrompt` data; record result in `specs/FB-059-chat-template-markdown-presets/quickstart.md`
- [X] T061 Check Portal readiness at `http://localhost:64921/Chats`; if needed start compose with `docker compose -f Util/docker-compose.yml up --build -d`, and record whether compose was started in `specs/FB-059-chat-template-markdown-presets/quickstart.md`
- [X] T062 Run UI tests with `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB059"` and record results in `specs/FB-059-chat-template-markdown-presets/quickstart.md`
- [X] T063 If compose was started only for UI tests, stop it with `docker compose -f Util/docker-compose.yml down` and record cleanup in `specs/FB-059-chat-template-markdown-presets/quickstart.md`
- [X] T064 Perform manual smoke scenario from `specs/FB-059-chat-template-markdown-presets/quickstart.md`, including desktop/mobile overlap checks, keyboard access, unsafe Markdown preview, empty catalog and validation error states
- [X] T065 Verify observability and security: logs/TempData/notifications do not contain full `SystemPrompt`, full preset `Body`, secrets or excessive PII; record result in `specs/FB-059-chat-template-markdown-presets/quickstart.md`
- [X] T066 After all checks pass, update only `FB-059` from `[ ]` to `[x]` in `docs/Feature-Backlog.md`; if blocked, leave `[ ]` and document blocker in `specs/FB-059-chat-template-markdown-presets/quickstart.md`

---

## Dependencies and implementation

- **Phase 1 Setup**: no dependencies.
- **Phase 2 Foundational**: depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundation; can be delivered as the first visible UI increment without preset replacement.
- **US2 (Phase 4)**: depends on Foundation and benefits from US1 editor wrapper/markup.
- **US3 (Phase 5)**: depends on US1 and US2 because it verifies final save behavior after preset application.
- **Final Phase**: after selected user stories, with full closeout only after US1+US2+US3.

## Dependency Graph

```text
Setup -> Foundation -> US1 -> US2 -> US3 -> Final
                    \-------> US2
```

US2 requires the catalog foundation and the editor surface from US1 for full UI validation. Backend catalog work can be tested before US1 UI is complete.

## Parallel Execution Examples

### Setup / Foundation

```text
T003, T004, T005, T006 can run in parallel.
T007/T008/T009/T010 can run in parallel with T011/T012/T013 after paths are agreed.
T014/T015 can run after T013; T016 can run independently.
```

### US1

```text
T018, T019, T020, T021 can be authored in parallel with T022/T023.
T024/T025 can run together with T026/T027/T028/T029 once markup hooks are agreed.
```

### US2

```text
T032 and T033 can run while T034/T035 are drafted.
T036/T037 can run in parallel with T038/T039 once view model fields exist.
T040/T041 can run after T039 and independently from T043.
```

### US3

```text
T044, T045 and T046 can run in parallel with T047/T048.
T049/T050 can run before T051; T052 can be reviewed independently because runtime should remain unchanged.
```

## Implementation strategy

### MVP first

1. Complete Setup and Foundation.
2. Deliver US1: compact layout and Markdown editor.
3. Stop and verify US1 independently with UI tests/manual checks.

### Incremental delivery

1. Add US2 prompt preset catalog replacement and verify independently.
2. Add US3 persistence/runtime-contract verification.
3. Run backend/UI/Database checks.
4. Update `docs/Feature-Backlog.md` only after successful verification.

## Independent Test Criteria

- **US1**: Create/Edit template pages show requested layout, default View mode Markdown editor, 300px height, `View/Edit` label, sanitized/contained preview and no link/image/code/quote insertion UI or shortcuts.
- **US2**: Active DB preset appears in dropdown; Cancel leaves current prompt unchanged; Confirm fully replaces prompt body; empty/error catalog states do not block editing.
- **US3**: After applying and editing a preset, Save persists final current prompt text only; reopening shows final text; runtime continues to use saved `ChatTemplate.SystemPrompt`.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add SQL Server users/logins/server principals/role memberships to `Database.sqlproj` or DACPAC/schema sync.
- Do not add a new UI framework, icon pack, package manager, SPA or frontend build pipeline.
- Do not add per-user custom presets, tenant-specific visibility or preset management UI in FB-059.
- Do not log full prompt text or preset body.
- Keep Chat Templates tabs/sidebar/topbar/breadcrumbs unchanged.
