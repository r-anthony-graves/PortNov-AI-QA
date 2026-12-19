# FIX-080 ActionsMenuButton menu polish

** Branch**: `FIX-080-actions-menu-polish` | **Date**: 2026-07-24 | ** Specification**: [spec.md](spec.md)
**Input data**: specification from `/specs/FIX-080-actions-menu-polish/spec.md`

## Summary

Fix visual regression in reusable `ActionsMenuButton`: replace horizontal animation `fadeInRight` with stable `fadeIn`, and paragraphsZZXPH3ZZ/ZZXPH4ZZ lead to one button-based layout contract, saving GET navigation for `Edit` and POST + antiforgery +shared confirmation for `Delete`.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap/INSPINIA, Font Awesome, Playwright  
**Warehouse**: MS SQL via EF Core for UI-test seed only; no schema changes  
**Testing**: xUnit, `Portal.Tests`, `Portal.UiTests` via `UiBrowserLauncher`  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: dropdown open does not create layout shift/scrollbar artifact  
**Limitations**: Preserve existing routes/layout/sidebar/topbar, confirmation dialog, no new frontend pipeline  
**Scale/volume**: shared partial/CSS/docs/UI tests only

## Constitutional review

- **Architecture of MVC/Razor**: PASS is a patch in shared Razor partial and global CSS.
- **BRD Product.Name counted**: PASS – Chat templates management is supported.
- **Feature Backlog item selected**: PASS - related `FB-005`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `FIX-080` in `docs/Bug-Backlog.md`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-080-actions-menu-polish`.
- **Dedicated git branch created for bugfix**: PASS is the current branch of `FIX-080-actions-menu-polish`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-080): actions-menu-polish`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - owner requested exact animation and alignment fix.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - `ActionsMenuButton` and confirmation dialog pattern.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/menu.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-080-actions-menu-polish.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected fail before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE - Database not touched.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no new logging needed.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-080-actions-menu-polish/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Views/Shared/_ActionsMenuButton.cshtml
├── wwwroot/css/style.css
└── Models/Shared/ActionsMenuButtonViewModels.cs

Portal.UiTests/
└── FIX-080-actions-menu-polish.cs
```

**Decision on structure**: fix shared component at source; do not add feature-specific CSS/JS.

## Phase 0: Research

- Existing `ActionsMenuButton` CSS selector only styles direct child anchors/buttons; button nested inside form misses the same layout.
- `fadeInRight` is horizontal animation and can create temporary overflow in table contexts.
- Same visible control type for `Edit` and `Delete` avoids browser default differences.

## Phase 1: Design

**Data model**: no EF/Database data model changes.  
**Contracts**: `ActionsMenuButtonItemViewModel.Url` renders a GET form with a submit button; `FormAction` renders POST form with antiforgery and confirmation attributes where configured.  
**Quick start/checkout**: see `quickstart.md` for pre/post UI commands, backend tests and build checks.  
**Backlog closeout**: not applicable.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
