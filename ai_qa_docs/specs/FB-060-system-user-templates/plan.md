# FB-060 System Templates and User Templates for System Prompt

** Branch**: `FB-060-system-user-templates` | **Date**: 2026-06-29 | ** Specification**: `specs/FB-060-system-user-templates/spec.md`
**Input data**: specification `specs/FB-060-system-user-templates/spec.md` after clarifying session 2026-06-29.

## Summary

In the existing `Chat Templates -> Template`, the top global prompt catalog is renamed `System Templates`, and under it the owner-scoped directory will appear.`User Templates`. The user will be able to save the current `System Prompt` as a personal template through the modal form, download the selected personal template.The template in the editor after confirmation replacement and soft-delete personal template. ZZXPH4ZZ/template/prompt is moving over the template/prompt block.Markdown Editor’s working height is increased to 400px.

## Technical context

**Language/version**: C# / .NET 8, Razor, browser JavaScript/CSS
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, ASP.NET Core Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, existing Bootstrap-Markdown editor, local markdown-it/DOMPurify/highlight.js assets from FB-059/FIX-051/FIX-052
**Warehouse**: MS SQL via EF Core; the schema is managed by the `Database` project, then synchronized with the target DB viaschema compare/sync; EF migrations not used; ZZXPH1ZZ/DACPAC is verified via Visual Studio MSBuild with SSDT
**Testing**: `Portal.Tests` for service/validation/data access; `Portal.UiTests/FB-060-system-user-templates.cs` via `UiBrowserLauncher`; focused app build `dotnet build Portal/Portal.csproj --no-restore`; DB/full-solution check via Visual Studio MSBuild with SSDT
**Target platform**: ASP.NET Core MVC Portal, authenticated area
**Type of project**: ASP.NET Core MVC modular monolith with shared MS SQL database and static browser assets under `Portal/wwwroot`
**Productivity objectives**: a personal directory of prompt templates must be downloaded as a small owner-scoped lookup.No special high-throughput requirement beyond existing editor page load expectations
**Limitations**: save route/layout/sidebar/topbar/Identity flow; do not add a new frontend framework/build pipeline; do not change AI runtime promptcontract; do not use EF migrations; do not include SQL users/logins/role memberships in ZZXPH0Z; do not touch unrelated local`Database/Security/*` changes
**Scale/volume**: existing Chat Template editor, user prompt template EF/SQL model, service/controller endpoints, scoped JS/CSS, feature-specific backend and Playwright UI tests, Spec Kit docs

## Constitutional review

GATE: runs to Phase 0 research. Re-check after Phase 1 design is also PASS. *

- **Architecture of MVC/Razor**: PASS - changes remain in existing `ChatsController`, Razor partials, view models, services and static JS/CSS.
- **BRD Product.Name counted**: PASS - `docs/Product.Name-BRD.md` sections 5.2.1, 5.2.3, 5.4, 6.2 US-003/US-004.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-060: System Templates and User Templates for System Prompt'.
- **Feature Backlog Closeout Planned**: PASS - After successful implementation and validation, update only `FB-060` from `[ ]` to `[x]` to final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not `FIX-*`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec directory use `FB-060-system-user-templates`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - improves MVP prompt authoring for US-market business users; no team accounts/import/export/runtime AI changes.
- **UI/navigation agreed to plan**: PASS - spec fixes inline placement, actions, modal and confirmation behavior; no unresolved UI alternatives.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - reuse existing Bootstrap grid, form controls, buttons, ibox and Font Awesome icons.
- **Portal UI Conventions Complied with**: PASS - existing tabs remain; replacement/delete use shared confirmation dialog; success/error use notification stack; save modal follows Bootstrap/Portal form behavior.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/table_basic.html`, `UILib/buttons.html`, `UILib/modal_window.html`, `UILib/sweetalert.html`, `UILib/notifications.html`, `UILib/toast_notifications.html`, `UILib/tabs.html`, `UILib/tabs_panels.html`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-060-system-user-templates.cs`; readiness `GET http://localhost:64921/Chats`; compose fallback `docker compose -f Util/docker-compose.yml up --build -d`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific tests must use `Portal.UiTests/UiBrowserLauncher.cs`; no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no microservices, queues, external integrations or new app.
- **Security/config/data Rules Complied with**: PASS - Identity owner checks, antiforgery for state-changing actions, DB-backed business/user data, no secrets.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new env vars, secrets or integrations.
- **Database Project: Source of Truth for Schema**: PASS - add `dbo.UserPromptTemplates` through `Database`.
- **Database project does not include environment-specific SQL security bindings**: PASS - this feature adds only application schema; existing local `Database/Security/*` changes are unrelated and must not be staged for FB-060.
- **SSDT/MSBuild check selected correctly**: PASS - DB/full-solution validation uses Visual Studio MSBuild with SSDT, e.g. `MSBuild.exe Portal.sln /restore:false`.
- **Business settings/tariffs are stored in the database**: PASS - system catalog remains DB-backed; user prompt templates are persisted in MS SQL.
- **Schema sync with remote target database planned**: PASS - additive schema diff, owner-scoped lookup checks and soft-delete visibility checks after sync.
- **EF Core Models and Database Project aligned**: PASS - plan adds EF entity/DbSet/configuration matching SQL table, indexes and constraints.
- **Logging and error handling planned**: PASS - safe Serilog metadata for create/delete/list/load failures, no prompt body in logs.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - no runtime debug panel changes.
- **Tests/tests added or scheduled**: PASS - backend tests, UI tests, build, DB/schema checks.
- **Documentation and specifications in Russian**: PASS - Spec Kit docs are Russian; code identifiers remain English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-060-system-user-templates/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── template-settings-ui.md
│   └── user-prompt-template-routes.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/ChatsController.cs
├── Data/ApplicationDbContext.cs
├── Models/Chats/ChatTemplateModels.cs
├── Models/Chats/ChatTemplateViewModels.cs
├── Services/Chats/
├── Views/Chats/_Editor.cshtml
├── wwwroot/js/chat-template-editor.js
└── wwwroot/css/style.css

Portal.Tests/
└── Chats/FB060_*.cs

Portal.UiTests/
└── FB-060-system-user-templates.cs

Database/
├── dbo/Tables/UserPromptTemplates.sql
└── Database.sqlproj
```

**Decision on structure**: keep feature inside existing Chat Templates editor and `Chats` domain. Add a small `UserPromptTemplateService` beside `SystemPromptTemplateCatalogService`, extend `ChatTemplateEditorViewModel` for hydrated user templates, add application schema in `Database`, and keep JS/CSS scoped to the existing System Prompt editor root.

## Phase 0: Research

- User prompt template persistence and soft delete -> see `research.md`.
- Owner-scoped uniqueness and lookup indexes -> see `research.md`.
- UI list/modal/action pattern inside existing template column -> see `research.md`.
- JSON endpoints vs full page POST for save/delete/list/load -> see `research.md`.
- Database project and verification process -> see `research.md`.

No unresolved UI/navigation alternatives or open clarification items remain.

## Phase 1: Design

**Data model**: `UserPromptTemplate` SQL/EF entity, view models for hydrated options and create/delete results, `ChatTemplateEditorViewModel` additions, service result records. See `data-model.md`.

**Contracts**: UI interaction contract for template settings and authenticated controller route contracts for user prompt templates. See `contracts/template-settings-ui.md` and `contracts/user-prompt-template-routes.md`.

**Quick start/checkout**: see `quickstart.md` for build, DB/SSDT, backend tests, UI test readiness/compose flow, and manual smoke checks.

**Backlog closeout**: after successful implementation and verification, update only `FB-060` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If blocked, leave `[ ]` and document blocker/residual risk.

**Agent context**: `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` now points at `specs/FB-060-system-user-templates/plan.md`.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | No. | No. |
