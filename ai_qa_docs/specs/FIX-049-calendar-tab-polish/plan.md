# Implementation plan: FIX-049 Calendar tab polish

** Branch**: `FIX-049-calendar-tab-polish` | **Date**: 2026-06-24 | ** Specification**: `specs/FIX-049-calendar-tab-polish/spec.md`

## Summary

Correct post-FB054 calendar details UX: Calendar-first default tab, Events label for existing list view, FullCalendar toolbar/time formatting, and concise appointment modal.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, FullCalendar v2, jQuery, Bootstrap/INSPINIA, Portal.UiTests Playwright  
**Warehouse**: existing MS SQL through EF Core; schema unchanged  
**Testing**: `Portal.UiTests` with `UiBrowserLauncher`, targeted `Portal.Tests`/build if touched code requires it  
**Target platform**: ASP.NET Core MVC Portal  
**Limitations**: no new frontend pipeline, no schema changes, preserve owner authorization and FB054 day/more behavior

## Constitutional review

- **Architecture of MVC/Razor**: PASS; only existing Razor/JS/CSS/view model flow changes.
- **BRD Product.Name counted**: PASS; appointment calendar management remains in MVP scope.
- **Feature Backlog item selected**: PASS; related `FB-054`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS; `FIX-049`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS; `FIX-049-calendar-tab-polish`.
- **Dedicated git branch created for bugfix**: PASS; branch created before Bug Backlog/spec/tests/production code changes.
- **Final commit for bugfix scheduled**: PASS; `fix(FIX-049): calendar tab polish`.
- **MVP/US market/out-of-scope checked**: PASS; US time labels, no external calendar/schema changes.
- **UI/navigation agreed to plan**: PASS; owner gave exact corrections.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS; tabs/modal use existing Portal patterns.
- **UILib examples reviewed for UI/navigation**: PASS; `UILib/calendar.html`, `UILib/tabs.html`, `UILib/modal_window.html`.
- **UI tests for UI changes scheduled**: PASS; `Portal.UiTests/FIX-049-calendar-tab-polish.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS; expected fail before production code.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS; tests use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE; no schema changes.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS; no new logging needed.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
Portal/Views/Calendars/Details.cshtml
Portal/Views/Calendars/_CalendarMonthTab.cshtml
Portal/Services/Calendars/CalendarSettingsService.cs
Portal/wwwroot/js/calendar-month.js
Portal/wwwroot/css/style.css
Portal.UiTests/FIX-049-calendar-tab-polish.cs
```

**Decision on structure**: scope limited to existing calendar details view, month partial, JS initialization and UI regression test.

## Phase 0: Research

- FullCalendar v2 toolbar already supports `left`, `center`, `right`; keep `right: 'month,agendaDay'` and `center: 'title'`.
- FullCalendar default `timeFormat` can be overridden; event titles should not duplicate military `HH:mm`.
- Backward compatibility: accept old `tab=month` as Calendar and old `tab=view` as Events.

## Phase 1: Design

**Data model**: no data model changes. `CalendarMonthEventViewModel.DisplayTime` and `FullCalendarTitle` formatting may change.

**Contracts**: UI query contract now maps `tab=calendar` to Calendar default; `tab=events`, old `tab=view`, old `tab=month` remain accepted.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: close `FIX-049` in Bug Backlog after pre/post UI trace, build/tests, and commit.

**Agent context**: update `AGENTS.md` to point to this plan while fix is active.
