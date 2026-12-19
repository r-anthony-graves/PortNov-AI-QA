# FIX-066 Calendar Public Link Sync tab

** Branch**: `FIX-066-calendar-public-link-sync-tab` | **Date**: 2026-07-15 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FIX-066-calendar-public-link-sync-tab/spec.md`

## Summary

Transfer the existing `Public Link` block from `Calendars -> Calendar -> Settings` to a separate tab `Sync`, retaining the current calendar visual styletabs, forms, data-test ids, confirmation dialogs, notifications, POST routes and public ICS behavior. ApproachRazor partial split plus `tab=sync` normalization/redirect targets and focused Playwright trace.

## Technical context

**Language/version**: C# / .NET 8, Razor, local tab JavaScript.  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Bootstrap/INSPINIA, Font Awesome, Microsoft.Playwright.  
**Warehouse**: MS SQL via EF Core only for existing UI-test seed; schema unchanged.  
**Testing**: xUnit Playwright in `Portal.UiTests`, app build via `dotnet build Portal/Portal.csproj --no-restore`.  
**Target platform**: ASP.NET Core Portal.  
**Type of project**: ASP.NET Core MVC modular monolith.  
**Productivity objectives**: No measurable runtime impact; moving markup between tabs only.  
**Limitations**: Preserve routes/form names/data-test ids, tab href/pane ids for existing tabs, Database workflow, no new frontend pipeline.  
**Scale/volume**: `Portal/Views/Calendars/Details.cshtml`, `Portal/Views/Calendars/_CalendarSettingsTab.cshtml`, new `Portal/Views/Calendars/_CalendarSyncTab.cshtml`, tab target handling in calendar controller/service, one focused UI test and Spec Kit docs.

## Constitutional review

- **Architecture of MVC/Razor**: PASS. Existing Razor view/partial and controller redirect targets only.
- **BRD Product.Name counted**: PASS. Portal calendar owner sync UX remains aligned with BRD.
- **Feature Backlog item selected**: PASS. Related `FB-058`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS. `docs/Bug-Backlog.md` item `FIX-066`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. `FIX-066-calendar-public-link-sync-tab`.
- **Dedicated git branch created for bugfix**: PASS. Current branch `FIX-066-calendar-public-link-sync-tab`.
- **Final commit for bugfix scheduled**: PASS. `fix(FIX-066): calendar-public-link-sync-tab`.
- **MVP/US market/out-of-scope checked**: PASS. UI placement only.
- **UI/navigation agreed to plan**: PASS. Owner explicitly requested separate `Sync` tab.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS. Existing tabs pattern preserved.
- **UILib examples reviewed for UI/navigation**: PASS. `UILib/tabs.html`, `UILib/tabs_panels.html`.
- **UI tests for UI changes scheduled**: PASS. `Portal.UiTests/FIX-066-calendar-public-link-sync-tab.cs`.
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
- **Logging and error handling planned**: PASS. No new runtime logging.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-066-calendar-public-link-sync-tab/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

Portal/Views/Calendars/
├── Details.cshtml
├── _CalendarSettingsTab.cshtml
└── _CalendarSyncTab.cshtml

Portal/Controllers/
└── CalendarsController.cs

Portal/Services/Calendars/
└── CalendarSettingsService.cs

Portal.UiTests/
└── FIX-066-calendar-public-link-sync-tab.cs
```

**Decision on structure**: Keep the Public Link block markup intact but move it to a dedicated local partial. Settings keeps calendar settings/excluded dates/archive controls. Controller/service changes only recognize `sync` as a tab and redirect Public Link operations to it.

## Phase 0: Research

- Existing reference: `Portal/Views/Calendars/Details.cshtml` uses local tab CSS from `FIX-065`.
- Existing `Public Link` markup is currently in `Portal/Views/Calendars/_CalendarSettingsTab.cshtml` with FB-058 data-test ids.
- Public Link POST actions currently redirect/render `tab=settings`; they must target `sync`.
- `CalendarSettingsService.NormalizeTab` currently supports `settings`, `add`, `events/view`, default `calendar`; add `sync`.

## Phase 1: Design

**Data model**: No data model changes. UI test seeds existing `Calendar` only.

**Contracts**: UI contract only: `#calendar-detail-tabs` includes `Sync`; `#calendar-sync-tab` contains `[data-testid='fb058-public-link-block']`; `#calendar-settings-tab` does not; query-string `tab=sync` activates Sync.

**Quick start/checkout**: See [quickstart.md](./quickstart.md).

**Backlog closeout**: Close `FIX-066` in `docs/Bug-Backlog.md` only after pre/post UI trace, build, adjacent FB-058 check, no-schema/no-env checks and final commit.

**Agent context**: `AGENTS.md` points to this plan.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| None | Not applicable | Not applicable |
