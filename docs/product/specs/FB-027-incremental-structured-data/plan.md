# Implementation plan: Incremental collection of structured data

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
**Branch**: `FB-027-incremental-structured-data` | **Date**: 2026-05-11 | **Spec**: [spec.md](spec.md)  
**Input**: specification from `specs/FB-027-incremental-structured-data/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for FB-027.

## Summary

Implement runtime incremental structured data collection that runs after each client message anduntil the next assistant prompt is created. Simple mode gets separate table current structured state with clean`businessData` and minimal metadata (`missingFields`, `isComplete`, status/error/timestamps; no persisted `nextQuestion`; advanced mode continuesUse validated `ChatSessionFieldValues`. `GenerateSummaryAsync` remains the final summary mechanism and is not used as the source of current data.collected fields. Portal Sessions `Collected fields` becomes mode-aware: advanced sessions show strict field values.Simple sessions show current business JSON; list progress for simple mode only shows explicit JSONshape or reliable persisted `missingFields`, otherwise safe unknown/empty.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core MVC/Razor in `Portal`, Razor Pages in `ChatWebApp`, EF Core, ASP.NET Core Identity,MS SQL, Serilog, Bootstrap/INSPINIA, Font Awesome, LiteLLM-compatible streaming through existing `ILiteLlmStreamingClient`, xUnit/FluentAssertions, Playwright`Portal.UiTests` via `UiBrowserLauncher`  
**Storage**: MS SQL via EF Core for session/transcript/current structured state/final summary; the schema is managed by the `Database` project;FB-027 adds a separate table of current simple structured state with one row per session; EF migrations do notused  
**Testing**: `dotnet build Portal.sln`; if Database/SSDT blocks full solution build, fallback build of relevant.NET projects; `dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~ChatAi|FullyQualifiedName~ChatSessions"Z`; UI readiness `GET http://localhost:64921/ChatsZZXPH1ZZdotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB 027"" after the launch of Portal/ChatWebApp  
**Target Platform**: ASP.NET Core web applications `Portal` and `ChatWebApp` in current Solution  
**Project Type**: ASP.NET Core MVC modular monolith with separate coordinated Razor Pages `ChatWebApp` and common MS SQL database  
**Performance Goals**: current structured state becomes available to the next assistant prompt in 100% happy-path turns; in 95% local AI-backed happy-path runs first/last name from one client message is available within one assistant turn; collection failure does not add visible delay that blocks accepted client message persistence  
**Constraints**: save route `{controller=Home}/{action=Main}/{id?}`, existing layout/sidebar/topbar, Identity ownership checks, Portal UI conventions,Database-project schema workflow, no EF migrations, no new external API/export, no new visible extraction prompttextarea, no new frontend framework, no persisted `nextQuestion`, no automatic session completion from internal `isComplete`  
**Scale/Scope**: Medium cross-cutting slice: Database table, EF model/context mapping, structured data collection service, simple LLM-assisted extraction prompt/validation, advanced-mode adapter over existing field services, orchestration hook, prompt context enrichment, dashboard collected-fields mapping, backend/schema/UI tests and quickstart checks

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - changes remain in the existing `Portal` MVC/services/data layers and `ChatWebApp` runtime boundary; no new backend service is added.
- **BRD Product.Name counted**: PASS - coated with `docs/Product.Name-BRD.md` sections 1, 2, 3.1, 4, 5.0, 5.2.1, 5.2.3, 5.3, 5.4, 5.6, 6.2 US-003/US-004/US-005, 6.3 US-011, 6.5 US-018/US-019.
- **Feature Backlog item selected**: PASS is implemented by `docs/Feature-Backlog.md`, `ZFB-027: Incremental Structured Data Collection'.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch/spec directory `FB-027-incremental-structured-data`.
- **MVP/US market/out-of-scope checked**: PASS - default prompt examples remain English/US-friendly; feature does not add team accounts, billing, native app, SLA, HIPAA workflow, AI scoring or external export.
- **UI/navigation agreed to plan**: PASS spec captures the absence of new pages/navigation and mode-aware update of existing Sessions `Collected fields`.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - existing Sessions list/detail ibox/table/layout preserved.
- **Portal UI Conventions Complied with**: tabs/confirmation does not apply; recoverable Portal errors use existing notification stack if surfaced.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-027-incremental-structured-data.cs`; readiness `GET http://localhost:64921/Chats`; if necessary, `docker compose -f Util/docker-compose.yml up --build -d`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific tests must use `Portal.UiTests/UiBrowserLauncher.cs`, no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - collection layer remains inside existing Portal AI module; no queues, workflow engines, microservices or new provider integration.
- **Security/config/data Rules Complied with**: PASS - provider output untrusted; top-level envelope validation, owner/session scoping, no PII-heavy logs, no secrets in config/logs.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new connection/integration/env variable expected; existing LiteLLM/provider path reused.
- **Database Project: Source of Truth for Schema**: PASS - new table added through `Database/dbo/Tables` and `Database.sqlproj`.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - no new tariffs/limits/business settings.
- **Schema sync with remote target database planned**: PASS - additive schema compare/sync and post-sync validation planned.
- **EF Core Models and Database Project aligned**: PASS - `ChatSessionStructuredDataState` entity/DbSet and SQL table must be added together.
- **Logging and error handling planned**: PASS - collection lifecycle, safe failure, invalid JSON/envelope and counts logged without raw transcript/full JSON/contact details.
- **Tests/tests added or scheduled**: PASS - backend collection tests, dashboard mapping tests, schema text tests, UI tests and build planned.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-027-incremental-structured-data/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── FB-027-incremental-structured-data-specify-input.md
├── contracts/
│   ├── structured-data-collection-contract.md
│   └── portal-collected-fields-contract.md
└── checklists/
    └── requirements.md
```

### Source Code (repository root)

```text
Portal/
├── Data/
│   └── ApplicationDbContext.cs               # DbSet/model config for ChatSessionStructuredDataState
├── Models/
│   └── ChatSessions/
│       ├── ChatSessionModels.cs              # entity/status enum/navigation
│       └── ChatSessionDashboardViewModels.cs # mode-aware collected field/progress view models
├── Services/
│   ├── ChatAi/
│   │   ├── StructuredDataCollectionService.cs        # orchestration entrypoint
│   │   ├── SimplePromptStructuredDataCollector.cs    # LLM-assisted simple state update
│   │   ├── StructuredDataCollectionPromptBuilder.cs  # internal envelope prompt
│   │   ├── StructuredDataCollectionResult.cs         # DTOs/statuses
│   │   ├── ChatOrchestrationService.cs               # invoke after client message before assistant prompt
│   │   ├── ChatPromptBuilder.cs                      # include current state in next prompt
│   │   ├── ChatSessionFieldStateService.cs           # advanced mode adapter/reuse
│   │   └── ChatAiLogEvents.cs                        # structured collection event names
│   └── ChatSessions/
│       └── ChatSessionDashboardQueryService.cs       # mode-aware collected fields/progress mapping
└── Views/
    └── ChatSessions/
        ├── Index.cshtml                      # safe unknown/empty simple progress
        └── Details.cshtml                    # simple business JSON fields + advanced field values

Database/
├── Database.sqlproj
└── dbo/Tables/
    └── ChatSessionStructuredDataStates.sql   # additive one-row-per-session table

Portal.Tests/
├── ChatAi/
│   └── StructuredDataCollectionServiceTests.cs
└── ChatSessions/
    └── ChatSessionDashboardStructuredDataTests.cs

Portal.UiTests/
└── FB-027-incremental-structured-data.cs
```

**Structure Decision**: FB-027 extends the existing Portal AI runtime instead of adding a separate service. Simple current structured state gets a dedicated Database table and EF entity, while advanced state continues to use `ChatSessionFieldValues`. Sessions dashboard remains the existing read-only UI surface; only its mapping and tests change to become mode-aware.

## Phase 0: Research

- Simple current state storage -> resolved in [research.md](research.md): dedicated table `ChatSessionStructuredDataStates` with one row per session.
- Metadata persistence boundary -> resolved in [research.md](research.md): persist clean `BusinessDataJson`, `MissingFieldsJson`, `IsComplete`, status/error/timestamps; never persist `nextQuestion`.
- Orchestration order -> resolved in [research.md](research.md): save client message, run structured collection, then build assistant prompt.
- Simple extraction contract -> resolved in [research.md](research.md): LLM-assisted internal envelope with top-level JSON/envelope validation and safe previous-state preservation.
- Advanced mode behavior -> resolved in [research.md](research.md): reuse `ChatTemplateRequiredFields`/`ChatSessionFieldValues` and existing validation as source of truth; LLM candidates remain optional future enhancement.
- Dashboard collected fields mapping -> resolved in [research.md](research.md): mode-aware source selection and safe unknown/empty progress for best-effort simple sessions.
- Service-field contamination inside `businessData` -> resolved as deferred risk in [research.md](research.md): no dedicated strip/reject policy in FB-027.

## Phase 1: Design

**Data model**: [data-model.md](data-model.md) defines `ChatSessionStructuredDataState`, `StructuredDataCollectionResult`, simple/advanced dashboard collected field view models, status transitions, validation rules and Database object constraints.

**Contracts**: [structured-data-collection-contract.md](contracts/structured-data-collection-contract.md) defines runtime collection order, service result contract, simple LLM envelope and failure behavior. [portal-collected-fields-contract.md](contracts/portal-collected-fields-contract.md) defines Sessions list/detail mapping, progress display and UI test-facing outcomes.

**Quickstart/checks**: [quickstart.md](quickstart.md) documents build commands, backend test filters, UI readiness and Playwright run for `Portal.UiTests/FB-027-incremental-structured-data.cs`, Database schema checks, `.env.example` non-applicability and fallback when SSDT tooling is unavailable.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point at `specs/FB-027-incremental-structured-data/plan.md`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: PASS - design stays in existing Portal MVC/services/data layers and ChatWebApp runtime boundary.
- **BRD Product.Name counted**: PASS.
- **Feature Backlog item selected**: PASS - FB-027.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-027-incremental-structured-data.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: PASS.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

There are no violations of Constitution Check.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
