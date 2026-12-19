# FIX-039 Calendar LLM Extraction Booking

** Branch**: `FIX-039-calendar-llm-extraction-booking` | **Date**: 2026-06-17 | ** Specification**: [spec.md](./spec.md)
**Input data**: specification from `specs/FIX-039-calendar-llm-extraction-booking/spec.md`

## Summary

Transfer the appointment fee service/reason/date/time to LLM-assisted structured extraction for calendar chats, including templates withoutexplicit `### Extraction rules ###`. Coordinator stops asking server-authored intake questions for missing service/date/timeuses the already extracted structured state for deterministic booking, and if the data is not enough, skips the path toLLM conversation/extraction and only then again validates the full appointment details.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome
**Warehouse**: existing MS SQL via EF Core; Database project unchanged
**Testing**: xUnit/FluentAssertions in `Portal.Tests`, Playwright in `Portal.UiTests` via `UiBrowserLauncher`
**Target platform**: ASP.NET Core web application + ChatWebApp
**Type of project**: ASP.NET Core MVC modular monolith
**Productivity objectives**: avoid another model call when existing LLM-extracted structured state plus latest user message is enough for deterministic booking; otherwise no extra model call beyond existing per-message structured extraction for calendar chats; extraction only when active calendar assignment exists
**Limitations**: no new DB schema, no new UI, no provider/browser secret exposure
**Scale/volume**: services in `Portal/Services/ChatAi` and `Portal/Services/Calendars`, tests and FIX docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS, UI/routes unchanged.
- **BRD Product.Name counted**: PASS, AI appointment booking remains MVP.
- **Feature Backlog item selected**: PASS, related `FB-047` and `FB-027`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE, bugfix.
- **Bug Backlog item selected for bugfix**: PASS, `docs/Bug-Backlog.md` item `FIX-039`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-039-calendar-llm-extraction-booking`.
- **Dedicated git branch created for bugfix**: PASS, current branch `FIX-039-calendar-llm-extraction-booking`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-039): calendar-llm-extraction-booking`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, no UI/navigation changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS, no UI changes.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE.
- **UI tests for UI changes scheduled**: PASS for bugfix runtime trace in ChatWebApp.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, `Portal.UiTests/FIX-039-calendar-llm-extraction-booking.cs`.
- **Post-fix UI regression scheduled for bugfix**: PASS, same filter.
- **Playwright browser-launch contract saved**: PASS, use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS, no new service/process.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE, schema unchanged.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS, reuse existing extraction/calendar logs.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-039-calendar-llm-extraction-booking/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Services/ChatAi/
Portal/Services/Calendars/
Portal/Models/Calendars/
Portal.Tests/ChatAi/
Portal.UiTests/
docs/Bug-Backlog.md
```

**Decision on structure**: Change only runtime services and tests; no UI/data schema files.

## Phase 0: Research

- Existing `SimplePromptStructuredDataCollector` skips extraction when prompt lacks `### Extraction rules ###`; FIX-039 will add calendar-only fallback rules.
- Existing `CalendarAppointmentCoordinator` returns `NeedsMoreInformation` with server-authored messages; FIX-039 will make missing info `NoAction` so provider conversation continues.
- Existing final date/time turns should not require another provider call when the service/reason was already extracted from a previous turn; FIX-039 will run deterministic booking against existing structured state before invoking fallback extraction.
- Existing deterministic calendar checks remain in `CalendarAppointmentCoordinator` and `CalendarBookingService`.

## Phase 1: Design

**Data model**: no new model/schema; reuse `ChatSessionStructuredDataState.BusinessDataJson` with appointment fields.

**Contracts**:
- `StructuredDataCollectionPromptBuilder` may accept effective extraction rules from caller.
- `SimplePromptStructuredDataCollector` determines effective rules: owner rules first; calendar fallback rules only when active calendar is assigned.
- `AppointmentBookingResult.ShouldBypassProvider` no longer bypasses for `NeedsMoreInformation`, or coordinator no longer returns that status for missing intake details.
- `ChatOrchestrationService` attempts deterministic calendar booking from current structured state before requesting a new extraction pass, then repeats the deterministic booking attempt after successful extraction.

**Quick start/checkout**:
- Pre-fix UI trace: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_039_calendar_llm_extraction_booking`.
- Backend: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX039|FIX038|FB047|StructuredDataCollection"`.
- Build: `dotnet build Portal/Portal.csproj --no-restore`.
- Post-fix UI trace: same FIX-039 UI filter.
- Schema/env check: verify no `Database/` or `.env.example` changes.

**Backlog closeout**: bugfix only; close `docs/Bug-Backlog.md` FIX-039 after checks pass.

**Agent context**: update `AGENTS.md` plan pointer to this plan.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| None | N/A | N/A |
