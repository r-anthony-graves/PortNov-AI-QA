# Implementation plan: Migration inline help in localized resources

** Branch**: `FB-063-inline-help-resources` | **Date**: 2026-07-08 | ** Specification**: [spec.md](spec.md)
**Input data**: specification from `specs/FB-063-inline-help-resources/spec.md`

## Summary

You need to completely abandon the DB-backed storage of inline help content and transfer the five current `Chat Templates -> Create/Edit -> Template` tips to the Internet.standard `.NET` resource/localization mechanism. UI pattern remains the same: existing `_InlineHelpButton.cshtml`, circular primary questionbutton, Font Awesome icon, Bootstrap popover on top, plain-text rendering and button hiding at missing/empty resource.Runtime enable/disable, management UI, owner/tenant/role-specific help and the new helper/service are not added at this stage.

Technical approach: connect ASP.NET Core localization to `Portal`, add tracked resource marker/resource fileinline help texts, adapt existing shared partial to resource-backed resolution using the `<HelpKey>.HelpText` key, leavecanonical help key in `data-inline-help-key`, delete DB-backed entity/service/controller hydration/viewmodel dictionary, delete table/seed/include from DatabaseReplace old DB-seeded tests with resource-backed coverage.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Microsoft.Extensions.Localization via ASP.NET Core shared framework, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Playwright, xUnit, FluentAssertions
**Warehouse: Inline help content is no longer stored in MS SQL. MS SQL via EF Core remains for chat templates.system/user prompt templates and other business data. The database scheme is managed by the `Database` project, then synchronized withRemote target database via schema compare/sync; for this feature Database project must destructive-drop `dbo.InlineHelpItems`.
**Testing**: `Portal.Tests` for backend/resource contracts, `Portal.UiTests` for Create/Edit Template UI through common `UiBrowserLauncher`, `dotnet build Portal/Portal.csproj --no-restore`, Visual Studio MSBuild with SSDT for ZZXPH4ZZ/full solution, source scans through `rg`
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: Do not add DB lookup to render path inline help; Create/Edit page must load without depending on `dbo.InlineHelpItems`
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow, existing ChatTemplate editor tabs, existing CSS/JS inline help popover behavior, no new frontend framework/build pipeline, no new frontend framework/build pipeline, no newinline-help helper/component/service beyond adapting existing ZZXPH1Z
**Scale/volume**: Portal localization setup/resource files, Razor partial/editor changes, runtime cleanup in controller/viewmodel/DI/EF, Database project cleanup, backend and UI test replacement, verification docs/backlog closeout

## Constitutional review

GATE: passed to Phase 0 research. The reassessment after the Phase 1 design below revealed no new irregularities. *

- **Architecture of MVC/Razor**: PASS features remain in the current Razor Views/partials, `Program.cs`, view models and `ApplicationDbContext`; no new distributed components are added.
- **BRD Product.Name counted**: PASS - corresponds to `docs/Product.Name-BRD.md` sections 4, 5.2.1, 5.4, 6.2 US-003/US-004; runtime AI/chat behavior does not change.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md` item `ZFB-063: Migration inline help from database to localized resources`.
- **Feature Backlog Closeout Planned**: PASS - After successful implementation and validation of exactly item `FB-063` will be upgraded from `[ ]` to `[x]` to final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not a bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec directory: `FB-063-inline-help-resources`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - default English resources cover the current US MVP UI copy; full localization Portal and language switcher outside scope.
- **UI/navigation agreed to plan**: PASS spec captures the existing inline help pattern on `Chat Templates -> Create/Edit -> Template`.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - remain `btn btn-primary btn-circle`, `fa fa-question`, Bootstrap popover, existing label row styling.
- **Portal UI Conventions Complied with**: PASS - new tabs, confirmation dialogs, notifications and navigation entries are not added; the existing Portal partial/CSS/JS pattern is retained.
- **UILib examples reviewed for UI/navigation**: PASS - spec captures `UILib/buttons.html`, `UILib/notifications.html`, `UILib/form_basic.html`, `UILib/tabs.html`, `UILib/tabs_panels.html`.
- **UI tests for UI changes scheduled**: PASS - add/update `Portal.UiTests/FB-063-inline-help-resources.cs`; readiness `GET http://localhost:64921/Chats`; launch via `docker compose -f Util/docker-compose.yml up --build -d` if necessary.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS feature UI tests must use `Portal.UiTests/UiBrowserLauncher.cs`; direct `playwright.Chromium.LaunchAsync(...)` is prohibited outside the launcher.
- **No accidental complication/distributed components**: No new service/helper/component is planned; localization is used by the standard ASP.NET Core mechanism.
- **Security/config/data Rules Complied with**: PASS - secrets/connection strings/env vars are not added; help text plain-text encoded; POST/state-changing actions are not added.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE – No new connections, external services and bootstrap env vars.
- **Database Project: Source of Truth for Schema**: `dbo.InlineHelpItems` removal is done through the `Database` project, not ad-hoc SQL/EF migrations.
- **Database project does not include environment-specific SQL security bindings**: PASS - users/logins/role memberships are not added or modified.
- **SSDT/MSBuild check selected correctly**: PASS - for DB/full-solution validation use Visual Studio MSBuild with SSDT, e.g. `MSBuild.exe Portal.sln /restore:false`; `dotnet build Portal.sln` do not use as full check.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - inline help copy is not business-managed setting/tariff/limit; owner explicitly rejected runtime updates and enable/disable behavior.
- **Schema sync with remote target database planned**: PASS - destructive removal of `dbo.InlineHelpItems` documented; post-sync `OBJECT_ID(N'dbo.InlineHelpItems', N'U') IS NULL`.
- **EF Core Models and Database Project aligned**: PASS - inline help DbSet/config/entity removed with Database table/seed/includes.
- **Logging and error handling planned**: PASS - missing resource fails closed by hiding button; optional diagnostics may include key/culture, not full help text.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - Extended runtime debug panel is not required.
- **Tests/tests added or scheduled**: PASS - backend resource tests, UI Playwright tests, source scans, app build, SSDT/MSBuild/schema checks.
- **Documentation and specifications in Russian**: PASS - spec/plan/research/data-model/contracts/quickstart are conducted in Russian.

### Re-evaluation after Phase 1 design

PASS. Design artifacts do not add new UI/navigation solutions, distributed components, env vars, runtime service debugpanel or business settings outside the database. The only destructive schema action remains clearly planned removal nlegacy `dbo.InlineHelpItems`.

## Structure of the project

### Documentation of this feature

```text
specs/FB-063-inline-help-resources/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── database-removal.md
│   └── inline-help-resource-ui.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Program.cs                              # add localization, remove inline help service registration
├── InlineHelpResources.cs                  # resource marker in root namespace
├── Resources/
│   └── InlineHelpResources.resx            # default English help texts
├── Controllers/ChatsController.cs          # remove inline help service dependency/hydration
├── Data/ApplicationDbContext.cs            # remove InlineHelpItems EF mapping/DbSet
├── Models/
│   ├── Chats/ChatTemplateViewModels.cs     # remove DB catalog dictionary/load-failed state
│   └── InlineHelp/                         # replace DB models with UI-only constants/model or remove folder
├── Views/
│   ├── _ViewImports.cshtml                 # remove stale DB inline help using if no longer needed
│   ├── Chats/_Editor.cshtml                # pass canonical resource-backed help button models
│   └── Shared/_InlineHelpButton.cshtml     # resolve localizer text and hide missing resources
└── wwwroot/
    ├── css/style.css                       # preserve existing inline help styling unless tests expose layout issue
    └── js/chat-template-editor.js          # preserve existing popover behavior unless missing-resource changes require small adjustment

Database/
├── Database.sqlproj                        # remove InlineHelpItems table and seed includes
├── dbo/PostDeployment/SeedSettings.sql     # remove SeedInlineHelpItems include
├── dbo/Tables/InlineHelpItems.sql          # delete
└── Scripts/SeedInlineHelpItems.sql         # delete after migrating texts to resources

Portal.Tests/
└── InlineHelp/                             # remove DB-backed FB061 tests, add/replace resource contract tests

Portal.UiTests/
├── FB-063-inline-help-resources.cs         # new resource-backed UI coverage
├── FB-061-inline-help.cs                   # remove or retire DB-seeded inline help coverage
└── FIX-058-template-inline-help-items.cs   # remove or retire DB-seeded priority item coverage
```

**Decision on structure**: Resource texts live in `Portal/Resources` as localized UI copy, not `Database`. Existing sharedpartial remains the render point so as not to enter the new helper/service. Runtime DB layer is removed entirely so that after schemaThe sync application was independent of the legacy table. Older tests with DB schema/upsert setup are being replaced because they are already being tested.cancelled storage contract.

## Phase 0: Research

Research decisions are given in [research.md] (research.md). Key decisions:

- Use standard ASP.NET Core localization: `builder.Services.AddLocalization(options => options.ResourcesPath = "Resources")` and type-based `IStringLocalizer<InlineHelpResources>`.
- Keep the `Portal.InlineHelpResources` class marker in root namespace and resource file `Portal/Resources/InlineHelpResources.resx` to keep the base name predictable.
- Build text resource key as `<HelpKey>.HelpText` and leave canonical help key without suffix in `data-inline-help-key`.
- Missing/empty/fallback resource hides the button in `_InlineHelpButton.cshtml`; resource key does not enter visible text/data-content.
- Delete the DB-backed layer completely: entity, service, DI, controller hydration, viewmodel dictionary, table, seed, Database project includes and DB-seeded tests.

## Phase 1: Design

**Data model**: persistent inline help entity is deleted. The new design is described in [data-model.md] (data-model.md):inline help definition with canonical `HelpKey`, computed `TextResourceKey`, label and placement; resource entries are tracked UIcopy; no EF model and no Database object remain.

**Contracts**: UI/resource contract documented in [contracts/inline-help-resource-ui.md](contracts/inline-help-resource-ui.md); Database removal/schema sync contract documented in [contracts/database-removal.md](contracts/database-removal.md).

**Quick start/checkout**: [quickstart.md](quickstart.md) captures implementation order, app build, resource/backend tests, UI readiness andPlaywright command, source scans, `.env.example` non-change check, SSDT/MSBuild validation and post-sync `OBJECT_ID` verification.

**Backlog closeout**: after successful implementation and validation, update exactly item `FB-063` to `docs/Feature-Backlog.md` with `[ ]` on`[x]` until final commit. If any required check is blocked, the item remains `[ ]`, the blocker is fixed in theThe final report and feature are not called completed.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->`, now indicates `specs/FB-063-inline-help-resources/plan.md`.

## Tracking complexity

There are no violations of the Constitution.
