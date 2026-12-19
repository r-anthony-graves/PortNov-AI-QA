# FIX-081 Chat Template Links actions menu

** Branch**: `FIX-081-chat-link-actions-menu` | **Date**: 2026-07-24 | ** Specification**: [spec.md](spec.md)
**Input data**: specification from `/specs/FIX-081-chat-link-actions-menu/spec.md`

## Summary

Move row-level actions to Links tab from `.chat-link-actions-grid` to reusable `ActionsMenuButton`. Expand the shared item model genericclient-button attributes/disabled/title support to save send/QR/edit modal hooks and POST confirmation forms withoutchat-link-specific branching in the shared partial.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap/INSPINIA, Font Awesome, Playwright
**Warehouse**: MS SQL via EF Core for UI-test seed only; no schema changes
**Testing**: xUnit, `Portal.Tests`, `Portal.UiTests` through `UiBrowserLauncher`
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: reduce row action visual footprint without changing server behavior
**Limitations**: no new frontend pipeline, preserve URL input-group copy/open controls
**Scale/volume**: shared component model/partial, Links tab Razor, UI tests/spec docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - Razor/shared partial change.
- **BRD Product.Name counted**: PASS - supports chat link management.
- **Feature Backlog item selected**: PASS - related `FB-006`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `FIX-081` in `docs/Bug-Backlog.md`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **Dedicated git branch created for bugfix**: PASS - `FIX-081-chat-link-actions-menu`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-081): chat-link-actions-menu`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - owner requested same `ActionsMenuButton`.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - `ActionsMenuButton` and confirmation dialog.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/menu.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-081-chat-link-actions-menu.cs`.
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
├── Models/Shared/ActionsMenuButtonViewModels.cs
├── Views/Shared/_ActionsMenuButton.cshtml
└── Views/Chats/_LinksTab.cshtml

Portal.UiTests/
└── FIX-081-chat-link-actions-menu.cs
```

**Decision on structure**: keep reusable menu behavior in shared component; Links tab only supplies item definitions.

## Phase 0: Research

- Current Links tab actions include JS/modal buttons plus POST forms; shared component needs generic client button support.
- Existing JS uses delegated handlers on `.send-link-open` and `.chat-link-qr-open`, so moving buttons into dropdown preserves behavior if classes/data attributes remain.
- Existing edit modal relies on Bootstrap `data-toggle="modal"` / `data-target`.

## Phase 1: Design

**Data model**: no EF/Database changes. Extend `ActionsMenuButtonItemViewModel` UI model with `CssClass`, `Title`, `IsDisabled`, and generic `Attributes`.
**Contracts**: `Url` -> GET form, `FormAction` -> POST form, no URL/form -> client button.
**Quick start/checkout**: see `quickstart.md`.
**Backlog closeout**: not applicable.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
