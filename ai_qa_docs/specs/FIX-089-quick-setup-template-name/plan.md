# FIX-089 Quick Setup Template Name

** Branch**: `FIX-089-quick-setup-template-name` | **Date**: 2026-08-14 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FIX-089-quick-setup-template-name/spec.md`

## Summary

Quick Setup selected-template path: System Templates are displayed in compact wrapping success-outlinebuttons, and after selecting System Template, the user first sets client-visible chat title; only then flowGo to calendar name or confirmation.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Playwright  
**Warehouse**: existing MS SQL tables; no Database schema change planned  
**Testing**: xUnit in `Portal.Tests` and Playwright/xUnit in `Portal.UiTests`  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: no special performance goals; keep one selected-template round trip per user action  
**Limitations**: keep Quick Setup no-attachment chat UI, owner scoping, CSRF, no new frontend pipeline, no LLM call for selected System Template flow  
**Scale/volume**: Quick Setup Razor/CSS/JS/view model/orchestrator plus focused tests and FIX docs/backlog

## Constitutional review

- **Architecture of MVC/Razor**: PASS. Existing controller/view/service pattern is reused.
- **BRD Product.Name counted**: PASS. Supports MVP chat setup and public link creation.
- **Feature Backlog item selected**: NOT APPLICABLE for bugfix; related item `FB-071`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS. `docs/Bug-Backlog.md` item `FIX-089`, related `FB-071`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. `FIX-089-quick-setup-template-name`.
- **Dedicated git branch created for bugfix**: PASS. Current branch `FIX-089-quick-setup-template-name`.
- **Final commit for bugfix scheduled**: PASS. `fix(FIX-089): quick setup template name`, stage only FIX-089 files.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS. Owner requested exact button style and title prompt behavior.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS. Existing ibox/chat panel and Bootstrap buttons are used.
- **UILib examples reviewed for UI/navigation**: PASS. `UILib/buttons.html`, `UILib/chat_view.html`, `UILib/form_basic.html`.
- **UI tests for UI changes scheduled**: PASS. `Portal.UiTests/FIX-089-quick-setup-template-name.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS. Focused UI test expected to fail before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS. Same focused test must pass after fix.
- **Playwright browser-launch contract saved**: PASS. New test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE; no schema change.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE; no DB project change planned.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE unless implementation unexpectedly touches Database/full solution; use app build for app-only fix.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE; no schema change.
- **Logging and error handling planned**: PASS.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-089-quick-setup-template-name/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Models/QuickSetup/QuickSetupViewModels.cs
├── Services/QuickSetup/QuickSetupAgentOrchestrator.cs
├── Views/QuickSetup/Index.cshtml
└── wwwroot/
    ├── css/style.css
    └── js/quick-setup.js

Portal.Tests/QuickSetup/
└── FB071_SelectedTemplateFlowTests.cs

Portal.UiTests/
└── FIX-089-quick-setup-template-name.cs
```

**Decision on structure**: keep the fix inside the FB-071 Quick Setup vertical slice and add one dedicated FIX UI test file.

## Phase 0: Research

- Existing Quick Setup selected-template flow already bypasses LiteLLM and builds draft from selected System Template.
- No new DB status is required; selected-template title prompt can use existing `AwaitingUserInput` state plus selected-template draft metadata until confirmation.
- UI button style maps to Bootstrap/INSPINIA `btn btn-outline btn-success`.

## Phase 1: Design

**Data model**: no persisted schema changes; add non-persisted response flag if needed for chat-title input placeholder/routing.

**Contracts**: `/QuickSetup/Template` returns a chat-title-required turn for selected templates; `/QuickSetup/Message` routes the next user message as selected-template title while conversation is awaiting selected-template title; existing `/QuickSetup/CalendarName` and `/QuickSetup/Confirm` remain unchanged.

**Quick start/checkout**: `quickstart.md` records pre-fix UI fail, focused backend tests, app build, post-fix UI pass, browser-launch scan, no-schema/no-env checks and final commit hash/blocker.

**Backlog closeout**: close `FIX-089` in `docs/Bug-Backlog.md` only after pre/post UI trace, backend tests, app build, no-schema/no-env checks and final commit.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->`.
