# Objectives: Migration inline help in localized resources

**Input data**: Design documents from `specs/FB-063-inline-help-resources/`
**Preconditions**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [quickstart.md](quickstart.md), [contracts/](contracts/)

**Tests**: Backend tests required in `Portal.Tests` for resource contract/missing fallback and Playwright UI tests in `Portal.UiTests/FB-063-inline-help-resources.cs` forCreate/Edit Template. Older DB-backed tests should be removed or replaced because they check for cancelled storagecontract.

**Organization**: tasks are grouped by user stories: US1 retains visible parity, US2 closes missing-resource/no-key-leak behavior, US3 removes legacy DB-backed layer.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: `US1`, `US2`, `US3`; setup/foundation/final phases do not have a story label
- Each task contains an exact path to the file or explicitly indicates "no file changes".

## Phase 1: Setup (General Training)

**Appointment**: Confirm scope, references, and current integration points before changing behavior.

- [X] T001 Verify that the current branch `FB-063-inline-help-resources`, `.specify/feature.json` and `AGENTS.md` indicate `specs/FB-063-inline-help-resources/plan.md`; no file changes
- [X] T002 Check the agreed UI/navigation solution and UILib references in `specs/FB-063-inline-help-resources/spec.md` and `specs/FB-063-inline-help-resources/plan.md`
- [X] T003 [P] Check five original help texts before transferring from `Database/Scripts/SeedInlineHelpItems.sql` to `Portal/Resources/InlineHelpResources.resx`
- [X] T004 [P] Scan current DB-backed references via `rg` on `Portal/`, `Database/`, `Portal.Tests/`, `Portal.UiTests/` and verify the result with `specs/FB-063-inline-help-resources/contracts/database-removal.md`; no file changes

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: add a common resource/localization framework without which ZZXPH0ZZ/ZZXPH1ZZ cannot be implemented.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T005 Add ASP.NET Core localization registration with `ResourcesPath = "Resources"` to `Portal/Program.cs`
- [X] T006 [P] Create a marker class `Portal.InlineHelpResources` in `Portal/InlineHelpResources.cs`
- [X] T007 [P] Create a default resource file with five entries `<HelpKey>.HelpText` in `Portal/Resources/InlineHelpResources.resx`
- [X] T008 [P] Add UI-only inline help definition/constants for `HelpKey`, `ElementLabel`, `Placement` in `Portal/Models/InlineHelp/InlineHelpModels.cs`
- [X] T009 Check that foundational changes do not add new connections, secrets or env vars; `git diff -- .env.example` should be empty, without changing files

**Checkpoint: localization foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - See the Same Tips After Migration (Priority: P1)

**Purpose**: A user on `Chat Templates -> Create/Edit -> Template` sees the same five inline help buttons and popover texts from resources without preparing rows in `dbo.InlineHelpItems`.

**Independent verification**: Open create page and edit page for saved chat template, check five buttons, exact popover texts, click/keyboard behavior, no form value mutation and layout overlap.

### Tests / Verification for User History 1

- [X] T010 [P] [US1] Add backend resource presence tests for five canonical keys and exact default English texts in `Portal.Tests/InlineHelp/FB063_InlineHelpResourceTests.cs`
- [X] T011 [P] [US1] Add Playwright UI tests for Create/Edit five buttons, exact popover texts, click/keyboard activation, Escape/outside-close, form value preservation and desktop/mobile no-overlap in `Portal.UiTests/FB-063-inline-help-resources.cs`
- [X] T012 [ZUS1] Add Create/Edit save validation regression to `Portal.UiTests/FB-063-inline-help-resources.cs` and check that the tests use `UiBrowserLauncher.LaunchAsync` and do not create/seed `dbo.InlineHelpItems`.

### Implementation of user history 1

- [X] T013 [US1] Adapt `Portal/Views/Shared/_InlineHelpButton.cshtml` for resource-backed rendering via `IStringLocalizer<InlineHelpResources>` and UI-only inline help definition
- [X] T014 [US1] Replace `Model.GetInlineHelp(...)` with five resource-backed inline help definitions in `Portal/Views/Chats/_Editor.cshtml`
- [X] T015 [US1] Inline help hydration calls and `_inlineHelpCatalogService` dependency from `Portal/Controllers/ChatsController.cs`
- [X] T016 [US1] Remove `InlineHelpItems`, `InlineHelpCatalogLoadFailed` and `GetInlineHelp` from `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T017 [US1] Check that existing popover behavior with `html: false`, one-open-popover and Escape/outside-close is stored in `Portal/wwwroot/js/chat-template-editor.js`
- [X] T018 [US1] Check that existing `.inline-help-label-row`, `.inline-help-button`, `.inline-help-popover` styling does not break the Create/Edit layout in `Portal/wwwroot/css/style.css`

**Checkpoint**: US1 is functional and verifiable independently through resource-backed texts; UI no longer needs DB rows to display clues.

---

## Phase 4: User History 2 - Do not see technical resource keys in case of localization error (Priority: P1)

**Purpose**: missing/empty/fallback resource does not show the user the resource key and only hides the corresponding help button.

**Independent verification**: Simulate the missing, whitespace and key-fallback resource for one clue; make sure the affected button is hidden, the key is not visible, the rest of the clues work.

### Tests / Verification for User History 2

- [X] T019 [US2] Add missing/empty/fallback resource tests to `Portal.Tests/InlineHelp/FB063_InlineHelpResourceTests.cs`
- [X] T020 [US2] Add plain-text/HTML-like value tests for encoded literal rendering in `Portal.Tests/InlineHelp/FB063_InlineHelpResourceTests.cs`
- [X] T021 [US2] Add a no-key-leak scenario for missing resource to `Portal.UiTests/FB-063-inline-help-resources.cs`

### Implementation of user history 2

- [X] T022 [ZUS2] Add checks `ResourceNotFound`, whitespace and `value == TextResourceKey` to `Portal/Views/Shared/_InlineHelpButton.cshtml`
- [X] T023 [US2] Make sure that `data-inline-help-key` saves the canonical key without `.HelpText`, and `data-inline-help-text` does not contain the fallback key in `Portal/Views/Shared/_InlineHelpButton.cshtml`
- [X] T024 [US2] HTML/Markdown-like values remain plain text with Razor attribute encoding in `Portal/Views/Shared/_InlineHelpButton.cshtml`
- [X] T025 [US2] Check that missing one help definition does not add empty placeholders next to labels in `Portal/Views/Chats/_Editor.cshtml`

**Checkpoint: US2 functions independently; missing resource fails closed without key leak.

---

## Phase 5: User Story 3 - Remove the outdated DB-backed inline help layer (Priority: P2)

**Purpose**: The team no longer supports table, seed, EF model, catalog service and DB-seeded test helpers for static localized UI copy.

**Independent verification**: source scan does not find DB-backed inline help runtime/test/schema dependencies; Database sync drops `dbo.InlineHelpItems`; Create/Edit Template remains usable.

### Tests / Verification for User History 3

- [X] T026 [P] [US3] Delete DB seed/table assertions from `Portal.Tests/InlineHelp/FB061_InlineHelpSeedTests.cs`; required resource coverage belongs in `Portal.Tests/InlineHelp/FB063_InlineHelpResourceTests.cs`
- [X] T027 [P] [US3] Delete DB entity/viewmodel assertions from `Portal.Tests/InlineHelp/FB061_InlineHelpModelTests.cs`; required UI-only model/resource coverage belongs in `Portal.Tests/InlineHelp/FB063_InlineHelpResourceTests.cs`
- [X] T028 [P] [US3] Remove catalog service tests by deleting obsolete coverage in `Portal.Tests/InlineHelp/FB061_InlineHelpCatalogServiceTests.cs`
- [X] T029 [P] [US3] Delete logging tests for removed `InlineHelpCatalogService` in `Portal.Tests/InlineHelp/FB061_InlineHelpLoggingTests.cs`
- [X] T030 [US3] Delete obsolete DB-backed UI test file `Portal.UiTests/FB-061-inline-help.cs`; migrated resource coverage belongs in `Portal.UiTests/FB-063-inline-help-resources.cs`
- [X] T031 [US3] Delete obsolete DB-backed priority-help UI test file `Portal.UiTests/FIX-058-template-inline-help-items.cs`; migrated resource coverage belongs in `Portal.UiTests/FB-063-inline-help-resources.cs`

### Implementation of user history 3

- [X] T032 [US3] Delete `Portal/Services/InlineHelp/InlineHelpCatalogService.cs`
- [X] T033 [ZUS3] Delete `using Portal.Services.InlineHelp` and DI registration for `IInlineHelpCatalogService` in `Portal/Program.cs`
- [X] T034 [US3] Delete `InlineHelpItem`, `InlineHelpCatalogResult` and DB-shaped `InlineHelpItemViewModel` from `Portal/Models/InlineHelp/InlineHelpModels.cs`, leaving only UI-only resource contract if needed
- [X] T035 [ZUS3] `using Portal.Models.InlineHelp`, entity configuration and `DbSet<InlineHelpItem>` from `Portal/Data/ApplicationDbContext.cs`
- [X] T036 [US3] Delete stale `@using Portal.Models.InlineHelp` from `Portal/Views/_ViewImports.cshtml` if namespace is no longer needed after UI-only model placement
- [X] T037 [US3] Delete `Database/dbo/Tables/InlineHelpItems.sql`
- [X] T038 [US3] Delete `Database/Scripts/SeedInlineHelpItems.sql`
- [X] T039 [ZUS3] `dbo\Tables\InlineHelpItems.sql` and `Scripts\SeedInlineHelpItems.sql` include from `Database/Database.sqlproj`
- [X] T040 [US3] Remove inline help seed include `:r ..\..\Scripts\SeedInlineHelpItems.sql` from `Database/dbo/PostDeployment/SeedSettings.sql`

**Checkpoint**: legacy DB-backed inline help layer removed from runtime, tests and Database project.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: schema validation, UI validation and backlog closeout.

- [X] T041 [P] Check no new env vars/secrets and unchanged `.env.example`; no file changes
- [X] T042 Perform source scan `rg "InlineHelpItems"|SeedInlineHelpItems|IInlineHelpCatalogService|InlineHelpCatalogService" Portal Database Portal.Tests Portal.UiTests" and check the result with "Zspecs/ZZXPH0ZZ/contracts/database-removal.md"; without changing files
- [X] T043 Run source scan `rg "playwright\\.Chromium\\.LaunchAsync" Portal.UiTests` and make sure that direct browser launch is only available in `Portal.UiTests/UiBrowserLauncher.cs`; no file changes
- [X] T044 Run app-only build `dotnet build Portal/Portal.csproj --no-restore`; no file changes
- [X] T045 Perform focused backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~InlineHelp"|FullyQualifiedName~FB063"; no file changes
- [X] T046 Perform Database/full-solution validation via Visual Studio MSBuild with SSDT, such as `MSBuild.exe Portal.sln /restore:false`, instead of `dotnet build Portal.sln`; without changing files
- [X] T047 Check Database schema compare/sync plan for target DB and post-sync `OBJECT_ID(N'dbo.InlineHelpItems', N'U') IS NULL`; no file changes
- [X] T048 Check readiness `GET http://localhost:64921/Chats`, pick up `docker compose -f Util/docker-compose.yml up --build -d` if necessary and wait for `/Chats`; no file changes
- [X] T049 Run UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB063"|FullyQualifiedName~InlineHelp"; no file changes
- [X] T050 If the compose was raised only for UI tests, stop `docker compose -f Util/docker-compose.yml down`; without changing the files
- [X] T051 Check desktop/mobile UI, keyboard activation, Escape/outside close, no overlap, no horizontal overflow, no form value mutation and unchanged ZZXPH0ZZ/ZZXPH1ZZ unavailable states against `Portal/Views/Chats/_Editor.cshtml`; no file changes
- [X] T052 Verify compliance with `docs/Portal-UI-Conventions.md` and UILib references `UILib/buttons.html`, `UILib/notifications.html`, `UILib/form_basic.html`, `UILib/tabs.html`, `UILib/tabs_panels.html`; no file changes
- [X] T053 observability/security: no routine full help text logs, no secrets/PII in resource text or logs, missing resource fails closed in `Portal/Views/Shared/_InlineHelpButton.cshtml`; no file changes
- [X] T054 Update `specs/FB-063-inline-help-resources/quickstart.md` with actual commands/check results or blocker notes
- [X] T055 After successful checks, update only item `FB-063` with `[ ]` on `[x]` in `docs/Feature-Backlog.md`; if there is a blocker, leave `[ ]` and document blocker in `specs/FB-063-inline-help-resources/quickstart.md`Z

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: Depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: dependent on Foundational; gives MVP parity on Create/Edit.
- **US2 (Phase 4)**: depends on Foundational and partial contract from US1; can be implemented immediately after the base `_InlineHelpButton.cshtml`.
- **US3 (Phase 5)**: Depends on the ZZXPH1ZZ/ZZXPH2ZZ runtime resource path so that the cleanup does not leave the UI without helping rendering.
- **Final phase**: After the selected volume of user stories; FB-063 requires the entire scope US1+US2+US3 to close.

## Parallel execution examples

### Setup/Foundation

```text
T003 and T004 can run in parallel after T001/T002.
T006 and T007 can run in parallel after T005 decision is accepted.
```

### US1

```text
T010 and T011 can run in parallel.
T013 and T014 should be sequenced together because the partial model contract must match the editor calls.
T015 and T016 can run after T014 and before US1 build/test.
```

### US2

```text
T019 and T021 can be prepared in parallel, but both depend on the US1 partial contract.
T022, T023 and T024 should be done in one focused pass through _InlineHelpButton.cshtml.
```

### US3

```text
T026, T027, T028 and T029 can run in parallel because they target different test files.
T037 and T038 can run in parallel, then T039/T040 update the project includes.
T032/T033/T034/T035 should be sequenced to keep compilation errors understandable.
```

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete US1 so users can see the same resource prompts.
4. Check US1 independently on Create/Edit without DB seed rows.

### Complete FB-063 scope

1. Add US2 missing-resource/no-key-leak behavior.
2. Do US3 cleanup for runtime, tests and database project.
3. Launch the final build/backend/UI/Database checks.
4. Update `docs/Feature-Backlog.md` item `FB-063` to `[x]` only after successful required checks.

## Independent test criteria

- **US1**: Create/Edit Template shows five buttons and exact resource-backed popover texts without `dbo.InlineHelpItems` seed/setup; opening help does not mutate form values, and Create/Edit save validation remains unchanged.
- **US2**: missing/empty/key-fallback resource hides the affected button and never leaks `ChatTemplate.*.HelpText`; other buttons still work.
- **US3**: source scan and Database project validation confirm there is no DB-backed inline help table/seed/service/test setup, and post-sync `OBJECT_ID` returns `NULL`.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new helper/component/service for inline help beyond adapting existing `_InlineHelpButton.cshtml`.
- Do not add runtime enable/disable flags, owner/tenant/role-specific rules or management UI.
- Do not add a new UI framework, icon pack or frontend build pipeline.
- `dotnet build Portal.sln` is not a full validation for this scope; Database changes require Visual Studio MSBuild with SSDT.
