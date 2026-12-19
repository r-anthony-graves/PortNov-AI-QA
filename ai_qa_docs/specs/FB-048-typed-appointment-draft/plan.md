# FB-048 Typed appointment draft and LLM-first extraction

** Branch**: `FB-048-typed-appointment-draft` | **Date**: 2026-06-18 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FB-048-typed-appointment-draft/spec.md`

## Summary

FB-048 translates calendar appointment runtime from ad hoc extraction from generic business JSON to a separate typedappointment draft. LLM first updates draft on transcript, previous draft, prompt sections and Database-backedSupported field catalog, then deterministic coordinator validates prompt-derived required fields, allowed services,calendar rules, confirmation and duplicate booking before creating a `CalendarEvent`. Clean business JSON remains a separate entity.The result is prompt-based extraction and does not receive internal fields draft/provenance.

## Technical context

**Language/version**: C#/.NET 8, ASP.NET Core MVC/Razor runtime, local JavaScript without new frontend pipeline  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, MS SQL, LiteLLM-compatible streaming client, Bootstrap/INSPINIA, Font Awesome, xUnit/FluentAssertions, Playwright  
**Warehouse**: MS SQL via EF Core for runtime data access; schema managed by `Database` project, then synchronized with remote target database via schema compare/sync; EF migrations prohibited  
**Testing**: `dotnet build Portal.sln --no-restore`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB048"|FB047|FIX042|FIX041|FIX040|FIX039|FIX038|StructuredDataCollection"Z`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB048" after readiness `GET http://localhost:64921/Chats`  
**Target platform**: ASP.NET Core web application, Portal + ChatWebApp with shared MS SQL database  
**Type of project**: ASP.NET Core MVC modular monolith + existing ChatWebApp runtime boundary  
**Productivity objectives**: one bounded appointment extraction request per client turn for calendar-enabled active sessions; coordinator validation remains in-memory plus indexed DB lookups by session/calendar/status/time; no full calendar or full transcript dumps into logs  
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, existing ChatWebApp UI, Identity flow, Database-project schema workflow,LiteLLM provider boundary, deterministic-only event creation, no external calendar provider, no new UI framework, nomicroservice/queue, no EF migrations  
**Scale/volume**: new appointment draft SQL table/model/service/prompt schema, supported intake field definition SQL table/model, coordinator input refactor, orchestration sequencing, prompt-required-field parser extension, Database project update, backend and ChatWebApp UI regressions, optional owner-approved calendar data cleanup path

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS. The implementation remains in Portal/ChatWebApp boundaries, with no SPA, microservices or new endpoints for the client.
- **BRD Product.Name counted**: PASS. Spec refers to `docs/Product.Name-BRD.md` sections 5.2.3, 5.4, 6.2 `US-004`, 6.3 `US-011`, 7; the feature improves prompt-based AI intake and appointment booking.
- **Feature Backlog item selected**: PASS. Used by `docs/Feature-Backlog.md` item `FB-048`.
- **Feature Backlog Closeout Planned**: PASS. After successful implementation and validation, the `FB-048` string will be updated from `[ ]` to `[x]` until the final commit; the blocker remains open.
- **Bug Backlog item selected for bugfix**: Not APPLICABLE. This is a backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. Branch `FB-048-typed-appointment-draft`, spec path `specs/FB-048-typed-appointment-draft`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS. US-style appointment scheduling remains MVP scope; Google Calendar, reminders and payments remain out-of-scope.
- **UI/navigation agreed to plan**: PASS. Spec explicitly states no Portal UI/navigation changes; existing ChatWebApp message flow only.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS. No visible Portal layout/component changes.
- **Portal UI Conventions Complied with**: NOT APPLICABLE. Tabs/dialogs/notifications are unchanged.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE. Spec states no suitable UI/layout decision is needed because no new UI controls/pages are introduced.
- **UI tests for UI changes scheduled**: PASS. Although no layout change exists, ChatWebApp behavioral regression is planned in `Portal.UiTests/FB-048-typed-appointment-draft.cs`; readiness check and compose fallback follow project standard.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS. New UI test must use `Portal.UiTests/UiBrowserLauncher.cs` and must not call `playwright.Chromium.LaunchAsync(...)` directly.
- **No accidental complication/distributed components**: PASS. The design adds local services/models only; no queue, workflow engine, new app or external calendar integration.
- **Security/config/data Rules Complied with**: PASS. Owner/session scoping, no arbitrary calendar id, no raw phone/email/transcript in logs, no new secrets.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE. No new external connection or env var.
- **Database Project: Source of Truth for Schema**: PASS. New draft and field-definition tables must be added to `Database/dbo/Tables` and `Database.sqlproj`.
- **Business settings/tariffs are stored in the database**: PASS. Supported intake field definitions are Database-backed; calendar rules remain in existing DB tables; no file-based business settings.
- **Schema sync with remote target database planned**: PASS. Quickstart includes schema compare/sync review and post-sync smoke checks.
- **EF Core Models and Database Project aligned**: PASS. Plan requires matching EF model, `ApplicationDbContext` mapping and SQL table/constraints/indexes.
- **Logging and error handling planned**: PASS. Research/contracts define sanitized draft extraction and coordinator reason-code logging.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE. FB-048 does not use extended runtime debug panel; Serilog and tests are sufficient.
- **Tests/tests added or scheduled**: PASS. Backend schema/service/orchestration/coordinator tests and ChatWebApp UI regressions are planned.
- **Documentation and specifications in Russian**: PASS. Spec Kit artifacts are Russian-first with technical identifiers in English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-048-typed-appointment-draft/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── appointment-draft-runtime.md
│   └── database-schema.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Data/
│   └── ApplicationDbContext.cs
├── Models/
│   ├── Calendars/
│   │   ├── CalendarModels.cs
│   │   └── CalendarViewModels.cs
│   └── ChatSessions/
│       └── ChatSessionModels.cs
├── Services/
│   ├── Calendars/
│   │   ├── AppointmentDraftPromptBuilder.cs
│   │   ├── AppointmentDraftService.cs
│   │   ├── AppointmentDraftSchemaValidator.cs
│   │   ├── AppointmentDraftMergePolicy.cs
│   │   ├── CalendarAppointmentCoordinator.cs
│   │   ├── CalendarBookingPromptConstraints.cs
│   │   └── AppointmentSummaryBuilder.cs
│   └── ChatAi/
│       ├── ChatOrchestrationService.cs
│       └── SimplePromptStructuredDataCollector.cs
└── Program.cs

Database/
├── Database.sqlproj
└── dbo/Tables/
    ├── ChatSessionAppointmentDrafts.sql
    └── AppointmentDraftFieldDefinitions.sql

Portal.Tests/
├── Calendars/
│   └── FB048_AppointmentDraftSchemaTests.cs
└── ChatAi/
    ├── FB048_AppointmentDraftExtractionTests.cs
    ├── FB048_AppointmentDraftMergeTests.cs
    ├── FB048_AppointmentDraftCoordinatorTests.cs
    └── ChatPromptBuilderTests.cs

Portal.UiTests/
└── FB-048-typed-appointment-draft.cs
```

**Decision on structure**: appointment draft is calendar-domain runtime state linked to `ChatSession`, so SQL/model/mapping belong with existing session/calendar models while extraction/merge/coordinator logic lives under `Portal/Services/Calendars`. `ChatOrchestrationService` changes only sequencing and service calls. Existing Portal Razor views and navigation are not touched.

## Phase 0: Research

Decisions and justifications are recorded in [research.md] (./research.md).

- Separate typed draft state from `ChatSessionStructuredDataState.BusinessDataJson`.
- Define booking-aware draft lifecycle and SQL representation.
- Define LLM-first extraction sequence and what happens to existing calendar fallback extraction.
- Define draft merge/provenance rules and suggested slot handling.
- Define prompt-derived required field detection from the whole system prompt and Database-backed active field catalog.
- Define coordinator validation and deterministic-only event creation boundaries.
- Define full calendar cleanup strategy and safety gates.
- Define observability/PII rules and test strategy.

## Phase 1: Design

**Data model**: [data-model.md](./data-model.md) defines `ChatSessionAppointmentDraft`, `AppointmentDraftFieldDefinition`, status transitions, supported fields, provenance JSON, Database constraints/indexes, and relationships to `ChatSession`, `ChatMessage`, `ChatSessionAiRun` and optional booked `CalendarEvent`.

**Contracts**: internal runtime and schema contracts are documented in [contracts/appointment-draft-runtime.md](./contracts/appointment-draft-runtime.md) and [contracts/database-schema.md](./contracts/database-schema.md). No public HTTP API contract changes are introduced.

**Quick start/checkout**: [quickstart.md](./quickstart.md) covers build, backend tests, ChatWebApp UI readiness and Playwright filter, Database/schema compare checks, `.env.example` no-change check, no EF migrations, no direct Playwright browser launch and optional owner-approved full calendar cleanup.

**Backlog closeout**: after implementation and successful checks, update only `FB-048` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If implementation is blocked or cleanup/sync cannot be approved, leave `[ ]` and record blocker/residual risk.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-048-typed-appointment-draft/plan.md`.

### Revising the Constitution after Phase 1

- Architecture MVC/Razor: PASS. Design remains local to Portal services/models and existing ChatWebApp runtime path.
- UI/navigation: PASS. No new pages, navigation items, tabs, forms, dialogs or notification patterns; ChatWebApp regression is behavioral only.
- Database source of truth: PASS. New draft and field-definition tables and constraints are specified for `Database`; EF model/mapping must match SQL project.
- Security/data: PASS. Draft updates are session-scoped; final booking remains server-side; logs use safe IDs/reason codes without contact PII.
- Observability: PASS. Serilog events are sufficient; runtime debug panel not used.
- Tests: PASS. Backend and UI regressions are planned with feature-specific filters and shared `UiBrowserLauncher`.
- Cleanup risk: PASS with explicit tradeoff. Full calendar cleanup is owner-approved in clarifications and must be documented/approved before remote execution.

## Tracking complexity

There are no violations of the Constitution.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| N/A | N/A | N/A |
