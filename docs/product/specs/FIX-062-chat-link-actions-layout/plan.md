# FIX-062 Chat link actions layout

** Branch**: `FIX-062-chat-link-actions-layout` | **Date**: 2026-07-08 | ** Specification**: `specs/FIX-062-chat-link-actions-layout/spec.md`
**Input data**: owner request for `Chat Templates -> Edit chat -> Links` Actions column.

## Summary

Existing chat link Actions cell from icon-only inline buttons into a local 2-column x 3-row equal-widthaction grid with labels, preserving existing icon/color semantics and state-changing form behavior.

## Technical context

**Language/version**: C# / .NET 8, Razor, CSS  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap/INSPINIA, Font Awesome, Playwright UI tests  
**Warehouse**: MS SQL through existing UI test seed only; schema does not change  
**Testing**: xUnit, Playwright via `Portal.UiTests/UiBrowserLauncher.cs`; app build via `dotnet build Portal/Portal.csproj --no-restore`  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: no measurable runtime impact; markup/CSS-only UI fix  
**Limitations**: no new UI framework, no frontend build pipeline, preserve existing routes/data attributes/forms/confirmation dialog  
**Scale/volume**: one Razor partial, local CSS, one dedicated UI regression and Spec Kit docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS; fix stays in existing Razor partial and shared stylesheet.
- **BRD Product.Name counted**: PASS; improves owner-facing chat link management.
- **Feature Backlog item selected**: PASS; related item `FB-006`, adjacent `FB-062`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE for bugfix.
- **Bug Backlog item selected for bugfix**: PASS; `docs/Bug-Backlog.md` item `FIX-062`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS; `FIX-062-chat-link-actions-layout`.
- **Dedicated git branch created for bugfix**: PASS; current branch `FIX-062-chat-link-actions-layout`.
- **Final commit for bugfix scheduled**: PASS; `fix(FIX-062): chat-link-actions-layout`, stage only FIX-062 files.
- **MVP/US market/out-of-scope checked**: PASS; visual usability defect repair only.
- **UI/navigation agreed to plan**: PASS; owner explicitly requested 2 columns x 3 buttons and exact labels.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS; existing tabs/forms/confirmation dialog/notifications retained.
- **UILib examples reviewed for UI/navigation**: PASS; `UILib/buttons.html`.
- **UI tests for UI changes scheduled**: PASS; `Portal.UiTests/FIX-062-chat-link-actions-layout.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS; expected fail before production change on icon-only inline action row.
- **Post-fix UI regression scheduled for bugfix**: PASS; same test passes after fix.
- **Playwright browser-launch contract saved**: PASS; test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS; no secret/config/data changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE; no schema changes.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE; `Database.sqlproj` not touched.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS; no new logs, existing diagnostics remain.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-062-chat-link-actions-layout/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Views/Chats/_LinksTab.cshtml
└── wwwroot/css/style.css

Portal.UiTests/
└── FIX-062-chat-link-actions-layout.cs
```

**Decision on structure**: keep the layout local to Links tab and add minimal CSS classes for the action grid. No controller/service/model changes.

## Phase 0: Research

- `UILib/buttons.html` shows INSPINIA icon+text buttons using existing `btn` + Font Awesome pattern.
- Existing `_LinksTab.cshtml` renders six action controls as inline icon-only buttons; form wrappers for POST actions can remain as grid items.
- Existing shared confirmation behavior supports `data-confirm-form` on buttons; the fix must keep those attributes on the visible buttons.

## Phase 1: Design

**Data model**: No data model changes.

**Contracts**: Existing MVC form/action contract remains unchanged. UI contract adds local `.chat-link-actions-grid` with six labeled controls.

**Quick start/checkout**: See `quickstart.md` for readiness, pre-fix UI fail, build, backend/no-op checks and post-fix UI pass.

**Backlog closeout**: Update `docs/Bug-Backlog.md` item `FIX-062` to `[x]` only after pre/post UI trace, build, relevant tests and Database/env no-change checks.

**Agent context**: `AGENTS.md` points at this plan while the bugfix is active.

## Tracking complexity

No constitution violations.
