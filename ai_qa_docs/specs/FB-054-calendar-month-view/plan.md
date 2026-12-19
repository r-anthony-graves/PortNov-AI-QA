# Implementation plan: FB-054 Month view for appointments in Calendars

** Branch**: `FB-054-calendar-month-view` | **Date**: 2026-06-24 | ** Specification**: `specs/FB-054-calendar-month-view/spec.md`
**Input data**: specification from `specs/FB-054-calendar-month-view/spec.md`

## Summary

Add tab `Month` to an existing `Calendars -> Details` page so that the calendar owner sees appointments in read-onlyMonthly submission by reference `UILib/calendar.html` (Z`App Views -> Calendar`, block `Striped Table` / FullCalendar). The submission shoulduse existing `CalendarEvent` data, owner-scoped access, calendar-local date/time, local static assets withoutnew frontend framework/packageZ manager/build pipeline, read-only details modal by appointment click and `+N more` transition to `Day`View the same calendar control.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, jQuery, Bootstrap modal, existing Portal ZZXPH0ZZ/ZZXPH1ZZ, local static assets FullCalendar from ZZXPH2Z
**Warehouse**: MS SQL via EF Core for existing ZZXPH0ZZ/ZZXPH1ZZ; schema is managed by the `Database` project, but no schema diff is planned for this feature
**Testing**: `dotnet build Portal.sln --no-restore`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB054"|CalendarMonth"; after readiness `GET http://localhost:64921/Chats` launch `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB054"
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: month/day navigation and rendering should complete under 2 seconds in local test conditions for covered appointment volumes; query data by selected calendar/month range, not by all owner events
**Limitations**: save route/layout/sidebar/topbar/Identity flow; no Database schema changes, no EF migrations, no ZZXPH1Z booking changes, noexternal calendar sync, no npm/CDN/new pipeline, no drag/drop/edit/cancel actions in Month/Day control; notes only in owner-scopedetails modal
**Scale/volume**: Portal Calendars detail UI, Calendars view models/service projection, local static calendar assets/styles/scripts, Portal.Tests coverage, Portal.UiTests coverage, Spec Kit artifacts

## Constitutional review

GATE: passed to Phase 0 research. Repeated after Phase 1 design; no new violations found *

- **Architecture of MVC/Razor**: PASS implementation remains in `Portal` MVC/Razor, existing `CalendarsController`, service/view model layer and Razor partials.
- **BRD Product.Name counted**: PASS supports `docs/Product.Name-BRD.md` sections 3.2, 4, 5.4, ZZXPH1ZZ/ZZXPH2ZZ and section 7; Google Calendar remains out of scope on section 10.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-054: Month view for appointments in Calendars'.
- **Feature Backlog Closeout Planned**: PASS - after successful implementation and validation, update only item `FB-054` from `[ ]` to `[x]` until final commit; at blocker, leave open and describe blocker.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not a bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `specs/FB-054-calendar-month-view`, branch `FB-054-calendar-month-view`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS improves MVP appointment visibility for US SMB owners; does not add post-MVP integrations/reminders/payments/compliance-heavy flows.
- **UI/navigation agreed to plan**: PASS - spec clarifications 2026-06-24 choose `Month` tab, read-only modal on appointment click, and `+N more` switch to `Day` view.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - use existing `wrapper wrapper-content`, `ibox`, Bootstrap tabs/grid/modal/table styles and Font Awesome icons where needed.
- **Portal UI Conventions Complied with**: PASS - tabs use one stable `ul.nav.nav-tabs` and `.tab-content`; URL sync uses query params without extra history entries; no new destructive actions/notifications.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/calendar.html`, `UILib/tabs.html`, `UILib/table_basic.html`, `UILib/modal_window.html`, plus `docs/Portal-UI-Conventions.md`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-054-calendar-month-view.cs`; readiness check `GET http://localhost:64921/Chats`; compose fallback `docker compose -f Util/docker-compose.yml up --build -d`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - planned UI tests must use `Portal.UiTests/UiBrowserLauncher.cs`; no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no new service, queue, external API, or distributed runtime component; FullCalendar is a local static UI asset from approved UILib reference.
- **Security/config/data Rules Complied with**: PASS - owner-scoped query, no PII-heavy notes in cells/logs, no state-changing actions.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new env variables, secrets, external connections.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes; verify no `Database`/migration changes are introduced.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - no new business settings/tariffs/limits.
- **Schema sync with remote target database planned**: NOT APPLICABLE - no schema sync required.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE - existing EF models reused without schema changes.
- **Logging and error handling planned**: PASS - log only safe ids/reason codes for data load failures; invalid query falls back without crash.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - no runtime orchestration/debug panel changes.
- **Tests/tests added or scheduled**: PASS - backend model/service tests and Playwright UI tests are planned.
- **Documentation and specifications in Russian**: PASS - Spec Kit artifacts are authored in Russian with code identifiers in English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-054-calendar-month-view/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── calendar-month-view.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── CalendarsController.cs
├── Services/Calendars/
│   └── CalendarSettingsService.cs
├── Models/Calendars/
│   └── CalendarViewModels.cs
├── Views/Calendars/
│   ├── Details.cshtml
│   ├── _CalendarViewTab.cshtml
│   └── _CalendarMonthTab.cshtml        # new
├── wwwroot/
│   ├── css/style.css                    # calendar-specific classes if not already centralized
│   ├── js/                              # calendar init script if not kept view-local
│   └── lib/fullcalendar/                # local static assets copied from UILib only if needed
│
Portal.Tests/
└── Calendars/
    └── FB054_CalendarMonthViewTests.cs  # new/updated

Portal.UiTests/
└── FB-054-calendar-month-view.cs        # new
```

**Decision on structure**: Only Portal Calendars detail surface, existing calendar service/view models, static UI assets/styles/scripts, and tests are affected. `Database`, ChatWebApp and prompt/runtime projects remain unchanged.

## Phase 0: Research

Research completed in `specs/FB-054-calendar-month-view/research.md`.

- Calendar control choice resolved: adapt `UILib/calendar.html` FullCalendar pattern using local static assets and read-only settings.
- Data loading resolved: project owner-scoped calendar events from existing `CalendarEvent` records by selected month/date range using calendar-local fields.
- Overflow resolved: use first 3 visible events and `+N more`; click switches the same control to `Day` view for selected date.
- Details resolved: Bootstrap/INSPINIA read-only modal shows date/time/title/source/status and notes only inside modal.
- Database uncertainty resolved: no schema or Database project change required.

## Phase 1: Design

**Data model**: documented in `specs/FB-054-calendar-month-view/data-model.md`. Add view models only: `CalendarMonthViewModel`, `CalendarMonthEventViewModel`, and request parsing for `month`, `calendarView`, `date`. Reuse existing `Calendar`/`CalendarEvent` EF entities.

** Contracts**: documented in `specs/FB-054-calendar-month-view/contracts/calendar-month-view.md`. Extend existing Details route contract with `tab=month`, `month=YYYY-MM`, `calendarView=month|day`, `date=YYYY-MM-DD`; add client contract for FullCalendar init, read-only event click modal and `+N more` day-view switch.

**Quick start/checkout**: documented in `specs/FB-054-calendar-month-view/quickstart.md`. Includes build, backend tests, UI readiness, compose fallback, Playwright runsettings/filter, Database no-diff check, `.env.example` no-change check and backlog closeout.

**Backlog closeout**: after successful implementation and verification, update only `docs/Feature-Backlog.md` item `FB-054` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and document blocker/residual risk.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to reference `specs/FB-054-calendar-month-view/plan.md`.

## Post-Design Constitution Check

- PASS - design remains MVC/Razor and reuses existing Portal tab/modal/static asset conventions.
- PASS - owner-scoped data flow and PII restriction are explicit in data model and contract.
- PASS - UI tests and backend tests are planned with the project-standard readiness and `UiBrowserLauncher` requirements.
- PASS - no schema, `.env`, external service, build pipeline, or distributed component changes are introduced.
- PASS - backlog closeout and documentation artifacts are planned.

## Tracking complexity

There are no violations of the Constitution or agreed exceptions.
