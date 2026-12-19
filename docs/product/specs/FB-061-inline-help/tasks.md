# Tasks: FB-061 Inline help tips for Portal elements

> **DEPRECATED/superseded**: The tasks below are performed for a historical DB-backed implementation and are not template for new tasks.
> New inline help tasks should follow `specs/inline-help.md` and resource-backed contract from `FB-063`.

**Input data**: Design documents from `specs/FB-061-inline-help/`
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`

**Tests**: The feature adds DB-backed data access, validation/filtering, logging/error handling and new UI functionality. Backend tests go to `Portal.Tests`, Playwright UI tests go to `Portal.UiTests/FB-061-inline-help.cs` via `Portal.UiTests/UiBrowserLauncher.cs`.

**Organization**: The tasks are grouped by user story. Phase 2 creates a common DB/EF/service framework so that all user stories use a DB-backed help catalog rather than a hardcoded UI text.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story (`US1`, `US2`, `US3`) for story phase tasks only
- Each task description specifies the exact path to the file or explicitly states that the task does not change files.

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Confirm input decisions and prepare implementation without changing behavior.

- [X] T001 Check the agreed UI/navigation solution and references `UILib/buttons.html`, `UILib/notifications.html`, `UILib/form_basic.html`, `UILib/tabs.html`, `UILib/tabs_panels.html` in `specs/FB-061-inline-help/spec.md`
- [X] T002 Check constitution gates, Database/SSDT rules, UI test requirements and backlog closeout in `specs/FB-061-inline-help/plan.md`
- [X] T003 [P] Check data model fields, constraints and seed values for `InlineHelpItem` in `specs/FB-061-inline-help/data-model.md`
- [X] T004 Verify UI and internal service contracts in `specs/FB-061-inline-help/contracts/inline-help-ui.md` and `specs/FB-061-inline-help/contracts/inline-help-catalog-routes.md`
- [X] T005 View the existing Chat Template editor Title markup before editing in `Portal/Views/Chats/_Editor.cshtml`
- [X] T006 View existing catalog service patterns before implementation in `Portal/Services/Chats/SystemPromptTemplateCatalogService.cs` and `Portal/Services/Chats/UserPromptTemplateService.cs`
- [X] T007 View existing Database seed pattern before implementation in `Database/Scripts/SeedSystemPromptTemplates.sql` and `Database/dbo/PostDeployment/SeedSettings.sql`

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: DB-backed inline help catalog and runtime loading foundation.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T008 Create an inline help catalog with constraints/indexes/rowversion in `Database/dbo/Tables/InlineHelpItems.sql`
- [X] T009 Add `Database/dbo/Tables/InlineHelpItems.sql` as Build Include to `Database/Database.sqlproj` without SQL users/logins/role memberships
- [X] T010 Create MERGE/upsert seed for `ChatTemplate.Title` with exact requested help text in `Database/Scripts/SeedInlineHelpItems.sql`
- [X] T011 Connect `Database/Scripts/SeedInlineHelpItems.sql` from post-deploy seed flow to `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T012 Create EF Core entity and DTO/result models for inline help catalog in ZZXPH0Z
- [X] T013 Add `DbSet<InlineHelpItem>` and EF Core configuration matching Database table/indexes/rowversion to `Portal/Data/ApplicationDbContext.cs`
- [X] T014 Create `IInlineHelpCatalogService` and `InlineHelpCatalogService` with active/non-deleted filtering, ordering, fail-closed result and safe Serilog logging in `Portal/Services/InlineHelp/InlineHelpCatalogService.cs`
- [X] T015 Register inline help catalog service in DI in `Portal/Program.cs`
- [X] T016 Add inline help collection/dictionary and lookup helper to chat template editor view model in `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T017 Add backend tests for active filtering, inactive/missing hide, blank text rejection, ordering and fail-closed behavior in `Portal.Tests/InlineHelp/FB061_InlineHelpCatalogServiceTests.cs`
- [X] T018 Add backend tests for EF model metadata/max lengths/index assumptions/plain-text DTO contract to `Portal.Tests/InlineHelp/FB061_InlineHelpModelTests.cs`
- [X] T019 Check that foundation does not add `.env.example` variables, external integrations, SQL security bindings, EFmigrations, ChatWebApp changes or public help API endpoint and inline help service is used only from existingauthorized MVC page flows; task does not change files

**Checkpoint**: Database, EF model, service, DI and backend contract tests are ready; user stories can use DB-backed help data.

---

## Phase 3: User Story 1 - See the available inline hint next to the field (Priority: P1)

**Purpose**: The user sees the compact primary circular question help button next to `Title` in the Chat Template editor without layout overlap.

**Independent verification**: open `/Chats/Create` and `/Chats/Edit/{id}`, find `Title`, check for small primary circular question button and no overlap on desktop/mobile.

### Tests / Verification for User History 1

- [X] T020 [US1] Add Playwright test for Title help button visibility, primary/circle classes, accessible name and create/edit coverage in `Portal.UiTests/FB-061-inline-help.cs`
- [X] T021 [US1] Add Playwright desktop/mobile layout assertions for Title label/input/help button no overlap and no horizontal overflow in `Portal.UiTests/FB-061-inline-help.cs`
- [X] T022 [US1] Add manual verification notes for desktop/mobile/error catalog-unavailable layout to ZZXPH0Z

### Implementation of user history 1

- [X] T023 [US1] Hydrate `Chats.Template` inline help items for create/edit Chat Template models in `Portal/Controllers/ChatsController.cs`
- [X] T024 [P] [US1] Create shared inline help button partial using Font Awesome question icon and encoded plain-text attributes in `Portal/Views/Shared/_InlineHelpButton.cshtml`
- [X] T025 Render the `ChatTemplate.Title` inline help button next to the Title label/control
- [X] T026 Add `.inline-help-button` CSS at 70% of `.btn-circle` dimensions with stable circular sizing in `Portal/wwwroot/css/style.css`
- [X] T027 [US1] Ensure missing/unavailable inline help data hide the button without affecting Title validation markup in `Portal/Views/Chats/_Editor.cshtml`

**Checkpoint**: US1 independently shows the DB-backed help affordance beside `Title` without disturbing the form layout.

---

## Phase 4: User Story 2 - Open the tap prompt (Priority: P1)

**Purpose**: Keyboard-activates help button and reads the exact DB text in a top info-styled popover without changing form values.

**Independent verification**: click/activate button from `Title`, check placement/style/text, close popover and verify form values and selected tab are unchanged.

### Tests / Verification for User History 2

- [X] T028 [US2] Add Playwright test for click opening top info-styled popover with exact `ChatTemplate.Title` text in `Portal.UiTests/FB-061-inline-help.cs`
- [X] T029 [US2] Add Playwright test for Enter/Space activation, repeated click/outside dismissal and no duplicate popovers in `Portal.UiTests/FB-061-inline-help.cs`
- [X] T030 [US2] Add Playwright test confirming Title value, validation state and selected tab remain unchanged after open/close cycles in `Portal.UiTests/FB-061-inline-help.cs`

### Implementation of user history 2

- [X] T031 [US2] Initialize Bootstrap popovers for `.inline-help-button` using encoded plain-text content and top placement in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T032 [US2] Apply alert-info-equivalent popover body styling and bound text wrapping in `Portal/wwwroot/css/style.css`
- [X] T033 Add one-open-popover behavior and safe client-side initialization failure handling in ZZXPH0Z
- [X] T034 Verify Razor output does not render DB `HelpText` as HTML or Markdown by using encoded text/content attributes in `Portal/Views/Shared/_InlineHelpButton.cshtml`

**Checkpoint**: US2 independently opens, reads and closes the popover while preserving current Chat Template form state.

---

## Phase 5: User Story 3 - Get clues from the database (Priority: P1)

**Purpose**: Portal displays help only from active DB-backed catalog items with target element metadata, and inactive/missing items do not render.

**Independent verification**: seed row for `ChatTemplate.Title` produces button/text; inactive/missing item hides the button; changing DB text changes popover text after page reload without code copy changes.

### Tests / Verification for User History 3

- [X] T035 [P] [US3] Add backend test confirming `ChatTemplate.Title` seed metadata and exact text contract in `Portal.Tests/InlineHelp/FB061_InlineHelpSeedTests.cs`
- [X] T036 [US3] Add Playwright test using seed/test DB state for inactive or missing `ChatTemplate.Title` item hiding the button in `Portal.UiTests/FB-061-inline-help.cs`
- [X] T037 [P] [US3] Add backend test confirming logs use stable identifiers/counts and do not include full arbitrary `HelpText` in `Portal.Tests/InlineHelp/FB061_InlineHelpLoggingTests.cs`

### Implementation of user history 3

- [X] T038 [US3] Ensure `InlineHelpCatalogService` returns only active non-deleted items for requested `PageKey` and ignores blank text in `Portal/Services/InlineHelp/InlineHelpCatalogService.cs`
- [X] T039 [US3] Ensure `ChatsController` maps only `Chats.Template` help items to matching `ChatTemplate.Title` view model entries in `Portal/Controllers/ChatsController.cs`
- [X] T040 [ZUS3] Ensure seed row uses `HelpKey=ChatTemplate.Title`, `PageKey=Chats.Template`, `SectionKey=TemplateSettings`, `ElementKey=Title`, `Placement=top`, `IsActive=1` in `Database/Scripts/SeedInlineHelpItems.sql`
- [X] T041 [US3] Add schema sync verification SQL for `dbo.InlineHelpItems` seed row to quickstart checks in `specs/FB-061-inline-help/quickstart.md`

**Checkpoint**: US3 independently proves inline help content and element metadata come from the DB-backed catalog.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: UI conformance, Database validation and backlog closeout.

- [X] T042 [P] Check no direct `playwright.Chromium.LaunchAsync(...)` calls outside `Portal.UiTests/UiBrowserLauncher.cs` in `Portal.UiTests/FB-061-inline-help.cs`
- [X] T043 [P] Check no hardcoded requested help text in Razor/JS production files except DB seed in `Portal/Views/Chats/_Editor.cshtml`, `Portal/Views/Shared/_InlineHelpButton.cshtml` and `Portal/wwwroot/js/chat-template-editor.js`
- [X] T044 [P] secrets/connection strings/tokens and unnecessary PII in new inline help code/logging in `Portal/Services/InlineHelp/InlineHelpCatalogService.cs`
- [X] T045 [P] Check conformance with `docs/Portal-UI-Conventions.md` and UILib references `UILib/buttons.html`, `UILib/notifications.html`, `UILib/form_basic.html`, `UILib/tabs.html`, `UILib/tabs_panels.html`; the task does not change files
- [X] T046 Execute app-only build `dotnet build Portal/Portal.csproj --no-restore`; task does not change files
- [X] T047 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB061"|Category=FB061"; the task does not change files
- [X] T048 Visual Studio MSBuild/SSDT check for DB/full solution `MSBuild.exe Portal.sln /restore:false`; explicit reason not to run `dotnet build Portal.sln`: repo contain `Database.sqlproj`; task does not change files
- [X] T049 Check readiness `GET http://localhost:64921/Chats`; if unavailable, start `docker compose -f Util/docker-compose.yml up --build -d` and wait for `/Chats`; task does not change files
- [X] T050 Perform UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB061"|Feature=FB061" and stop compose if it was started only for tests
- [X] T051 Check Database schema compare/sync plan for additive `dbo.InlineHelpItems`, seed row, no unexpected data loss and no environment-specific SQL users/logins/role memberships.
- [X] T052 Check manual UI smoke for `/Chats/Create` and `/Chats/Edit/{id}` desktop/mobile, keyboard access, no overlap, unavailable catalogbehavior, successful create/edit/save flow when inline help catalog is unavailable and literal rendering of HTML-like helptext; the task does not change files
- [X] T053 Update `specs/FB-061-inline-help/quickstart.md` with actual commands/test results or blockers
- [X] T054 After successful implementation and verification, update exactly item `FB-061` from `[ ]` to `[x]` in `docs/Feature-Backlog.md`; if blocked, keep `[ ]` and document blocker in final report

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: depends on Phase 1 and blocks all user stories.
- **US1**: Depends on Phase 2; provides visible help affordance.
- **US2*: depends on US1 button markup; popover behavior can be developed after the partial/CSS exists.
- **US3*: depends on Phase 2 and can be verified alongside ZZXPH1ZZ/ZZXPH2ZZ; final acceptance requires US3 because hardcoded help text is not allowed.
- **Final Phase**: after selected user stories and all cross-cutting implementation tasks.

## Parallel Execution Examples

### US1

- T020 and T021 can be drafted while T024 and T026 are implemented.
- T024 and T026 touch different files and can run in parallel.

### US2

- T028, T029 and T030 can be drafted in parallel in the same UI test file by one owner, or split carefully by test method.
- T031 and T032 touch different static assets and can run in parallel after US1 markup exists.

### US3

- T035 and T037 can be implemented in parallel with T036 because backend tests and UI tests touch different projects.
- T038 and T040 touch service and seed script independently after foundational files exist.

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete US1.
4. Complete minimum US3 verification for DB-backed seed/source.
5. `Title` shows the small DB-backed help button on create/edit.

### Incremental delivery

1. Build DB/EF/service foundation.
2. Add visible button for `Title` and verify layout.
3. Add popover behavior and verify click/keyboard/close behavior.
4. Complete DB-backed active/inactive/missing behavior and logging tests.
5. Run final build, backend tests, UI tests, SSDT/schema checks and backlog closeout.

## Notes

- Do not add EF migrations or code first schema workflow.
- Do not add SQL Server users/logins/server principals/role memberships to `Database.sqlproj`, DACPAC or schema sync.
- Do not add a new UI framework, icon pack or frontend build pipeline.
- Do not change ChatWebApp UI or AI runtime prompt contract.
- Help text must render as plain text only; HTML/Markdown-like content is displayed literally.
- `dotnet build Portal.sln` is not a valid full-solution test for this feature because of `Database.sqlproj`; use Visual Studio MSBuild with SSDT for solution/DB validation.
