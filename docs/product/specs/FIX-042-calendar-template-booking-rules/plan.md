# FIX-042 Calendar template booking rules

** Branch**: `FIX-042-calendar-template-booking-rules` | **Date**: 2026-06-18 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FIX-042-calendar-template-booking-rules/spec.md`

**Note**: This plan is created by `/speckit.fix` for owner-approved recommendations.

## Summary

Add deterministic booking gate before creating `CalendarEvent`: coordinator must extract explicit scheduling from `ChatTemplate.SystemPrompt`constraints like service whitelist and required contact phone then block booking when those constraints are notHappy. This keeps LLM responsible for conversation/extraction while coordinator remains the deterministic boundary for actualbooking.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Playwright UI tests  
**Warehouse**: MS SQL via EF Core; FIX-042 does not change Database project  
**Testing**: xUnit/FluentAssertions in `Portal.Tests`; Playwright in `Portal.UiTests`  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith + ChatWebApp runtime  
**Productivity objectives**: constraint parsing remains in-memory over one prompt and bounded session transcript  
**Limitations**: keep existing ChatWebApp UI, calendar schema, coordinator booking contract and LLM/coordinator split from FIX-039/FIX-041  
**Scale/volume**: prompt constraint parser, coordinator gate, backend regressions, one UI regression, process docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS, no new app boundary.
- **BRD Product.Name counted**: PASS, fixes appointment automation reliability.
- **Feature Backlog item selected**: PASS, related `FB-047` and `FB-027`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE for bugfix.
- **Bug Backlog item selected for bugfix**: PASS, `docs/Bug-Backlog.md` item `FIX-042`, status closed after verification.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-042-calendar-template-booking-rules`.
- **Dedicated git branch created for bugfix**: PASS, current branch `FIX-042-calendar-template-booking-rules`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-042): calendar-template-booking-rules`, stage only FIX-042 files.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, no visible UI/layout changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS, unchanged.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE, no UI component/layout changes.
- **UI tests for UI changes scheduled**: PASS, bugfix UI regression in `Portal.UiTests/FIX-042-calendar-template-booking-rules.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, filter `FullyQualifiedName~FIX_042_calendar_template_booking_rules`, expected fail before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS, same filter should pass.
- **Playwright browser-launch contract saved**: PASS, use `Portal.UiTests/UiBrowserLauncher.cs`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE, no schema change.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS, sanitized rejection reasons only if new logs are added.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-042-calendar-template-booking-rules/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Services/Calendars/CalendarBookingPromptConstraints.cs
Portal/Services/Calendars/CalendarAppointmentCoordinator.cs
Portal/Program.cs
Portal.Tests/ChatAi/FIX042_CalendarTemplateBookingRulesTests.cs
Portal.UiTests/FIX-042-calendar-template-booking-rules.cs
```

**Decision on structure**: add a small calendar-domain prompt constraint parser/service and keep enforcement inside the existing coordinator before availability/event creation; no controller/view/schema changes.

## Phase 0: Research

- Existing `ChatPromptSectionParser` falls back to built-in calendar extraction rules when a prompt has only dialog instructions, so phone and allowed-service status can be absent from structured JSON.
- Existing `CalendarAppointmentCoordinator` creates server-authored bookings once parser returns service/date/time and can bypass the provider, so rules that live only in prompt text are not guaranteed.
- Existing `AppointmentBookingResult.ShouldBypassProvider` does not include `NeedsMoreInformation`, so a deterministic "please provide phone" result may need a small contract adjustment to suppress provider fallback.

## Phase 1: Design

**Data model**: no data model or Database project changes.

**Contracts**: add internal prompt constraint parser contract for calendar booking; keep public chat/calendar UI contracts unchanged. Coordinator returns server-authored `NeedsMoreInformation` for unsupported service or missing required phone and does not call booking service in those cases.

**Quick start/checkout**: [quickstart.md](./quickstart.md) records pre-fix UI fail, backend tests, build, no-schema/no-env checks and post-fix UI pass.

**Backlog closeout**: bug backlog item `FIX-042` closes only after pre/post trace, backend tests, build/no-schema/no-env checks, observability check and final commit.

**Agent context**: `AGENTS.md` points to `specs/FIX-042-calendar-template-booking-rules/plan.md`.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
