# FIX-041 Calendar natural date server validation

** Branch**: `FIX-041-calendar-natural-date-server-validation` | **Date**: 2026-06-18 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FIX-041-calendar-natural-date-server-validation/spec.md`

**Note**: This plan is created by `/speckit.fix` for owner-approved recommendations.

## Summary

Correct appointment parser so that common US month-name dates (`July 3 at 1pm`, `Jul 3rd, 2026 13:00`) deterministically resolved to`LocalDate`, then existing coordinator/booking services perform availability and event creation. Tighten generic prompt guardrail:Provider shall not invent availability/booking verdicts unless server validation supplied them.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Playwright UI tests  
**Warehouse**: MS SQL via EF Core; FIX-041 does not change Database project  
**Testing**: xUnit/FluentAssertions in `Portal.Tests`; Playwright in `Portal.UiTests`  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith + ChatWebApp runtime  
**Productivity objectives**: parsing remains in-memory over bounded current session transcript  
**Limitations**: keep existing ChatWebApp UI, calendar schema, coordinator contract and LLM/coordinator split from FIX-039/FIX-040  
**Scale/volume**: parser behavior, prompt guardrail, backend regressions, one UI regression, process docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS, no new app boundary.
- **BRD Product.Name counted**: PASS, fixes appointment automation.
- **Feature Backlog item selected**: PASS, related `FB-047` and `FB-027`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE for bugfix.
- **Bug Backlog item selected for bugfix**: PASS, `docs/Bug-Backlog.md` item `FIX-041`, status open.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-041-calendar-natural-date-server-validation`.
- **Dedicated git branch created for bugfix**: PASS, current branch `FIX-041-calendar-natural-date-server-validation`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-041): calendar-natural-date-server-validation`, stage only FIX-041 files.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, no visible UI/layout changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS, unchanged.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE, no UI component/layout changes.
- **UI tests for UI changes scheduled**: PASS, bugfix UI regression in `Portal.UiTests/FIX-041-calendar-natural-date-server-validation.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, filter `FullyQualifiedName~FIX_041_calendar_natural_date_server_validation`, expected fail before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS, same filter should pass.
- **Playwright browser-launch contract saved**: PASS, use `Portal.UiTests/UiBrowserLauncher.cs`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE, no schema change.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS, no new raw transcript logging.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-041-calendar-natural-date-server-validation/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Services/Calendars/AppointmentRequestParser.cs
Portal/Services/ChatAi/ChatPromptBuilder.cs
Portal.Tests/ChatAi/FIX041_CalendarNaturalDateServerValidationTests.cs
Portal.UiTests/FIX-041-calendar-natural-date-server-validation.cs
```

**Decision on structure**: keep the fix localized to calendar parser/prompt behavior and tests; no controller/view/schema changes.

## Phase 0: Research

- Existing parser supports `today`, `tomorrow`, ISO, slash dates and weekdays, but not English month names.
- Existing coordinator is correct deterministic boundary once parser returns complete service/date/time.
- Existing prompt says server validates final event creation but does not explicitly prohibit provider from claiming that it checked availability when no server-authored result exists.

## Phase 1: Design

**Data model**: no data model changes.

**Contracts**: `IAppointmentRequestParser.Parse` signature remains unchanged; behavior adds month-name date parsing and date-only classification support.

**Quick start/checkout**: [quickstart.md](./quickstart.md) records pre-fix UI fail, backend tests, build, no-schema/no-env checks and post-fix UI pass.

**Backlog closeout**: bug backlog item `FIX-041` closes only after pre/post trace, backend tests, build/no-schema/no-env checks, observability check and final commit.

**Agent context**: `AGENTS.md` points to `specs/FIX-041-calendar-natural-date-server-validation/plan.md`.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
