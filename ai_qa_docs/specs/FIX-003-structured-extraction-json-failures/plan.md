# Implementation plan: Simple structured extraction falls on LLM's JSON lax

**Branch**: `FIX-003-structured-extraction-json-failures` | **Date**: 2026-05-11 | **Spec**: [spec.md](spec.md)  
**Input**: specification from `specs/FIX-003-structured-extraction-json-failures/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for FIX-003.

## Summary

Fix simple-mode structured extraction after FB-027: Add pre-fix Playwright before changing production codetrace, then make LLM response parsing resistant to markdown/prose wrapping through syntactic cleanup and balanced JSONobject extraction, enhance internal extraction prompt without anchoring personal examples, maintain previous successful`BusinessDataJson` for errors and extend Serilog diagnostics bound redacted response-shape preview in all environments. UI`Collected fields` remains read-only verification target and continues to read persisted `BusinessDataJson`.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core MVC/Razor in `Portal`, Razor Pages/ChatWebApp runtime, EF Core, ASP.NET Core Identity,MS SQL, Serilog, Bootstrap/INSPINIA, Font Awesome, LiteLLM-compatible streaming via `ILiteLlmStreamingClient`, xUnit/FluentAssertions, Playwright in `Portal.UiTests`via `UiBrowserLauncher`  
**Storage**: MS SQL via EF Core; the existing `ChatSessionStructuredDataStates` table from FB-027 is used; the scheme is managed by the `Database` project; FIX-003 does not add schema diff and does not use EF migrations  
**Testing**: `dotnet build Portal.Tests/Portal.Tests.csproj`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~StructuredDataCollectionServiceTests"`; pre/post UI: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX003` after readiness `GET http://localhost:64921/Chats` and launch Portal/ChatWebApp if necessary  
**Target Platform**: ASP.NET Core web applications `Portal` and `ChatWebApp` in current Solution  
**Project Type**: ASP.NET Core MVC modular monolith with separate agreed `ChatWebApp`, shared MS SQL base and Database-project schema workflow  
**Performance Goals**: parsing cleanup is performed locally in one pass by provider response; failed extraction is notBlocks save client message and does not delete previous successful state; post-fix happy path updates visibleCollected fields within one assistant turn  
**Constraints**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity ownership checks, Portal UI conventions, Database-projectschema workflow, no EF migrations, no UI workaround through parsing assistant transcript, no provider-specificintegration, no schema change, no full raw LLM response in logs  
**Scale/Scope**: narrow bugfix in `Portal/Services/ChatAi` plus targeted backend tests and feature-specific Playwright pre/post trace in `Portal.UiTests/FIX-003-structured-extraction-json-failures.cs`

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - The patch remains inside the existing Portal AI service layer and UI verification uses the current ChatWebApp/Portal Sessions surfaces.
- **BRD Product.Name counted**: PASS is associated with `docs/Product.Name-BRD.md` sections 1, 4, 5.2.1, 5.4, 6.3 US-011, 6.5 US-018.
- **Feature Backlog item selected**: PASS is associated with `docs/Feature-Backlog.md`, `ZFB-027: Incremental Structured Data Collection'.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-003`, draft status, associated with `FB-027`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch/spec directory `FIX-003-structured-extraction-json-failures`.
- **MVP/US market/out-of-scope checked**: PASS - bugfix restores MVP outcome structured intake; does not add out-of-scope exports, billing, campaigns, HIPAA or integrations.
- **UI/navigation agreed to plan**: PASS spec captures the absence of new UI/navigation solutions and the prohibition of UI workaround.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - The visible Portal UI components do not change.
- **Portal UI Conventions Complied with**: tabs/confirmation/notifications does not apply; UI tests use existing surfaces.
- **UI tests for UI changes scheduled**: PASS - UI behavior is checked through `Portal.UiTests/FIX-003-structured-extraction-json-failures.cs`; readiness `GET http://localhost:64921/Chats`; run through compose if necessary.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - add failing/diagnostic trace to production-code changes, filter `FullyQualifiedName~FIX003`, write the result in `quickstart.md`.
- **Post-fix UI regression scheduled for bugfix**: PASS - the same / extended FIX003 UI test must pass after correction, the result is recorded in `quickstart.md`.
- **Playwright browser-launch contract saved**: PASS - feature-specific tests must use `Portal.UiTests/UiBrowserLauncher.cs`; no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no queues, workers, new service, provider-specific adapter or external dependency.
- **Security/config/data Rules Complied with**: PASS - provider output remains untrusted; logs include bounded redacted preview, no full raw response, no secrets.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new connection, integration or environment variable.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes; existing `ChatSessionStructuredDataStates` remains source of persisted state.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - no business settings/tariffs/limits changes.
- **Schema sync with remote target database planned**: NOT APPLICABLE - no schema diff.
- **EF Core Models and Database Project aligned**: PASS - no EF model/schema changes planned.
- **Logging and error handling planned**: PASS - parse failures get error code, technical ids and bounded redacted preview; previous state preserved.
- **Tests/tests added or scheduled**: PASS - backend parsing/prompt/diagnostic tests and pre/post UI trace planned.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FIX-003-structured-extraction-json-failures/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── simple-extraction-envelope-contract.md
│   └── fix003-ui-trace-contract.md
└── tasks.md
```

### Source Code (repository root)

```text
Portal/
└── Services/
    └── ChatAi/
        ├── SimplePromptStructuredDataCollector.cs
        ├── StructuredDataCollectionPromptBuilder.cs
        ├── StructuredDataCollectionResult.cs
        └── ChatAiLogEvents.cs

Portal.Tests/
└── ChatAi/
    └── StructuredDataCollectionServiceTests.cs

Portal.UiTests/
├── FIX-003-structured-extraction-json-failures.cs
└── UiBrowserLauncher.cs

Portal/Views/ChatSessions/
└── Details.cshtml              # verification target only, no expected view change
```

**Structure Decision**: FIX-003 is a narrow runtime bugfix. Production changes should stay in `Portal/Services/ChatAi`, tests in existing `Portal.Tests/ChatAi` plus a new feature-specific Playwright file. Database, EF entities, MVC controllers, Razor views and shared UI assets are not expected to change unless implementation discovery proves a defect outside the planned scope.

## Phase 0: Research

- Tolerant JSON response cleanup -> resolved in [research.md](research.md): trim/fence stripping plus balanced first top-level object extraction before envelope parsing.
- Provider response safety -> resolved in [research.md](research.md): provider output remains untrusted; cleanup is syntactic only and never invents values.
- Previous-state preservation -> resolved in [research.md](research.md): parse/envelope failures keep existing `BusinessDataJson`, mark state failed and update safe diagnostics.
- Prompt hardening -> resolved in [research.md](research.md): internal prompt requires one JSON object and uses schema-agnostic placeholders only; user schema comes from `Extraction rules`.
- Diagnostics policy -> resolved in [research.md](research.md): bounded redacted response-shape preview is logged in all environments without full raw response.
- UI evidence strategy -> resolved in [research.md](research.md): add FIX003 Playwright trace before production changes and reuse same scenario after fix.

## Phase 1: Design

**Data model**: [data-model.md](data-model.md) confirms no new Database object or EF model. It defines affected runtime contracts: `ExtractionEnvelope`, `ChatSessionStructuredDataState` status fields, parser cleanup output and diagnostics preview.

**Contracts**: [simple-extraction-envelope-contract.md](contracts/simple-extraction-envelope-contract.md) defines accepted LLM response forms, cleanup boundaries, envelope validation and failure behavior. [fix003-ui-trace-contract.md](contracts/fix003-ui-trace-contract.md) defines the pre/post UI trace contract for `Portal.UiTests/FIX-003-structured-extraction-json-failures.cs`.

**Quickstart/checks**: [quickstart.md](quickstart.md) documents build commands, backend test filter, pre-fix UI run, post-fix UI run, readiness/compose flow, `.env.example` non-applicability, and Database/schema non-applicability.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point at `specs/FIX-003-structured-extraction-json-failures/plan.md`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: PASS - no new app boundary or UI navigation.
- **BRD Product.Name counted**: PASS - structured intake outcome restored for MVP.
- **Feature Backlog item selected**: PASS - related FB-027.
- **Bug Backlog item selected for bugfix**: PASS - FIX-003.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - no visible UI change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS.
- **UI tests for UI changes scheduled**: PASS - FIX003 pre/post trace.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

There are no violations of Constitution Check.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
