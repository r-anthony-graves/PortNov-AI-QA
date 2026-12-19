# Implementation plan: FIX-065 Calendar tabs style

** Branch**: `FIX-065-calendar-tabs-style` | **Date**: 2026-07-15 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FIX-065-calendar-tabs-style/spec.md`

## Summary

Fix the visual style of tabs on `Calendars -> Calendar` so that it matches the `Chat Templates -> Edit template`, and remove the extra `ibox-title` from the mainCalendar/month-view tab. Approach is minimal: local Razor/CSS edit in calendar detail view plus focused Playwright trace.

## Technical context

**Language/version**: C#/.NET 8, Razor, local CSS in view.  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap/INSPINIA, Font Awesome, Microsoft.Playwright.  
**Warehouse**: MS SQL via EF Core only for UI-test seed; schema unchanged.  
**Testing**: xUnit Playwright in `Portal.UiTests`, app build via `dotnet build Portal/Portal.csproj --no-restore`.  
**Target platform**: ASP.NET Core Portal.  
**Type of project**: ASP.NET Core MVC modular monolith.  
**Productivity objectives**: No measurable runtime impact; CSS/Razor-only.  
**Limitations**: Preserve routes, tab href/pane ids, query string sync, month view JS, Database workflow, no new frontend pipeline.  
**Scale/volume**: `Portal/Views/Calendars/Details.cshtml`, `Portal/Views/Calendars/_CalendarMonthTab.cshtml`, one focused UI test and Spec Kit docs.

## Constitutional review

- **Architecture of MVC/Razor**: PASS. Existing Razor view/partial only.
- **BRD Product.Name counted**: PASS. Portal calendar owner UX remains aligned with BRD.
- **Feature Backlog item selected**: PASS. Related `FB-054`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS. `docs/Bug-Backlog.md` item `FIX-065`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. `FIX-065-calendar-tabs-style`.
- **Dedicated git branch created for bugfix**: PASS. Current branch `FIX-065-calendar-tabs-style`.
- **Final commit for bugfix scheduled**: PASS. `fix(FIX-065): calendar-tabs-style`.
- **MVP/US market/out-of-scope checked**: PASS. UI polish only.
- **UI/navigation agreed to plan**: PASS. Owner explicitly requested matching Chat Templates.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS. Existing tabs pattern preserved.
- **UILib examples reviewed for UI/navigation**: PASS. `UILib/tabs.html`, `UILib/tabs_panels.html`.
- **UI tests for UI changes scheduled**: PASS. `Portal.UiTests/FIX-065-calendar-tabs-style.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS. Expected fail before production Razor change.
- **Post-fix UI regression scheduled for bugfix**: PASS. Same filter must pass.
- **Playwright browser-launch contract saved**: PASS. Test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS. No auth/config/data changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE; no schema changes.
- **Database project does not include environment-specific SQL security bindings**: PASS. None added.
- **SSDT/MSBuild check selected correctly**: PASS. App-only build; SSDT not required unless Database changes appear.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS. No new runtime logging; test diagnostics enough.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-065-calendar-tabs-style/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

Portal/Views/Calendars/
├── Details.cshtml
└── _CalendarMonthTab.cshtml

Portal.UiTests/
└── FIX-065-calendar-tabs-style.cs
```

**Decision on structure**: Keep the styling local to calendar detail tabs, mirroring the existing local Chat Templates tab CSS. Remove only the redundant title node from the month-view partial.

## Phase 0: Research

- Existing reference: `Portal/Views/Chats/_EditorTabs.cshtml` uses `rgba(255,255,255,0.7)`, `rgba(255,255,255,0.4)`, `#dce0e7`, and disabled color `#a7b1c2`.
- Calendar detail currently uses darker `#e5e8ed` / `#d5d9e1` / `#aeb6c4` local colors.
- Month view partial contains direct `.calendar-month-surface > .ibox-title`, which causes the visible duplicate `Calendar` heading.

## Phase 1: Design

**Data model**: No data model changes. UI test seeds existing `Calendar` only.

**Contracts**: UI contract only: `#calendar-detail-tabs` computed colors match Chat Template tab colors; `.calendar-month-surface > .ibox-title` absent; existing tab URL mapping remains.

**Quick start/checkout**: See [quickstart.md](./quickstart.md).

**Backlog closeout**: Close `FIX-065` in `docs/Bug-Backlog.md` only after pre/post UI trace, build, no-schema/no-env checks and final commit.

**Agent context**: `AGENTS.md` points to this plan.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| None | Not applicable | Not applicable |
