# Markdown editor and prompt templates for Chat Templates

** Branch**: `FB-059-chat-template-markdown-presets` | **Date**: 2026-06-29 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `/specs/FB-059-chat-template-markdown-presets/spec.md`

## Summary

Update the existing `Chat Templates -> Template -> Template settings` screen: rebuild the base field grid, replace the plain `System Prompt` textarea withBootstrap-Markdown editor from `UILib/form_markdown.html`, run editor in default View mode at 300px height, hide/disableinsert links/images/code/quote commands and rename preview action to `View/Edit`. To the left of the editor add DB-backed read-only promptTemplate catalog dropdown: active global presets from `dbo.SystemPromptTemplates` are downloaded to create/edit view, preset selection via shared`window.Portal.confirm` completely replaces the current prompt text with the preset Markdown body, after which the user freely edits and edits.It retains the usual `ChatTemplate.SystemPrompt`.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, existing jQuery/Bootstrap; Bootstrap-Markdown assets copied locally from `UILib` into Portal static assets without new package manager or frontend pipeline.  
**Warehouse**: MS SQL via EF Core for business catalog data; the schema is managed by the `Database` project.synchronized with the remote target database via schema compare/sync; not EF migrations; ZZXPH1ZZ/DACPAC verified via VisualStudio MSBuild with SSDT.  
**Testing**: `dotnet build Portal/Portal.csproj --no-restore`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB059"|SystemPromptTemplate|PromptTemplateCatalog "Z`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB059" afterreadiness check `GET http://localhost:64921/Chats`; for DB/full solution - Visual Studio MSBuild with SSDT, e.g. `ZMSBuild.exe Portal.slnZZ/restore:false'.  
**Target platform**: ASP.NET Core web application.  
**Type of project**: ASP.NET Core MVC modular monolith.  
**Productivity objectives**: active prompt template catalog lookup should be single ordered read-only query forcreate/edit page; expected MVP catalog size <= 100 active presets; editor initialization should not block normal templatesave flow.  
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, existing `/Chats` controller/editor tabs, layout/sidebar/topbar, Identity flow, Database-projectschema workflow; do not add new frontend framework, package manager, SPA, external Markdown service, EF migrationsor per-user preset management UI.  
**Scale/volume**: one feature branch `FB-059`; changes to Chat Templates view model/controller hydration, Razor partial/scripts/styles, localstatic plugin assets, new `SystemPromptTemplate` EF/SQL model/table/seed, backend tests, Playwright UI tests, Database schema workflow docs.

## Constitutional review

GATE: passed to Phase 0 research. Repeated after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS feature remains in the existing `ChatsController`, Razor partials and `ApplicationDbContext`.
- **BRD Product.Name counted**: PASS - spec refers to `docs/Product.Name-BRD.md` sections 5.2.1, 5.2.3, 5.4 and US-003/US-004; system prompt remains MVP source for ZZXPH1ZZ/ZZXPH2ZZ.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, item `FB-059: Markdown editor and prompt templates for Chat Templates'.
- **Feature Backlog Closeout Planned**: PASS - after successful implementation and checks update only `FB-059` from `[ ]` to `[x]` before final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - spec dir and branch use `FB-059-chat-template-markdown-presets`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - feature improves core MVP chat template authoring for US-market business users; no post-MVP/out-of-scope items added.
- **UI/navigation agreed to plan**: PASS - owner specified exact placement and behavior in spec; no new navigation or tab alternatives remain.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - uses existing `ibox`, Bootstrap grid, `form-control`, `btn`, local partials and Font Awesome-compatible plugin option.
- **Portal UI Conventions Complied with**: PASS - existing tabs stay unchanged; prompt replacement uses shared confirmation dialog; result messages use notification stack; save remains POST + antiforgery.
- **UILib examples reviewed for UI/navigation**: PASS - reviewed `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/grid_options.html`, `UILib/buttons.html`, `UILib/modal_window.html`, `UILib/sweetalert.html`, `UILib/notifications.html`, `UILib/tabs.html`, `UILib/tabs_panels.html`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-059-chat-template-markdown-presets.cs`; readiness `GET http://localhost:64921/Chats`; compose flow if Portal not running.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature tests must use `Portal.UiTests/UiBrowserLauncher.cs`, no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no service split, queue, SPA, external API or new runtime service.
- **Security/config/data Rules Complied with**: PASS - global read-only catalog is stored in MS SQL; prompt/full preset bodies not logged; preview is sanitized/contained; no secrets.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new env/bootstrap variables.
- **Database Project: Source of Truth for Schema**: PASS - new catalog table and seed are planned under `Database`.
- **Database project does not include environment-specific SQL security bindings**: PASS - no SQL users/logins/server principals/role memberships are added.
- **SSDT/MSBuild check selected correctly**: PASS - because `Database.sqlproj` is touched, full validation uses Visual Studio MSBuild with SSDT, not `dotnet build Portal.sln`.
- **Business settings/tariffs are stored in the database**: PASS - prompt template presets are business-managed catalog data in MS SQL.
- **Schema sync with remote target database planned**: PASS - quickstart includes additive schema compare/sync checks.
- **EF Core Models and Database Project aligned**: PASS - add EF model/DbSet/configuration and matching `Database/dbo/Tables/SystemPromptTemplates.sql`.
- **Logging and error handling planned**: PASS - safe reason-coded logging for catalog load/apply/save failures without prompt body.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - no extended runtime debug panel.
- **Tests/tests added or scheduled**: PASS - backend, UI, build and Database checks planned.
- **Documentation and specifications in Russian**: PASS - planning artifacts are Russian with English technical identifiers.

## Structure of the project

### Documentation of this feature

```text
specs/FB-059-chat-template-markdown-presets/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── prompt-template-catalog.md
│   └── template-settings-ui.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── ChatsController.cs                  # hydrate prompt template catalog for Create/Edit
├── Data/
│   └── ApplicationDbContext.cs             # DbSet/configuration for SystemPromptTemplate
├── Models/Chats/
│   ├── ChatTemplateModels.cs               # SystemPromptTemplate entity
│   └── ChatTemplateViewModels.cs           # editor catalog option view models
├── Services/Chats/
│   └── SystemPromptTemplateCatalogService.cs # read-only active catalog query
├── Views/Chats/
│   ├── _Editor.cshtml                      # grid/layout, selector, markdown textarea
│   ├── _EditorScripts.cshtml               # editor init and confirm replacement behavior
│   ├── Create.cshtml                       # markdown styles section if needed
│   └── Edit.cshtml                         # markdown styles section if needed
├── wwwroot/
│   ├── css/style.css                       # local layout/editor polish if repeated CSS needed
│   ├── js/chat-template-editor.js          # feature-specific editor wrapper
│   └── lib/bootstrap-markdown/             # copied local plugin assets from UILib

Database/
├── Database.sqlproj
├── dbo/Tables/SystemPromptTemplates.sql
├── dbo/PostDeployment/SeedSettings.sql
└── Scripts/SeedSystemPromptTemplates.sql

Portal.Tests/
└── Chats/
    └── FB059_SystemPromptTemplateCatalogTests.cs

Portal.UiTests/
└── FB-059-chat-template-markdown-presets.cs
```

**Decision on structure**: UI remains inside the existing Chat Templates `Template` tab and `_Editor` partial. Prompt preset data is a global read-only business catalog, so a small `Services/Chats` query service keeps controller hydration focused and testable. Bootstrap-Markdown assets are vendored locally under `Portal/wwwroot/lib` from the existing `UILib` reference, avoiding package/network dependency and new frontend pipeline. The Database project remains the schema source of truth and post-deploy seed host for baseline global presets.

## Phase 0: Research

- Bootstrap-Markdown integration -> resolved: copy `bootstrap-markdown.js`, `markdown.js` and CSS from `UILib` into `Portal/wwwroot/lib/bootstrap-markdown`; load only on Chat Template Create/Edit via Razor sections/scripts.
- Toolbar restrictions -> resolved: initialize editor with `hiddenButtons` and `disabledButtons` for `cmdUrl`, `cmdImage`, `cmdCode`, `cmdQuote`; keep formatting/list/heading actions; ensure hotkeys for removed commands cannot alter the prompt.
- Default View mode and `View/Edit` label -> resolved: use plugin initial preview state and a local wrapper that renames `cmdPreview` UI text/title to `View/Edit`; UI tests assert default preview/view state and edit toggle.
- Prompt replacement contract -> resolved: preload active global presets into view model/JSON on create/edit page; selecting a preset calls `window.Portal.confirm`; only confirmed selection calls editor API/textarea update and triggers change.
- Catalog scope -> resolved by clarify: global read-only system/business presets visible to authenticated users; no per-user custom presets, tenant visibility, or management UI in FB-059.
- Markdown preview safety -> resolved: preview rendering must be sanitized/contained; no scripts/event handlers/unsafe HTML survive in preview; prompt body is still saved as text and not rendered in runtime UI by this feature.
- Database/schema workflow -> resolved: additive `dbo.SystemPromptTemplates` table plus optional post-deploy seed script; no EF migrations; schema compare/sync checks required.

**Output**: [research.md](./research.md) contains decisions, rationale and alternatives.

## Phase 1: Design

**Data model**: [data-model.md](./data-model.md) defines `SystemPromptTemplate`, `ChatTemplateEditorViewModel` additions, `SystemPromptTemplateOptionViewModel`, validation rules, lookup ordering and replacement state rules.

**Contracts**:
- [contracts/prompt-template-catalog.md](./contracts/prompt-template-catalog.md) - read-only catalog query, visibility, sorting, empty/error behavior and logging boundaries.
- [contracts/template-settings-ui.md](./contracts/template-settings-ui.md) - UI contract for grid layout, Markdown editor initialization, toolbar restrictions, confirmation flow and save semantics.

**Quick start/checkout**: [quickstart.md](./quickstart.md) covers app build, backend tests, UI readiness/compose flow, feature Playwright command, Database/SSDT build/schema checks, manual smoke and backlog closeout.

**Backlog closeout**: after successful implementation and checks, update only `FB-059` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If blocked, leave `[ ]` and document blocker/residual risk.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-059-chat-template-markdown-presets/plan.md`. No standard agent update script exists in `.specify/scripts/powershell`, so this is updated manually.

## Constitutional review after Phase 1

- **Architecture of MVC/Razor**: PASS - design stays within `Portal` MVC/Razor and existing Chat Templates editor.
- **UI/navigation/UILib**: PASS - no unresolved UI alternatives; selected references reviewed and documented.
- **Security/config/data**: PASS - catalog in MS SQL, no `.env` change, prompt body not logged, preview safety planned.
- **Database source of truth**: PASS - Database table/seed and EF model are both planned; no EF migrations.
- **Tests/observability**: PASS - backend/UI/schema/build checks and safe Serilog events are planned.
- **Violations of the constitution**: Nope.

## Tracking complexity

> There are no violations of the Constitution.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| N/A | N/A | N/A |
