# FIX-040 Calendar slot selection stale time

** Branch**: `FIX-040-calendar-slot-selection-stale-time` | **Date**: 2026-06-17 | ** Specification**: [spec.md](./spec.md)
**Input data**: specification from `specs/FIX-040-calendar-slot-selection-stale-time/spec.md`

**Note**: This plan was created by `/speckit.fix` for owner-approved variant 5.

## Summary

Correct calendar booking parser so that service continues to be reused from structured state/conversation, but date/timeSelect the latest client message first. For unavailable suggestions add bounded parsing of the last assistantAnswer: exact `MM/dd HH:mm` and ordinal `first/second/third`. Coordinator: deterministic booking layer and bypass providerfor complete appointment details.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Playwright UI tests
**Warehouse**: MS SQL via EF Core; FIX-040 does not change Database project
**Testing**: xUnit/FluentAssertions in `Portal.Tests`; Playwright in `Portal.UiTests`
**Target platform**: ASP.NET Core web application
**Type of project**: ASP.NET Core MVC modular monolith + ChatWebApp runtime
**Productivity objectives**: parsing remains in-memory over bounded current session transcript
**Limitations**: keep existing ChatWebApp UI, calendar schema, coordinator contract and prompt flow
**Scale/volume**: parser/coordinator behavior, backend regressions, one UI regression, process docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS, no new app boundary.
- **BRD Product.Name counted**: PASS, fixes appointment automation.
- **Feature Backlog item selected**: PASS, related `FB-047` and `FB-027`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE for bugfix.
- **Bug Backlog item selected for bugfix**: PASS, `docs/Bug-Backlog.md` item `FIX-040`, status open.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-040-calendar-slot-selection-stale-time`.
- **Dedicated git branch created for bugfix**: PASS, current branch `FIX-040-calendar-slot-selection-stale-time`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-040): calendar-slot-selection-stale-time`, stage only FIX-040 files.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, no visible UI/layout changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS, unchanged.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE, no UI component/layout changes.
- **UI tests for UI changes scheduled**: PASS, bugfix UI regression in `Portal.UiTests/FIX-040-calendar-slot-selection-stale-time.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, filter `FullyQualifiedName~FIX_040_calendar_slot_selection_stale_time`, expected fail before production fix.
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
specs/FIX-040-calendar-slot-selection-stale-time/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Services/Calendars/AppointmentRequestParser.cs
Portal.Tests/ChatAi/FIX040_CalendarSlotSelectionTests.cs
Portal.UiTests/FIX-040-calendar-slot-selection-stale-time.cs
```

**Decision on structure**: keep the fix localized to calendar parser behavior and tests; no controller/view/schema changes.

## Phase 0: Research

- Existing parser aggregates full client transcript + structured string values and parses date/time from that aggregate.
- Existing coordinator is correct place for deterministic booking once parser returns a complete fresh slot.
- Suggested slots are currently only text in assistant message/result, so variant 5 uses recent assistant transcript parsing instead of adding schema/state.

## Phase 1: Design

**Data model**: no data model changes.

**Contracts**: `IAppointmentRequestParser.Parse` signature remains unchanged; behavior changes to latest-slot priority and recent suggestion matching.

**Quick start/checkout**: [quickstart.md](./quickstart.md) records pre-fix UI fail, backend tests, build, no-schema/no-env checks and post-fix UI pass.

**Backlog closeout**: bug backlog item `FIX-040` closes only after pre/post trace, backend tests, build/no-schema/no-env checks, observability check and final commit.

**Agent context**: `AGENTS.md` points to `specs/FIX-040-calendar-slot-selection-stale-time/plan.md`.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
