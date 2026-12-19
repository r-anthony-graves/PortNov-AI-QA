# Implementation plan: Navigation labels and Dashboard

**Branch**: `FIX-009-navigation-labels-dashboard` | **Date**: 2026-05-17 | **Spec**: [spec.md](spec.md)
**Input**: specification from `specs/FIX-009-navigation-labels-dashboard/spec.md`

## Summary

Correct shared Portal navigation polish: add `Dashboard` to the left menu, rename existing sidebar itemsfor chat templates, sessions/conversations and email/SMS templates, replace them with Font Awesome icons and replace them with agreed classes`/Home/Main` seed placeholder on centered `Dashboard` screen in existing INSPINIA style. Add to production correctionPlaywright reproduction for the current sidebar/home state, then perform minimal Razor editing.

Completed 2026-05-17: `_Navigation.cshtml` now contains `Dashboard`, `Chats and Settings`, `Conversations`, `E-Mail/SMS Templates` with agreed Font Awesome`/Home/Main` shows centered `Dashboard` instead of seed placeholder. Pre-fix UI trace recorded stale ZZXPH10Ztitle; post-fix `FIX_009_navigation_labels_dashboard` passes, adjacent `FIX_008` and `FB-010` sidebar regressions pass.

## Technical Context

**Language/Version**: C# / .NET 8, Razor Views
**Primary Dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap/INSPINIA, Font Awesome, Playwright in `Portal.UiTests`
**Storage**: Database project remains unchanged
**Testing**: `dotnet build Portal/Portal.csproj`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_009_navigation_labels_dashboard`
**Target Platform**: Portal authorized layout/sidebar and `/Home/Main`
**Project Type**: ASP.NET Core MVC/Razor modular monolith
**Performance Goals**: No measurable cost; static Razor labels/icons only.
**Constraints**: Save default route `{controller=Home}/{action=Main}/{id?}`, existing controllers/actions, Identity flow, no new frontend dependencies.
**Scale/Scope**: `Portal/Views/Shared/_Navigation.cshtml`, `Portal/Views/Home/Main.cshtml`, `Portal.UiTests/FIX-009-navigation-labels-dashboard.cs`, Spec Kit docs and adjacent UI-test label references.

## Constitution Check

- **Architecture of MVC/Razor**: The PASS fix remains in existing Razor views.
- **BRD Product.Name counted**: PASS - Portal navigation is part of baseline authorized product UI.
- **Feature Backlog item selected**: PASS - primary `FB-014`, adjacent `FB-005` and `FB-010`.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md`, `FIX-009`, closed 2026-05-17.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-009-navigation-labels-dashboard`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-009-navigation-labels-dashboard`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-009): navigation-labels-dashboard`, stage only fix-related files.
- **MVP/US market/out-of-scope checked**: PASS - usability polish in core Portal UI.
- **UI/navigation agreed to plan**: PASS - user specified labels/icons; Dashboard icon default documented.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - no tabs/confirmation/notifications changes; shared navigation remains in existing pattern.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-009-navigation-labels-dashboard.cs`, readiness `GET http://localhost:64921/Chats`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - test captures stale labels/icons and seed home screen.
- **Post-fix UI regression scheduled for bugfix**: PASS - same test validates renamed labels/icons and Dashboard home.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`, no direct `Chromium.LaunchAsync` in feature test.
- **No accidental complication/distributed components**: PASS - no service/backend/schema work.
- **Security/config/data Rules Complied with**: PASS - static UI text/icon changes only.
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
specs/FIX-009-navigation-labels-dashboard/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

Portal/
├── Views/Home/Main.cshtml
└── Views/Shared/_Navigation.cshtml

Portal.UiTests/
├── FIX-009-navigation-labels-dashboard.cs
├── FIX-008-navbar-minimalize-state.cs
└── FB-010-session-dashboard.cs
```

**Structure Decision**: Keep the fix in shared navigation and home Razor view. Update adjacent UI tests that click the renamed sidebar link so the existing regression suite remains aligned with the new user-facing label.

## Phase 0: Research

- Navigation source -> `_Navigation.cshtml` currently renders `Chat Templates`, `Templates`, `Sessions` with `fa-comments`, `fa-envelope`, `fa-list-alt` and has no `Dashboard` item.
- Home source -> `Home/Main.cshtml` currently renders seed title `INSPINIA .NET Core 3.0 Seed Project`.
- Test impact -> `FB-010-session-dashboard.cs` and `FIX-008-navbar-minimalize-state.cs` click sidebar text `Sessions`; update to `Conversations` after production change.

## Phase 1: Design

**Data model**: No EF/Database schema changes.

**Contracts**: Static UI contract is defined by spec requirements FR-001..FR-005.

**Quickstart/checks**: [quickstart.md](quickstart.md) records pre/post UI commands, build and schema status.

**Agent context**: `AGENTS.md` remains pointed at current `specs/FB-014-send-link-templates/plan.md`; this FIX directory carries bug-specific context.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
