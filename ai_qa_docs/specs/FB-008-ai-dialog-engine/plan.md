# Implementation Plan: AI Dialogue Engine

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
**Branch**: `FB-008-ai-dialog-engine` | **Date**: 2026-05-01 | **Spec**: [spec.md](spec.md)
**Input**: specification from `/specs/FB-008-ai-dialog-engine/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for FB-008.

## Summary

Implement the AI dialogue engine on top of the foundation from FB-005..FB-007: Portal UI for conditional branch rules in the existing editor of the chat template, Portal-hosted backend/API orchestration boundary for LiteLLM, streaming token relay in `ChatWebApp`, server-side validation/field detection, runtime AI persistence and integration checks against `litellm.corp.ltaresearch.com`Z with the ZZZH2PZZZZ model. `ChatWebApp` does not call LiteLLM directly; secrets are transmitted only through the local secret/environment mechanism.

## Technical Context

**Language/Version**: C# / .NET 8
**Primary Dependencies**: ASP.NET Core MVC/Razor in `Portal`, ASP.NET Core Razor Pages in ZZXPH1Z, EF Core, ASP.NET Core Identity, MS SQL, Serilog, ZZXPH4Z, Font Awesome, ZZPH5Z, Playwright UI tests via ZZXPH2Z, HTTP selected at the implementation stage of the standard ZZZZZ transport9
**Storage**: MS SQL via EF Core for runtime state and business/provider settings; schema controlled by `Database` project, then synchronized with remote target database via schema compare/sync; EF migrations prohibited
**Testing**: `dotnet build Portal/Portal.csproj --no-restore`, `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`, `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter <filter>`, `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_008_ai_dialog_engine`; before UI tests readiness check `GET http://localhost:64921/Chats`, if necessary run through `docker compose -f Util/docker-compose.yml up --build -d`
**Target Platform**: `Portal` ASP.NET Core MVC/API module + `ChatWebApp` ASP.NET Core Razor Pages in the current Solution
**Project Type**: modular monolith with separate `ChatWebApp` consistent; non-microservice architecture
**Performance Goals**: The first streamed tokens AI reply are visible to the client in 95% of local test dialogs within 3 seconds of sending a message; full response does not block the primary display
**Constraints**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow, no EF migrations; do not add a separate backend application, queue, workflow engine or new frontend build pipeline; do not store LiteLLM API key in tracked files, seed/settings database, UI or logs
**Scale/Scope**: one feature slice: Portal branch-rule UI and schema, backend orchestration module, LiteLLM streaming client boundary, ChatWebApp streaming UI, session field/completion persistence, observability, backend/schema/UI/integration tests and quickstart checks

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - `Portal` remains MVC/Razor/API module; `ChatWebApp` remains Razor Pages; no separate backend service is added.
- **BRD Product.Name counted**: PASS - coated with BRD 4, 5.0, 5.2.1, 5.2.3, 5.3, 5.4, 6.3 US-011 and 11 in part LiteLLM.
- **Feature Backlog item selected**: PASS - implemented by `docs/Feature-Backlog.md`, `ZFB-008: AI dialogue engine'.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `specs/FB-008-ai-dialog-engine`, branch `FB-008-ai-dialog-engine`.
- **MVP/US market/out-of-scope checked**: PASS - AI runtime is included in MVP; attachments, dashboard sessions, hybrid operator, exports/actions, campaigns and AI scoring/ranking are clearly outside scope.
- **UI/navigation agreed to plan**: PASS - Owner has selected Portal UI for conditional branch rules in the existing chat template editor; sidebar/topbar/breadcrumb/profile/search does not change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - branch-rule UI uses existing chat template tabs, `ibox`, Bootstrap controls and Font Awesome; no new UI framework is added.
- **Portal UI Conventions Complied with**: PASS - branch rules planned as tab/section by `docs/Portal-UI-Conventions.md`; notifications via shared stack; delete/deactivate by shared confirmation dialog.
- **UI tests for UI changes scheduled**: PASS - feature-specific file `Portal.UiTests/FB-008-ai-dialog-engine.cs` should cover the Portal branch-rule tab/form/error/save/delete states and `ChatWebApp` pending/streaming/finalized/error states; final launch via filter `FullyQualifiedName~FB_008_ai_dialog_engine`; readiness check `GET http://localhost:64921/Chats`; if necessary `docker compose -f Util/docker-compose.yml up --build -d`.
- **No accidental complication/distributed components**: PASS - LiteLLM is called via Portal-hosted module; contracts are allocated for future takeaway, but no new service/queue is introduced.
- **Security/config/data Rules Complied with**: PASS - API key only through secret/environment; business provider URL/model/settings in the database; prompt/output/logging guardrails without secrets and unnecessary PII.
- **Database Project: Source of Truth for Schema**: New AI/field/branch objects are planned in `Database/dbo/Tables`; no EF migrations.
- **Business settings/tariffs are stored in the database**: PASS - provider URL/model, token/message caps, retry policy and AI runtime settings in MS SQL.
- **Schema sync with remote target database planned**: PASS - controlled schema compare/sync as FB-004..FB-007; post-sync smoke checks listed.
- **EF Core Models and Database Project aligned**: PASS - `ApplicationDbContext` updates and SQL project objects planned together.
- **Logging and error handling planned**: PASS - stream start/completion/interruption, provider errors, validation, branch, completion and guardrails through Serilog without secrets/full transcript.
- **Tests/tests added or scheduled**: PASS - backend, schema, integration, Portal UI and ChatWebApp UI tests planned.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-008-ai-dialog-engine/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── ai-orchestration-api-contract.md
│   ├── chatwebapp-streaming-ui-contract.md
│   ├── conditional-branches-ui-contract.md
│   └── litellm-provider-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
Portal/
├── Controllers/
│   ├── ChatsController.cs                  # extend editor POST/actions for branch rules if current pattern keeps one controller
│   └── ChatOrchestrationController.cs      # or equivalent API controller/module for streaming orchestration
├── Data/
│   └── ApplicationDbContext.cs             # DbSet/model configuration for AI state, field values, branch rules, AI runs/settings
├── Models/
│   ├── Chats/
│   │   ├── ChatTemplateModels.cs           # branch-rule domain/EF-facing models if colocated with template models
│   │   └── ChatTemplateViewModels.cs       # branch-rule editor view models
│   └── ChatSessions/
│       ├── ChatSessionModels.cs            # AI/session field/run state extensions
│       └── ChatSessionContracts.cs         # orchestration contracts/DTOs where appropriate
├── Services/
│   ├── ChatAi/
│   │   ├── ChatOrchestrationService.cs
│   │   ├── LiteLlmStreamingClient.cs
│   │   ├── FieldExtractionService.cs
│   │   ├── FieldValidationService.cs
│   │   ├── CriticalityRetryService.cs
│   │   └── CompletionDetectionService.cs
│   └── Chats/
│       └── ConditionalBranchRuleService.cs
├── Views/
│   └── Chats/
│       ├── _EditorTabs.cshtml              # add Branches tab/header
│       ├── _EditorScripts.cshtml           # tab sync + branch-rule JS if needed
│       └── _BranchesTab.cshtml             # new branch-rule editor partial
└── wwwroot/
    ├── js/script.js                        # reuse shared confirmation/notifications, only small local hook if needed
    └── css/style.css                       # only if shared Portal styles require small addition

ChatWebApp/
├── Pages/
│   ├── Link.cshtml
│   └── Link.cshtml.cs                      # submit message and consume streaming events
├── Models/
│   └── ChatPageViewModels.cs               # streaming/pending/finalized/interrupted states
├── Services/
│   ├── ChatSessions/                       # existing session/token/limit services remain
│   └── ChatAi/
│       ├── ChatOrchestrationClient.cs      # calls Portal-hosted orchestration endpoint, not LiteLLM
│       └── ChatStreamEventModels.cs
└── wwwroot/
    └── css/chat.css                        # streaming reply and interrupted/error states if needed

Database/
└── dbo/Tables/
    ├── ChatSessionFieldValues.sql
    ├── ChatSessionAiRuns.sql
    ├── ChatTemplateConditionalBranchRules.sql
    ├── ChatTemplateConditionalBranchRuleFields.sql
    └── ProviderSettings.sql / RuntimeSettings.sql / SystemLimits.sql updates if needed

Portal.Tests/
├── ChatAi/
├── Chats/
└── ChatSessions/

Portal.UiTests/
├── FB-008-ai-dialog-engine.cs              # feature-specific Portal + ChatWebApp UI coverage for FB-008
├── ChatTemplateUiTests.cs                  # existing non-FB-008 template smoke tests
└── ChatWebAppDiagnosticsTests.cs           # existing non-FB-008 ChatWebApp smoke tests
```

**Structure Decision**: FB-008 extends existing Chat Template editor and `ChatWebApp/Pages/Link` instead of adding new navigation. AI orchestration lives under a Portal service/API module with isolated contracts so it can later be extracted without changing `ChatWebApp` behavior. Runtime state and branch rules are additive Database objects aligned with EF Core models.

## Phase 0: Research

- Resolved: `ChatWebApp` does not call LiteLLM directly; it calls Portal-hosted orchestration endpoint because secrets, prompt construction, server-side validation, ownership and state transitions must remain backend-controlled.
- Resolved: `ChatWebApp` must render streamed tokens incrementally; backend must relay LiteLLM stream events and emit explicit completion/interruption events.
- Resolved: integration target is `litellm.corp.ltaresearch.com` with model `llama3`; API key is supplied only via local secret/environment and never persisted in tracked files, DB seed/settings, UI output or logs.
- Resolved: conditional branches are in FB-008 scope and are edited inside the existing chat template editor, using Portal tab/notification/confirmation conventions.
- Resolved: field extraction can be AI-assisted, but collected/invalid/skipped/completed state is owned by deterministic backend validation and retry/completion services.
- Resolved: schema changes are additive: session field values, AI runs, branch rules and AI runtime setting rows/tables; no destructive changes to FB-001..
- Resolved: no EF migrations; Database project remains schema source of truth.

## Phase 1: Design

**Data model**: `ChatSessionFieldValue`, `ChatSessionAiRun`, `ChatTemplateConditionalBranchRule`, `ChatTemplateConditionalBranchRuleField`, AI runtime provider/settings rows, extensions to `ChatSession`/`ChatMessage` status semantics for AI streaming/finalization. Details in [data-model.md](data-model.md).

**Contracts**: [ai-orchestration-api-contract.md](contracts/ai-orchestration-api-contract.md) defines Portal-hosted streaming endpoint and event stream; [chatwebapp-streaming-ui-contract.md](contracts/chatwebapp-streaming-ui-contract.md) defines public chat UI states; [conditional-branches-ui-contract.md](contracts/conditional-branches-ui-contract.md) defines Portal editor behavior; [litellm-provider-contract.md](contracts/litellm-provider-contract.md) defines dev/test provider settings and secret boundary.

**Quickstart/checks**: [quickstart.md](quickstart.md) documents build/test commands, local secret setup for LiteLLM, Portal/ChatWebApp run, integration streaming smoke, feature-specific Playwright readiness/run for `Portal.UiTests/FB-008-ai-dialog-engine.cs` and Database checks.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-008-ai-dialog-engine/plan.md`.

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
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: PASS.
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
