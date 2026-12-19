# Implementation plan: Status of navbar-minimalize

**Branch**: `FIX-008-navbar-minimalize-state` | **Date**: 2026-05-17 | **Spec**: [spec.md](spec.md)
**Input**: specification from `specs/FIX-008-navbar-minimalize-state/spec.md`

## Summary

Fix shared Portal navigation behavior: Click `.navbar-minimalize` must save state to existing localStorage key`collapse_menu`, loaded pages should use the saved collapsed state, and the icon inside the topbar button should be used.switch between `fa-toggle-left` for concealment and `fa-toggle-right` for display. Add Playwright Reproduction before production.Then make minimal changes to `script.js` and `_TopNavbar.cshtml`.

Completed 2026-05-17: `.navbar-minimalize` now writes `collapse_menu=on/off`, icon synchronized to load/click, `_TopNavbar.cshtml` starts with `fa-toggle-left`.Pre-fix UI trace recorded lost collapsed state after `/Chats -> /ChatSessions`; post-fix UI regression passes after refreshThe existing compose runtime.

## Technical Context

**Language/Version**: C# / .NET 8, Razor Views, jQuery/INSPINIA JS
**Primary Dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap/INSPINIA, Font Awesome, Playwright in `Portal.UiTests`
**Storage**: Database project does not change; browser localStorage only
**Testing**: `dotnet build Portal/Portal.csproj`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_008_navbar_minimalize_state`
**Target Platform**: Portal authorized layout/topbar/sidebar
**Project Type**: ASP.NET Core MVC/Razor modular monolith
**Performance Goals**: No measurable cost; only class/icon/localStorage updates on page load and click.
**Constraints**: Save default route `{controller=Home}/{action=Main}/{id?}`, existing layout/sidebar/topbar, no new frontend dependencies, keep `collapse_menu` compatibility with existing `skin.config.js`.
**Scale/Scope**: `Portal/Views/Shared/_TopNavbar.cshtml`, `Portal/wwwroot/js/script.js`, `Portal.UiTests/FIX-008-navbar-minimalize-state.cs`, Spec Kit docs.

## Constitution Check

- **Architecture of MVC/Razor**: The PASS fix remains in the existing Razor/shared JS.
- **BRD Product.Name counted**: PASS - Portal navigation is part of baseline authorized product UI.
- **Feature Backlog item selected**: PASS - `ZFB-014: Sending links to customers' as current sidebar/navigation context.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md`, `FIX-008`, closed 2026-05-17.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-008-navbar-minimalize-state`.
- **MVP/US market/out-of-scope checked**: PASS - usability regression in core Portal UI.
- **UI/navigation agreed to plan**: PASS - user specified icon classes and persistence expectation.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - no tabs/confirmation/notifications changes; shared chrome remains INSPINIA/Font Awesome.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-008-navbar-minimalize-state.cs`, readiness `GET http://localhost:64921/Chats`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - test captures lost `mini-navbar` after sidebar navigation.
- **Post-fix UI regression scheduled for bugfix**: PASS - same test validates persistence and icon classes.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`, no direct `Chromium.LaunchAsync` in feature test.
- **No accidental complication/distributed components**: PASS - no service/backend/schema work.
- **Security/config/data Rules Complied with**: PASS - localStorage contains only UI preference, no PII.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no server logging required; UI diagnostics planned.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

```text
specs/FIX-008-navbar-minimalize-state/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── navbar-minimalize-contract.md
└── tasks.md

Portal/
├── Views/Shared/_TopNavbar.cshtml
└── wwwroot/js/script.js

Portal.UiTests/
└── FIX-008-navbar-minimalize-state.cs
```

**Structure Decision**: Keep the fix in the existing INSPINIA shared JS and topbar partial. Do not introduce server-side profile settings because the existing theme already owns `collapse_menu` in localStorage.

## Phase 0: Research

- Root cause -> `script.js` restores `collapse_menu=on` on page load but `.navbar-minimalize` click does not set `collapse_menu`.
- Icon strategy -> `_TopNavbar.cshtml` starts with `fa-bars`; replace with `fa-toggle-left`, then shared JS updates to `fa-toggle-right` when `body.mini-navbar` is active.
- Compatibility -> Keep key name `collapse_menu` so `skin.config.js` and existing user preferences remain compatible.

## Phase 1: Design

**Data model**: [data-model.md](data-model.md) confirms no EF/Database schema changes.

**Contracts**: [navbar-minimalize-contract.md](contracts/navbar-minimalize-contract.md) defines localStorage state, body class and icon class behavior.

**Quickstart/checks**: [quickstart.md](quickstart.md) records pre/post UI commands, build and schema status.

**Agent context**: `AGENTS.md` remains pointed at current `specs/FB-014-send-link-templates/plan.md`; this FIX directory carries the bug-specific context.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
