# FIX-059 wrapper content width

** Branch**: `FIX-059-wrapper-content-width` | **Date**: 2026-07-06 | ** Specification**: `specs/FIX-059-wrapper-content-width/spec.md`
**Input data**: specification from `specs/FIX-059-wrapper-content-width/spec.md`

## Summary

Limit shared Portal content area `.wrapper-content` to a maximum of 1600px and center it inside `#page-wrapper` on a wide desktopviewport. Approach: Add focused Playwright regression, then make CSS-only fix to `Portal/wwwroot/css/style.css` without changing RazorViews, routing, Database schema or frontend pipeline.

## Technical context

**Language/version**: C# / .NET 8, Razor Views, CSS  
**Basic dependencies**: ASP.NET Core MVC, Bootstrap/INSPINIA, Font Awesome, Microsoft.Playwright  
**Warehouse**: Not affected.  
**Testing**: `Portal.UiTests/FIX-059-wrapper-content-width.cs`, `dotnet build Portal/Portal.csproj --no-restore`  
**Target platform**: ASP.NET Core MVC Portal  
**Type of project**: CSS-only shared layout bugfix  
**Productivity objectives**: No special requirements  
**Limitations**: Do not change sidebar/topbar/footer, do not add dependencies, do not change Database, save mobile responsiveness  
**Scale/volume**: `docs/Bug-Backlog.md`, `specs/FIX-059-wrapper-content-width/*`, one UI test, shared CSS

## Constitutional review

- **Architecture of MVC/Razor**: PASS - shared layout classes remain intact.
- **BRD Product.Name counted**: PASS - improves Portal operator usability.
- **Feature Backlog item selected**: NOT APPLICABLE - bugfix; related UI context `FB-061`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-059`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-059-wrapper-content-width`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-059-wrapper-content-width`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-059): wrapper content width`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - owner explicitly specified 1600px cap and centered content.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - shared `wrapper wrapper-content` convention retained.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/layouts.html`, `UILib/empty_page.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-059-wrapper-content-width.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected failing width assertion before CSS fix.
- **Post-fix UI regression scheduled for bugfix**: PASS - same filter after CSS fix.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Database project does not include environment-specific SQL security bindings**: NOT APPLICABLE.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE - no Database/full-solution schema change.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no runtime logging change; UI test captures diagnostics.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-059-wrapper-content-width/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

Portal.UiTests/
└── FIX-059-wrapper-content-width.cs

Portal/wwwroot/css/
└── style.css
```

**Decision on structure**: Use one shared CSS rule for `.wrapper-content` because all affected Portal pages already use this shell.

## Phase 0: Research

- Existing Portal pages use `div.wrapper.wrapper-content`.
- Existing `#page-wrapper` owns sidebar-aware width; content cap should apply inside it.
- `UILib/layouts.html` and `UILib/empty_page.html` confirm current INSPINIA shell pattern.
- No Database, EF, controller or Razor route changes are required.

## Phase 1: Design

**Data model**: No.

**Contracts**: UI layout contract: `.wrapper-content` rendered width <= 1600px on wide viewport and centered within `#page-wrapper` content bounds; no horizontal overflow on mobile.

**Quick start/checkout**: See `quickstart.md` for pre/post UI command, build command and evidence.

**Backlog closeout**: Update `docs/Bug-Backlog.md` item `FIX-059` only after pre/post UI trace, build, observability/security check and final commit plan are complete.

## Tracking complexity

There are no agreed violations of the Constitution.
