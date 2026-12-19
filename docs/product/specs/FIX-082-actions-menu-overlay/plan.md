# FIX-082 ActionsMenuButton dropdown overlay

** Branch**: `FIX-082-actions-menu-overlay` | **Date**: 2026-07-24 | ** Specification**: [spec.md](spec.md)
**Input data**: specification from `/specs/FIX-082-actions-menu-overlay/spec.md`

## Summary

Make `ActionsMenuButton` overlay-style dropdown: when you open, transfer the menu node from the table container to `body`.Position `fixed` relative to trigger, hold z-index above page content, and return the menu tostarting point. clipping/scrollbar artifact without changing existing actions/forms.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap/INSPINIA, jQuery, Font Awesome, Playwright
**Warehouse**: unaffected
**Testing**: xUnit, `Portal.UiTests` through `UiBrowserLauncher`, focused `Portal.Tests` where relevant
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: one lightweight delegated handler; no per-row initialization loops
**Limitations**: no new frontend framework/pipeline, preserve Bootstrap dropdown semantics and existing menu item DOM
**Scale/volume**: shared menu partial markup, common CSS/JS, UI tests/spec docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - shared partial/common static assets.
- **BRD Product.Name counted**: PASS - supports existing chat template/link management.
- **Feature Backlog item selected**: PASS - related `FB-005` and `FB-006`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `FIX-082` in `docs/Bug-Backlog.md`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-082-actions-menu-overlay`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-082-actions-menu-overlay`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-082): actions-menu-overlay`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - owner requested menu outside table view.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - update `ActionsMenuButton` convention.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/menu.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-082-actions-menu-overlay.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no new logs needed.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
Portal/
├── Views/Shared/_ActionsMenuButton.cshtml
└── wwwroot/
    ├── css/style.css
    └── js/script.js

Portal.UiTests/
└── FIX-082-actions-menu-overlay.cs
```

**Decision on structure**: keep overlay behavior shared because the bug is component-level, not Links-specific.

## Phase 0: Research

- Bootstrap dropdown menu is currently rendered inside the `.dropdown.actions-menu-button` wrapper, which can live inside `.table-responsive`.
- Moving the existing menu element preserves delegated click handlers, forms and antiforgery inputs.
- Common `script.js` is already loaded on Portal pages and is the right place for shared component behavior.

## Phase 1: Design

**Data model**: no EF/Database changes.
**Contracts**: `ActionsMenuButton` markup adds explicit overlay marker; JS handles `show.bs.dropdown`, `shown.bs.dropdown`, `hide.bs.dropdown`, `hidden.bs.dropdown`, viewport scroll/resize reposition and cleanup.
**Quick start/checkout**: see `quickstart.md`.
**Backlog closeout**: not applicable.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
