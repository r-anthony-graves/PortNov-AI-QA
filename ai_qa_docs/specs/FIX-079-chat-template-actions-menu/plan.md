# Implementation plan: Chat Template Actions menu

** Branch**: `FIX-079-chat-template-actions-menu` | **Date**: 2026-07-24 | ** Specification**: `specs/FIX-079-chat-template-actions-menu/spec.md`
**Input data**: specification from `specs/FIX-079-chat-template-actions-menu/spec.md`

## Summary

Replace the inline `Edit`/`Delete` buttons in the `Chat Templates` table with a reusable shared Razor pattern named `ActionsMenuButton`. The trigger uses the three-dot visual prototype from `UILib/menu.html`; Bootstrap dropdown behavior follows the existing `User settings` menu; delete keeps the shared confirmation form contract.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap/INSPINIA, Font Awesome, Playwright UI tests  
**Warehouse**: no new storage; existing SQL-backed chat templates list only  
**Testing**: `dotnet build Portal/Portal.csproj`; `Portal.UiTests` via `UiBrowserLauncher`  
**Target platform**: ASP.NET Core MVC web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: no additional server queries; fixed-size button avoids row layout shifts  
**Limitations**: no new frontend pipeline/framework/icon pack; keep delete POST antiforgery and shared confirmation; no Database/env changes  
**Scale/volume**: one shared view model, one shared partial, common CSS, Chat Templates index integration, docs/tests

## Constitutional review

- **Architecture of MVC/Razor**: PASS - shared partial/model plus existing Razor view.
- **BRD Product.Name counted**: PASS - supports Portal chat template management.
- **Feature Backlog item selected**: PASS - related `FB-005`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-079`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-079-chat-template-actions-menu`.
- **Dedicated git branch created for bugfix**: PASS - current branch is `FIX-079-chat-template-actions-menu`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-079): chat-template-actions-menu`.
- **MVP/US market/out-of-scope checked**: PASS - English labels retained; scope is UI polish.
- **UI/navigation agreed to plan**: PASS - owner explicitly requested button/menu behavior.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - shared confirmation remains; common CSS; no native confirm.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/menu.html`, `UILib/table_basic.html`, `_Navigation.cshtml` user settings dropdown.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-079-chat-template-actions-menu.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - same test expected to fail before production change.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no new events needed.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
Portal/
├── Models/Shared/ActionsMenuButtonViewModels.cs
├── Views/Shared/_ActionsMenuButton.cshtml
├── Views/Chats/Index.cshtml
├── Views/_ViewImports.cshtml
└── wwwroot/css/style.css

Portal.UiTests/
└── FIX-079-chat-template-actions-menu.cs

docs/
├── Bug-Backlog.md
└── Portal-UI-Conventions.md

UILib/
└── menu.html
```

**Decision on structure**: shared partial/model because the owner requested reusable documentation/name. `Chat Templates` is the first consumer; CSS lives in common `style.css`.

## Phase 0: Research

- Existing dropdown reference: `Portal/Views/Shared/_Navigation.cshtml` `User settings` uses Bootstrap `.dropdown-toggle` and `.dropdown-menu`.
- Existing confirmation reference: `docs/Portal-UI-Conventions.md` and `Portal/Views/Shared/_ConfirmationDialog.cshtml`.
- Prototype reference: `UILib/menu.html` holds the three-dot trigger visual.

## Phase 1: Design

**Data model**: no EF/data model changes; add UI-only `ActionsMenuButtonViewModel` and `ActionsMenuButtonItemViewModel`.

**Contracts**: `_ActionsMenuButton.cshtml` renders a fixed-size trigger with `data-actions-menu-button`; menu items can be links or confirmation-backed POST forms.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: update `FIX-079` to closed only after pre/post UI evidence, build/checks and final commit.

## Constitutional review after Phase 1

PASS - design stays within Razor/Bootstrap/Font Awesome, preserves security and confirmation contracts, and does not touch Database/env.
