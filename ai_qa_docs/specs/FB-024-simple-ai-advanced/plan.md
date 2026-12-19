# Implementation plan: Simplified configuration of AI chat and advanced mode

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
**Branch**: `FB-024-simple-ai-advanced` | **Date**: 2026-05-05 | **Spec**: [spec.md](spec.md)  
**Input**: specification from `/specs/FB-024-simple-ai-advanced/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for FB-024.

## Summary

Simplify the setup of AI chat: make one system prompt with sections `### Dialog instructions ###` and `### Extraction rules ###` basic interface simplemode, rename the tab `Branches` to `Advanced`, transfer the required fields and branch rules, add `Enable advanced features` withDefault `off`, and runtime is divided into simple prompt-first summary extraction and advanced strict collection. ForAdd `AdvancedFeaturesEnabled` to `ChatTemplates` and separate AI summary storage to `ChatSessionSummaries` without mixing the summary-only result with the`ChatSessionFieldValues`. As part of early development, controlled cleanup of old runtime chat/intake data without backfill is allowed.UI/runtime must experience missing legacy data.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core MVC/Razor in `Portal`, Razor Pages in `ChatWebApp`, EF Core, ASP.NET Core Identity,Serilog, Bootstrap/INSPINIA, Font Awesome, LiteLLM-compatible streaming through the existing Portal orchestration boundary,xUnit/FluentAssertions, Playwright in `Portal.UiTests`  
**Storage**: MS SQL via EF Core for runtime/business data; schema controlled by `Database` project; FB-024 adds `ChatTemplates.AdvancedFeaturesEnabled` and`dbo.ChatSessionSummaries`; EF migrations not used; optional cleanup of old runtime chat/intake rows performed separately from schemadiff and only as an explicitly confirmed implementation step  
**Testing**: `dotnet build Portal.sln`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatTemplate|FullyQualifiedName~ChatAi|FullyQualifiedName~ChatSession"Z`; UI readiness `GET http://localhost:64921/ChatsZZXPH1ZZdotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB 024"" after the launch of Portal/ChatWebApp  
**Target Platform**: ASP.NET Core web applications `Portal` and `ChatWebApp` in current Solution  
**Project Type**: ASP.NET Core MVC modular monolith with separate coordinated Razor Pages `ChatWebApp` and common MS SQL database  
**Performance Goals**: simple chat template creation remains under 2 minutes for a new user; summary extraction for completed simple-mode sessions reaches completed/failed terminal state within 30 seconds in 95% local provider-available runs; existing chat editor save/load remains within normal Portal responsiveness under 3 seconds locally  
**Constraints**: Save route `{controller=Home}/{action=Main}/{id?}`, existing layout/sidebar/topbar, Identity ownership checks, Portal tab/notification/confirmation conventions,English UI copy for US market, Database-project schema workflow, no new frontend framework, no separate extractionprompt textarea, no new external integration/secrets, no EF migrations  
**Scale/Scope**: Medium cross-cutting slice: chat template editor UI, view models/controllers, `Database` schema, EF models, promptparsing, AI orchestration mode selection, simple summary persistence, backend tests, feature-specific Playwright UItests and optional local cleanup guidance

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS changes remain in the existing Portal MVC/Razor and ChatWebApp Razor Pages boundaries.
- **BRD Product.Name counted**: PASS - coated with BRD 1, 2, 3.1, 4, 5.0, 5.2.1, 5.4, 6.2 US-003/US-004/US-005 and 6.5 US-018/US-019.
- **Feature Backlog item selected**: PASS - implemented by `docs/Feature-Backlog.md`, `ZFB-024: Simplified configuration of AI chat and advanced mode.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch/spec directory `FB-024-simple-ai-advanced`.
- **MVP/US market/out-of-scope checked**: UI/default prompt/summary labels remain in English with US regional examples; out-of-scope items are not added.
- **UI/navigation agreed to plan**: PASS spec captures one prompt textarea, `Advanced` tab, visible read-only controls at off, no sidebar/topbar changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS: The existing ibox/form/table/tab/Button/Icon patterns are used.
- **Portal UI Conventions Complied with**: PASS - tabs via existing editor tab pattern; notification stack for save/errors; confirmation dialog for destructive advanced actions.
- **UI tests for UI changes scheduled**: PASS - add/update `Portal.UiTests/FB-024-simple-ai-advanced.cs`; readiness `GET http://localhost:64921/Chats`; launch via `portal-ui.local.runsettings` and compose if necessary.
- **No accidental complication/distributed components**: PASS – The new summary extraction service remains inside the existing Portal AI module; no queues/microservices are added.
- **Security/config/data Rules Complied with**: PASS - ownership/antiforgery saved; summary/logging without PII/secrets; cleanup described as controlled implementation step.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE – No new connections/secrets are added; the existing AI provider path is used.
- **Database Project: Source of Truth for Schema**: `Database/dbo/Tables/ChatTemplates.sql` and the new `ChatSessionSummaries.sql` are the source of truth.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE – No new tariffs/limits/settingss are added.
- **Schema sync with remote target database planned**: PASS - planned schema compare/sync and post-sync checks; optional cleanup is separated from schema sync.
- **EF Core Models and Database Project aligned**: PASS - `ChatTemplate`, `ChatSessionSummary`, `ApplicationDbContext` must comply with the SQL project.
- **Logging and error handling planned**: PASS - summary lifecycle, fallback parsing, advanced mode selection and cleanup/missing-data paths logged without raw transcript/summary/PII.
- **Tests/tests added or scheduled**: PASS - backend tests, schema checks, UI tests and build planned.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-024-simple-ai-advanced/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── simple-ai-advanced-contract.md
└── checklists/
    └── requirements.md
```

### Source Code (repository root)

```text
Portal/
├── Controllers/
│   └── ChatsController.cs                 # advanced flag save/hydration and tab redirect naming
├── Data/
│   └── ApplicationDbContext.cs             # ChatTemplate flag + ChatSessionSummary mapping
├── Models/
│   ├── Chats/
│   │   ├── ChatTemplateModels.cs           # AdvancedFeaturesEnabled
│   │   └── ChatTemplateViewModels.cs       # Advanced tab/view model state
│   └── ChatSessions/
│       └── ChatSessionModels.cs            # ChatSessionSummary entity/status enum
├── Services/
│   ├── ChatAi/
│   │   ├── ChatPromptSectionParser.cs      # Dialog/Extraction sections and fallback
│   │   ├── ChatPromptBuilder.cs            # simple vs advanced prompt composition
│   │   ├── ChatOrchestrationService.cs     # simple/advanced runtime branch and completion summary trigger
│   │   ├── ChatSessionSummaryService.cs    # summary extraction and persistence
│   │   └── CompletionDetectionService.cs   # simple completion handling without strict field requirement
│   └── Chats/
│       └── ConditionalBranchRuleService.cs # no-op/disabled behavior when advanced off as needed
└── Views/
    └── Chats/
        ├── _EditorTabs.cshtml              # Branches -> Advanced
        ├── _Editor.cshtml                  # prompt template + move required fields
        ├── _AdvancedTab.cshtml             # required fields + branch rules + toggle
        └── _EditorScripts.cshtml           # tab name and disabled controls behavior

Database/
└── dbo/
    └── Tables/
        ├── ChatTemplates.sql               # AdvancedFeaturesEnabled bit default 0
        └── ChatSessionSummaries.sql        # simple-mode summary storage

Portal.Tests/
├── Chats/                                  # prompt/default UI model/schema tests
├── ChatAi/                                 # parser, mode selection, summary service tests
└── ChatSessions/                           # summary schema and missing legacy data tests

Portal.UiTests/
└── FB-024-simple-ai-advanced.cs            # feature-specific Portal UI coverage
```

**Structure Decision**: Changes remain in the existing chat template editor and AI runtime module. Required fields UITransfer from `_Editor.cshtml` to the new `_AdvancedTab.cshtml` so that the `Template` tab becomes prompt-first and the branch rules continueUse existing service/actions with disabled UI guard when advanced off.summary entity/table to strict `ChatSessionFieldValues` remained only for advanced mode.

## Phase 0: Research

- Resolved: Advanced flag stored on `ChatTemplates` as `AdvancedFeaturesEnabled BIT NOT NULL DEFAULT 0`. This directly responds to the UI/runtime decision, does not require a separate settings table, and provides a secure default for existing templates.
- Resolved: summary-only result is stored in a separate `dbo.ChatSessionSummaries` table, not in `ChatSessionFieldValues` or in free `ChatSessions` columns.This separates AI-generated summary from deterministic strict field values and simplifies future dashboard/export.
- Resolved: prompt section parsing should be tolerant. If there are sections, use first `### Dialog instructions ###` and first `### Extraction rules ###`.Repeated headings remain part of the relevant section as text or are ignored predictably according to parserIn the absence of a section, all prompt is used as fallback guidance.
- Resolved: Simple mode in orchestration does not cause `EnsureFieldValues`, `UpdateFromClientMessage`, branch applicability or strict completiondetection. Prompt builder uses guardrail + dialog instructions; summary service uses guardrail + extractionRules + transcript after simple completion.
- Resolved: Advanced mode retains existing strict flow but builds prompt from `Dialog instructions` plus strict field prompt; `Extraction rules` does not control strict collection except for future exports/summaries.
- Resolved: Cleanup old runtime chat/intake data is not included in the schema project as destructive schema diff. If cleanupIt must be a separate documented SQL/script step or manual test setup.Check for safe missing-data behavior.
- UI copy/default template remains English for the US market. Specifications/plans remain in Russian.

## Phase 1: Design

**Data model**: `ChatTemplate.AdvancedFeaturesEnabled: bool` with SQL default 0; `ChatSessionSummary` with `Id`, `ChatSessionId`, `Status`, `SummaryJson`, `SummaryText`, `MissingInformationJson`, `GeneratedUtc`, `FailedUtc`, `ErrorCode`, `ErrorMessageSafe`, timestamps. `ChatSessionFieldValue` remains strict advanced-only runtime data. `ChatPromptSections` is a service DTO, not persisted.

**Contracts**: [contracts/simple-ai-advanced-contract.md](contracts/simple-ai-advanced-contract.md) defines prompt section parsing, Portal Advanced tab UI behavior, simple vs advanced runtime rules, summary extraction persistence, cleanup/missing-data expectations and test-facing outcomes.

**Quickstart/checks**: [quickstart.md](quickstart.md) documents build, backend tests, schema text checks, optional local cleanup smoke, UI readiness and Playwright run for `Portal.UiTests/FB-024-simple-ai-advanced.cs`. `.env.example` check is marked not applicable unless implementation adds new variables.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point at `specs/FB-024-simple-ai-advanced/plan.md`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: PASS.
- **BRD Product.Name counted**: PASS.
- **Feature Backlog item selected**: PASS.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS.
- **UI tests for UI changes scheduled**: PASS.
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

> Complete only if there are violations of the Constitution Check that have been explicitly agreed upon.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
