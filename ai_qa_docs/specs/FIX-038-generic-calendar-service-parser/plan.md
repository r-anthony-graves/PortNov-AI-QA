# FIX-038 Generic calendar service parser

** Branch**: `FIX-038-generic-calendar-service-parser` | **Date**: 2026-06-17 | ** Specification**: [spec.md](./spec.md)
**Input data**: specification from `specs/FIX-038-generic-calendar-service-parser/spec.md`

## Summary

Fix calendar appointment flow where server-side booking parser repeatedly requests service for generic appointmentservice (`Tire replacement`) if the service is not included in structured JSON. Add conservative generic service inferenceprevious customer response after assistant service-question, make appointment prompts domain-neutral and coverpre/post UI trace plus backend regression.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, EF Core, Playwright/xUnit, existing LiteLLM orchestration
**Warehouse**: MS SQL via existing EF Core models; schema does not change
**Testing**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX038"|FB047"`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_038_generic_calendar_service_parser`
**Target platform**: Portal + ChatWebApp
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: parser heuristic works with bounded recent transcript, no LLM call and no additional DB queries
**Limitations**: no schema/env changes, no new UI, keep server-authoritative booking validation, do not log raw transcript/notes
**Scale/volume**: `AppointmentRequestParser`, prompt text, backend tests, one ChatWebApp UI regression, Spec Kit docs/backlog

## Constitutional review

- **Architecture of MVC/Razor**: PASS, the change remains in existing services/tests.
- **BRD Product.Name counted**: PASS is supported by AI appointment intake via chat.
- **Feature Backlog item selected**: PASS, related `FB-047`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `docs/Bug-Backlog.md` item `FIX-038`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, branch/spec `FIX-038-generic-calendar-service-parser`.
- **Dedicated git branch created for bugfix**: PASS, current branch of `FIX-038-generic-calendar-service-parser`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-038): generic-calendar-service-parser`, stage only FIX-038 files.
- **MVP/US market/out-of-scope checked**: PASS, generic US SMB services required; external calendars out-of-scope.
- **UI/navigation agreed to plan**: PASS, UI doesn't change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: NOT APPLICABLE.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE.
- **UI tests for UI changes scheduled**: PASS, bug has ChatWebApp user-visible UI trace.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, `Portal.UiTests/FIX-038-generic-calendar-service-parser.cs`.
- **Post-fix UI regression scheduled for bugfix**: PASS, same filter after fix.
- **Playwright browser-launch contract saved**: PASS, use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: Not APPLICABLE, schema doesn't change.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS, existing safe logs unchanged.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-038-generic-calendar-service-parser/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Services/Calendars/AppointmentRequestParser.cs
Portal/Services/ChatAi/ChatPromptBuilder.cs
Portal/Services/Chats/ChatTemplateDefaults.cs
Portal.Tests/ChatAi/FIX038_GenericCalendarServiceParserTests.cs
Portal.UiTests/FIX-038-generic-calendar-service-parser.cs
docs/Bug-Backlog.md
```

**Decision on structure**: The fix is in server-side calendar parser because it is coordinator bypass-and-provider at `NeedsMoreInformation`; prompts are adjusted next to existing chat prompt builders.

## Phase 0: Research

- Defect source: `ParseServiceName` hardcoded to dental examples unless structured JSON contains service-like property.
- Runtime source: `NeedsMoreInformation` bypasses provider, so repeated question is server-authored and LLM cannot self-correct.
- Fix approach: conservative recent-transcript heuristic that only infers service after service-question wording and excludes greetings/date/time/confirmation/cancel text.

## Phase 1: Design

**Data model**: no model/schema changes.

**Contracts**: `AppointmentRequestInfo.ServiceName` can be filled from generic recent client service answer; response contract unchanged.

**Quick start/checkout**: [quickstart.md](./quickstart.md) records pre/post UI trace, backend tests, build and no-schema/no-env checks.

**Backlog closeout**: bug backlog item `FIX-038` closes only after checks and commit.

**Agent context**: `AGENTS.md` points to `specs/FIX-038-generic-calendar-service-parser/plan.md`.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| N/A | N/A | N/A |
