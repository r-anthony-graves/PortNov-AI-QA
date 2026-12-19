# FIX-067 Usage summary card heights

** Branch**: `FIX-067-usage-summary-card-heights` | **Date**: 2026-07-20 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FIX-067-usage-summary-card-heights/spec.md`

## Summary

Align the top three `ibox` cards on `Usage & Limits`: `Current plan`, `Current period`, `Email notifications`. Minimum approach: addlocal classes in `Portal/Views/Usage/Index.cshtml`, style them as a flex-wrapped equal-height summary row in `Portal/wwwroot/css/style.css`, and cover withfocused Playwright geometry test.

## Technical context

**Language/version**: C# / .NET 8, Razor, CSS.  
**Basic dependencies**: ASP.NET Core MVC, Bootstrap/INSPINIA, Font Awesome, Microsoft.Playwright.  
**Warehouse**: MS SQL through existing Usage services only for UI test seed; schema unchanged.  
**Testing**: xUnit Playwright in `Portal.UiTests`; app build via `dotnet build Portal/Portal.csproj --no-restore`.  
**Target platform**: ASP.NET Core Portal.  
**Type of project**: ASP.NET Core MVC modular monolith.  
**Productivity objectives**: no measurable runtime impact; CSS-only layout stretch.  
**Limitations**: preserve `/Usage` route, forms, data-test ids, Usage backend behavior, Database workflow, no new frontend pipeline.  
**Scale/volume**: `Portal/Views/Usage/Index.cshtml`, `Portal/wwwroot/css/style.css`, `Portal.UiTests/FIX-067-usage-summary-card-heights.cs`, Spec Kit docs/backlog.

## Constitutional review

- **Architecture of MVC/Razor**: PASS. Razor/CSS-only layout polish.
- **BRD Product.Name counted**: PASS. Usage visibility remains customer-facing MVP account transparency.
- **Feature Backlog item selected**: PASS. Related `FB-032`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS. `docs/Bug-Backlog.md` item `FIX-067`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. `FIX-067-usage-summary-card-heights`.
- **Dedicated git branch created for bugfix**: PASS. Current branch `FIX-067-usage-summary-card-heights`.
- **Final commit for bugfix scheduled**: PASS. `fix(FIX-067): usage summary card heights`.
- **MVP/US market/out-of-scope checked**: PASS. UI polish for existing MVP page only.
- **UI/navigation agreed to plan**: PASS. Owner explicitly requested equal-height cards.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS. Existing forms/notifications unchanged.
- **UILib examples reviewed for UI/navigation**: PASS. `UILib/metrics.html`, `UILib/widgets.html`.
- **UI tests for UI changes scheduled**: PASS. `Portal.UiTests/FIX-067-usage-summary-card-heights.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS. Expected fail before Razor/CSS production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS. Same filter must pass.
- **Playwright browser-launch contract saved**: PASS. Test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS. No auth/config/data changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE; no schema changes.
- **Database project does not include environment-specific SQL security bindings**: PASS. None added.
- **SSDT/MSBuild check selected correctly**: PASS. App-only build; SSDT not required.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS. No new runtime logging needed.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-067-usage-summary-card-heights/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

Portal/Views/Usage/
└── Index.cshtml

Portal/wwwroot/css/
└── style.css

Portal.UiTests/
└── FIX-067-usage-summary-card-heights.cs
```

**Decision on structure**: keep layout rules in existing global CSS file near other Portal-local card layout helpers; mark only the Usage summary row/cards in the Razor view.

## Phase 0: Research

- Existing `/Usage` summary cards are separate Bootstrap columns with ordinary `ibox` height, so their total height follows content height.
- Existing `chat-template-quota-row` already uses the local flex-row/equal-height pattern for `ibox` cards in `Portal/wwwroot/css/style.css`; reuse this approach with Usage-specific classes.
- `UILib/metrics.html` and `UILib/widgets.html` confirm compact metrics/widgets should keep cards visually aligned.

## Phase 1: Design

**Data model**: no data model changes. UI test seeds existing `Plan`, `PlanLimit`, `PlanCapability`, `QuotaUsageCounter`, `UsageLimitDisplaySetting` and confirmed user state only.

**Contracts**: UI contract only: the three `ibox` cards titled `Current plan`, `Current period`, `Email notifications` on `/Usage` have equal desktop bounding-box heights and do not introduce mobile horizontal overflow.

**Quick start/checkout**: See [quickstart.md](./quickstart.md).

**Backlog closeout**: Close `FIX-067` in `docs/Bug-Backlog.md` only after pre/post UI trace, app build, browser-launch scan, no-schema/no-env checks and final commit.

**Agent context**: `AGENTS.md` points to this plan.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| None | Not applicable | Not applicable |
