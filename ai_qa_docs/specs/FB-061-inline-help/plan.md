# Implementation plan: FB-061 Inline help tips for Portal elements

> **DEPRECATED/supersed**: This plan describes a remote DB-backed implementation.
> For new inline help changes, use `specs/inline-help.md` and `specs/FB-063-inline-help-resources/`.
> Do not restore `dbo.InlineHelpItems`, `SeedInlineHelpItems.sql`, EF entity, catalog service or controller hydration without a new explicitly agreed backlog item.

** Branch**: `FB-061-inline-help` | **Date**: 2026-07-04 | ** Specification**: `specs/FB-061-inline-help/spec.md`
**Input data**: specification from `specs/FB-061-inline-help/spec.md`

## Summary

Add a DB-backed inline help directory for Portal elements and a first help item for `Chat Templates -> Template settings -> Title`. Implementation should addtable `dbo.InlineHelpItems`, EF Core model/DbSet/configuration, read-only download service help items on page/context key, view model hydration for ChatTemplate editor, shared Razor/UI rendering small primary circle help button and Bootstrap popover top with infostyling. The prompt text is stored in the database and is displayed only as plain text.

## Technical context

**Language/version**: C# / .NET 8, Razor Views, browser JavaScript/CSS, T-SQL
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, existing Portal shared CSS/JS
**Warehouse**: MS SQL via EF Core for runtime access; scheme managed by `Database` project, not EF migrations; seed via Database post-deploy/script pattern
**Testing**: `Portal.Tests` for service/model/database mapping contract; `Portal.UiTests/FB-061-inline-help.cs` for Playwright UI scripts via `Portal.UiTests/UiBrowserLauncher.cs`; app-only build through `dotnet build Portal/Portal.csproj --no-restore`; DB/full-solution check through Visual Studio MSBuild with SSDT
**Target platform**: ASP.NET Core MVC web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: inline help catalog lookup should not noticeably delay the opening of the Chat Template editor; in case of a download error, the UI should fail closed and hide the help buttons.
**Limitations**: Save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow, existing frontend pipeline, existing ChatWebApp behavior, plain-text rendering only
**Scale/volume**: additive DB table/seed, small read-only service, view model extension, one Chat Template Title UI placement, CSS/JS initialization, focused backend and UI tests

## Constitutional review

GATE: passed to Phase 0 research. Retest after Phase 1 design below also PASS/NA. *

- **Architecture of MVC/Razor**: PASS remains in current MVC controllers, Razor partials, EF Core runtime access and `Portal/wwwroot`.
- **BRD Product.Name counted**: PASS - `docs/Product.Name-BRD.md`, sections 5.2.1 and 6.2 US-003; the hint helps to set up the chat template title without changing the chat runtime.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, item `FB-061`.
- **Feature Backlog Closeout Planned**: PASS - after successful implementation and validation, update exactly item `FB-061` from `[ ]` to `[x]` to final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not a bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `specs/FB-061-inline-help`, branch `FB-061-inline-help`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - Portal-side usability improvement for business users.
- **UI/navigation agreed to plan**: PASS - the owner has explicitly set the circle button, size delta, question icon, primary color, top popover and info style; spec fixes the absence of navigational changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - `btn`, `btn-primary`, `.btn-circle`, Bootstrap popover, `alert-info`, Font Awesome question icon are used.
- **Portal UI Conventions Complied with**: PASS tabs remain current, confirmation dialog and notification stack do not apply to read-only popover.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/buttons.html`, `UILib/notifications.html`, `UILib/form_basic.html`, `UILib/tabs.html`, `UILib/tabs_panels.html`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-061-inline-help.cs`; readiness `GET http://localhost:64921/Chats`; if necessary, `docker compose -f Util/docker-compose.yml up --build -d`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS tests must use `Portal.UiTests/UiBrowserLauncher.cs`, without direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no new services, queues, frontend framework, or management UI.
- **Security/config/data Rules Complied with**: PASS - read-only catalog, no secrets, no env vars, no user state-changing actions.
- **`.env.example` Updated for New Connections/Integrations**: Not APPLICABLE - No new runtime connections/secrets/env vars.
- **Database Project: Source of Truth for Schema**: PASS - new table and seed are planned in `Database`.
- **Database project does not include environment-specific SQL security bindings**: PASS - FB-061 does not add SQL users/logins/server principals/role memberships.
- **SSDT/MSBuild check selected correctly**: PASS - DB/full-solution validation via Visual Studio MSBuild with SSDT, not `dotnet build Portal.sln`.
- **Business settings/tariffs are stored in the database**: Inline help content is stored in MS SQL as business-managed UI content.
- **Schema sync with remote target database planned**: PASS - additive schema compare/sync plan for `dbo.InlineHelpItems` plus seed row verification.
- **EF Core Models and Database Project aligned**: PASS - planned EF entity/DbSet/configuration mirrors Database table/constraints.
- **Logging and error handling planned**: PASS - service logs safe page key/count/failure, UI fails closed.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - Extended runtime debug panel is not used.
- **Tests/tests added or scheduled**: PASS - backend, UI, app build, SSDT/MSBuild DB validation, schema sync checks.
- **Documentation and specifications in Russian**: PASS - Spec Kit artifacts are conducted in Russian, technical identifiers in English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-061-inline-help/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── inline-help-catalog-routes.md
│   └── inline-help-ui.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── ChatsController.cs
├── Data/
│   └── ApplicationDbContext.cs
├── Models/
│   ├── Chats/ChatTemplateViewModels.cs
│   └── InlineHelp/InlineHelpModels.cs
├── Services/
│   └── InlineHelp/InlineHelpCatalogService.cs
├── Views/
│   ├── Chats/_Editor.cshtml
│   └── Shared/_InlineHelpButton.cshtml
├── wwwroot/
│   ├── css/style.css
│   └── js/chat-template-editor.js or existing shared script

Portal.Tests/
└── InlineHelp/FB061_InlineHelpCatalogServiceTests.cs

Portal.UiTests/
└── FB-061-inline-help.cs

Database/
├── dbo/Tables/InlineHelpItems.sql
├── dbo/PostDeployment/SeedSettings.sql
├── Scripts/SeedInlineHelpItems.sql
└── Database.sqlproj
```

**Decision on structure**: add a small vertical area of `InlineHelp` for the model/service because catalogYou need to reuse future Portal elements. The first UI integration remains in the existing Chat Template editor.partial, with no new page or navigation. Schema source of truth is located in `Database`.

## Phase 0: Research

The study was completed at `specs/FB-061-inline-help/research.md`.

- DB-backed catalog uses stable logical keys instead of CSS selectors.
- Help text renders as plain text only, per clarification answer A.
- Page/controller hydration is chosen instead of a separate public AJAX endpoint for FB-061.
- UI follows `UILib/buttons.html` `.btn-circle` and `UILib/notifications.html` top popover/info alert references.
- Seed process follows existing `Database/Scripts/*` and `dbo/PostDeployment/SeedSettings.sql` pattern.

## Phase 1: Design

**Data model**: `InlineHelpItem` table/entity with stable help/page/section/element keys, element label, bounded plain-text help text, placement, active flag, display order, audit timestamps, optional soft delete and rowversion. View model adds a per-page inline help map/collection for Razor lookup.

**Contracts**: no public API route in FB-061. Internal service contract loads active help items by page key and returns safe DTOs. UI contract defines button markup, accessibility, Bootstrap popover behavior, top placement, info styling and fail-closed behavior.

**Quick start/checkout**: see `specs/FB-061-inline-help/quickstart.md` for implementation order and validation commands, including `dotnet build Portal/Portal.csproj --no-restore`, `Portal.Tests`, `Portal.UiTests/FB-061-inline-help.cs`, readiness check for `http://localhost:64921/Chats`, compose startup if needed, Visual Studio MSBuild/SSDT validation for DB project, and schema sync checks.

**Backlog closeout**: after successful implementation and checks, update only `docs/Feature-Backlog.md` item `FB-061` from `[ ]` to `[x]` before the final commit. If blocked, keep `[ ]` and document blocker/residual risk.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to reference `specs/FB-061-inline-help/plan.md`.

## Revising the Constitution after Phase 1

- **MVC/Razor/EF/Core Database workflow**: PASS - design uses current monolith layers and Database project.
- **UI/UILib/Portal UI Conventions**: PASS - selected references are fixed and no new navigation or layout structure is introduced.
- **Security/config/data**: PASS - no secrets/env vars, read-only catalog, safe plain-text rendering, DB-backed business content.
- **Testing and verification**: PASS - backend, UI, app build, SSDT/MSBuild and schema sync checks are planned.
- **Open constitution violations**: none.

## Tracking complexity

There are no agreed violations of the Constitution.
