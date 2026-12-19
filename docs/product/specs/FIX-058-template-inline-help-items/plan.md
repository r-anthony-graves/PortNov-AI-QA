# FIX-058 Template inline help items

** Branch**: `FIX-058-template-inline-help-items` | **Date**: 2026-07-06 | ** Specification**: `spec.md`
**Input data**: specification from `specs/FIX-058-template-inline-help-items/spec.md`

## Summary

Extend the existing FB-061 inline help system to four priority Template tab elements: `Dialog initiator`, `System Prompt`,`System Templates`, `User Templates`. Use the same shared button/popover pattern, add DB seed rows and focused UI coverage. Schema.DB doesn't change.

## Technical context

**Language/version**: C# / .NET 8, Razor Views, T-SQL  
**Basic dependencies**: ASP.NET Core MVC, EF Core, Bootstrap/INSPINIA, Font Awesome, Playwright  
**Warehouse**: existing MS SQL `dbo.InlineHelpItems`; schema source of truth remains `Database` project  
**Testing**: `Portal.Tests`, `Portal.UiTests/FIX-058-template-inline-help-items.cs`, app-only build  
**Target platform**: ASP.NET Core MVC web application  
**Type of project**: MVC modular monolith  
**Productivity objectives**: no measurable change; page already hydrates all active `Chats.Template` help items  
**Limitations**: no new UI framework, no schema changes, no runtime ChatWebApp behavior changes  
**Scale/volume**: constants, seed rows, Razor placements, tests and docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - only existing Razor partial and DB catalog are reused.
- **BRD Product.Name counted**: PASS - BRD 5.2.1/6.2 US-003.
- **Feature Backlog item selected**: PASS - related `FB-061`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `FIX-058`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-058-template-inline-help-items`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-058-template-inline-help-items`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-058): template-inline-help-items`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - owner requested same style as `Title`.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - tabs unchanged; confirmation/notifications not applicable.
- **UILib examples reviewed for UI/navigation**: PASS - reuse FB-061 references `UILib/buttons.html`, `UILib/notifications.html`, `UILib/form_basic.html`, `UILib/tabs.html`, `UILib/tabs_panels.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-058-template-inline-help-items.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - pre-fix run before production changes.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter after implementation.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: PASS - no schema change; seed change in Database project.
- **Database project does not include environment-specific SQL security bindings**: PASS.
- **SSDT/MSBuild check selected correctly**: PASS - SSDT recommended for Database project; app build via `dotnet build Portal/Portal.csproj --no-restore`.
- **Business settings/tariffs are stored in the database**: PASS - inline help content in DB seed.
- **Schema sync with remote target database planned**: PASS - seed rows only; no schema diff.
- **EF Core Models and Database Project aligned**: PASS - no mapping change.
- **Logging and error handling planned**: PASS - existing catalog logs counts/keys.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS, with technical identifiers in English.

## Structure of the project

```text
specs/FIX-058-template-inline-help-items/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

Database/Scripts/SeedInlineHelpItems.sql
Portal/Models/InlineHelp/InlineHelpModels.cs
Portal/Views/Chats/_Editor.cshtml
Portal.Tests/InlineHelp/
Portal.UiTests/FIX-058-template-inline-help-items.cs
```

**Decision on structure**: no new layer. Extend existing FB-061 vertical slice.

## Phase 0: Research

- Existing FB-061 service already loads all active items for page key `Chats.Template`; no new query path needed.
- Existing `_InlineHelpButton` already provides required button/popover attributes and safe text encoding.
- Existing seed uses `MERGE` by `HelpKey`; add four rows into the same `VALUES` source.

## Phase 1: Design

**Data model**: existing `InlineHelpItem`; add constants for four stable keys.

**Contracts**: same UI contract as FB-061. Four new help keys:
`ChatTemplate.DialogInitiator`, `ChatTemplate.SystemPrompt`, `ChatTemplate.SystemTemplates`, `ChatTemplate.UserTemplates`.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: close only `FIX-058` after pre/post UI trace, backend tests, app build, seed check and commit.

## Tracking complexity

There are no agreed violations of the Constitution.
