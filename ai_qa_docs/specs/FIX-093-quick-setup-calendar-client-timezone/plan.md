# FIX-093 Quick Setup calendar client timezone

** Branch**: `FIX-093-quick-setup-calendar-client-timezone` | **Date**: 2026-08-14 | ** Specification**: `specs/FIX-093-quick-setup-calendar-client-timezone/spec.md`  
**Input data**: bug report from owner manual scheduling test and read-only DB/code analysis.

## Summary

Quick Setup currently creates event calendars using the server-local default calendar model, which becomes `Etc/UTC` in docker. The fix captures the Portal browser timezone through the existing local-time helper, stores a validated timezone on `QuickSetupConversation`, and applies it when Quick Setup finalizes a calendar.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Playwright .NET  
**Warehouse**: MS SQL through EF Core; schema source of truth is `Database` project.  
**Testing**: xUnit/FluentAssertions in `Portal.Tests`, Playwright in `Portal.UiTests`.  
**Target platform**: ASP.NET Core MVC web application.  
**Type of project**: ASP.NET Core MVC modular monolith.  
**Productivity objectives**: no special goals; one nullable scalar stored on existing conversation row.  
**Limitations**: preserve Quick Setup flow, selected/custom template mechanics, public link defaults, and manual calendar settings.  
**Scale/volume**: small Quick Setup data contract/schema update, finalizer behavior, focused tests.

## Constitutional review

- **Architecture of MVC/Razor**: PASS; controller/view model/static JS/service boundaries remain existing.
- **BRD Product.Name counted**: PASS; fixes MVP Quick Setup scheduling correctness.
- **Feature Backlog item selected**: PASS; related to closed `FB-071: Quick Setup agent`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE for bugfix.
- **Bug Backlog item selected for bugfix**: PASS; `docs/Bug-Backlog.md` item `FIX-093`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS; `FIX-093-quick-setup-calendar-client-timezone`.
- **Dedicated git branch created for bugfix**: PASS; current branch `FIX-093-quick-setup-calendar-client-timezone`.
- **Final commit for bugfix scheduled**: PASS; `fix(FIX-093): quick setup calendar client timezone`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS; no visible UI changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS; no layout/styling change.
- **Portal UI Conventions Complied with**: PASS; no tabs/modal/notification changes.
- **UILib examples reviewed for UI/navigation**: PASS; `UILib/chat_view.html` remains the existing reference.
- **UI tests for UI changes scheduled**: PASS; `Portal.UiTests/FIX-093-quick-setup-calendar-client-timezone.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS; failing FIX-093 UI run before production changes.
- **Post-fix UI regression scheduled for bugfix**: PASS; same test after implementation.
- **Playwright browser-launch contract saved**: PASS; use `UiBrowserLauncher`, browser context provides timezone.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: PASS.
- **Database project does not include environment-specific SQL security bindings**: PASS.
- **SSDT/MSBuild check selected correctly**: PASS; SSDT MSBuild planned if available because Database changes.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: PASS; additive nullable column, remote sync requires owner action/approval.
- **EF Core Models and Database Project aligned**: PASS planned.
- **Logging and error handling planned**: PASS.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
Portal/
├── Controllers/QuickSetupController.cs
├── Data/ApplicationDbContext.cs
├── Models/QuickSetup/
├── Services/QuickSetup/
└── wwwroot/js/quick-setup.js

Database/
└── dbo/Tables/QuickSetupConversations.sql

Portal.Tests/
└── QuickSetup/FB071_QuickSetupArtifactFinalizerTests.cs

Portal.UiTests/
└── FIX-093-quick-setup-calendar-client-timezone.cs
```

**Decision on structure**: reuse existing Quick Setup boundaries and add one conversation-scoped timezone field.

## Phase 0: Research

- Existing `PortalLocalTime.getBrowserTimeContext()` already returns browser timezone and offset.
- Existing Quick Setup POSTs are JSON fetch calls from `quick-setup.js`.
- Existing finalizer creates calendar through `CalendarSettingsService.BuildCreateModel()` and only overrides `Name`.
- Existing calendar runtime accepts IANA browser timezone ids such as `America/Los_Angeles`.

## Phase 1: Design

**Data model**: add nullable `QuickSetupConversation.ClientTimeZoneId` max length 100; no migration files.

**Contracts**: add optional `BrowserTimeZoneId` to Quick Setup JSON requests; controller validates and stores it before selected/custom/calendar/confirm actions use the conversation.

**Quick start/checkout**: focused backend Quick Setup tests, FIX-093 Playwright test with `TimezoneId=America/Los_Angeles`, Portal build, UI test build, SSDT/MSBuild if available, no env-template changes.

**Backlog closeout**: Bug Backlog `FIX-093` closes only after pre/post UI trace, backend tests and build/schema checks.

**Agent context**: update `AGENTS.md` to point to this plan while FIX-093 is active.
