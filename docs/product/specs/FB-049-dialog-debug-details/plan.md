# Implementation plan: FB-049 Detailed dialog log in the Chat Session Debug Panel

** Branch**: `FB-049-dialog-debug-details` | **Date**: 2026-06-19 | ** Specification**: [spec.md](./spec.md)
**Input data**: specification from `specs/FB-049-dialog-debug-details/spec.md`

**Note**: This plan fills the `/speckit.plan` command for the FB-049 backlog feature.

## Summary

Implement persistent, session-scoped debug log for new Chat Session turns and show it to read-only snapshot`ChatSessions/Details` in the Debug Panel. Capture is performed only at the time of dialog processing if owner login/email sessionComplies with `ServiceDebugPanel__LoginPattern`; no online panel update is required.

Approach: add DB-backed essence `ChatSessionDebugLogEntry`, best-effort capture service `IChatSessionDebugLogService`, write points in orchestration/LLM/deterministic components andRead-only view model for the part panel. The log should include user and system messages, system prompts,LLM request/response data, full raw provider outputs after redaction secrets, and detailed deterministic resultscomponents: structured-data extraction, appointment draft parsing/merge, calendar booking decisions, validation blocks anderrors.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, LiteLLM streaming client, Bootstrap/INSPINIA, Font Awesome, xUnit/FluentAssertions, Playwright
**Warehouse**: MS SQL via EF Core; schema managed by `Database` project, then synchronized with remote target database via schema compare/sync; not EF migrations
**Testing**:
- `dotnet build Portal.sln --no-restore`
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB049|StructuredData|AppointmentDraft|CalendarAppointment"`
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB049`
**Target platform**: ASP.NET Core MVC web application
**Type of project**: ASP.NET Core MVC modular monolith + existing ChatWebApp runtime integration
**Productivity objectives**:
- for a non-`ServiceDebugPanel__LoginPattern` owner not to debug insert or build a heavy debug payload;
- read the panel only on the session details page on the `ChatSessionId` index;
- Long prompts/raw outputs display in scroll/expandable blocks without live polling and without SignalR;
- The debug entries record should not block a successful response to the user when the debug logging itself fails.
**Limitations**:
- Do not add new environment variables; use existing `ServiceDebugPanel__LoginPattern`
- Do not expand ChatWebApp UI or introduce a new frontend pipeline;
- Do not use EF migrations, all changes to the scheme through `Database`;
- raw provider outputs are retained in full, but auth headers, API keys, tokens, connection strings and other secrets must be sanitized/redacted.
- The existing runtime-only footer service debug panel from FB-038 does not become the data source for this feature.
**Scale/volume**: New SQL table and EF model, backend capture service, integration into chat/LLM/structured-data/appointment components, read-only Debug Panel on Chat Session Details, backend and UI tests.

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: The change remains in the existing MVC/Razor layers of `Portal`, without new backend services or SPA pipeline.
- **BRD Product.Name counted**: PASS refers to owner/operator diagnostics for Chat Session and does not change the public chatbot flow; see `docs/Product.Name-BRD.md` and backlog item FB-049.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md` contains '[] FB-049: Detailed dialog log in the Chat Session Debug Panel'.
- **Feature Backlog Closeout Planned**: PASS - After successful implementation and validation of exactly item FB-049 will be upgraded from `[ ]` to `[x]` to final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not a bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - spec directory and branch: `FB-049-dialog-debug-details`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS does not expand the market, billing, integration or public Product.Name scope.
- **UI/navigation agreed to plan**: PASS - spec captures the read-only Debug Panel on the Chat Session Details page without live updates and without separate navigation.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS is designed through existing `ibox`, tabs/collapse and code-like blocks.
- **Portal UI Conventions Complied with**: PASS - read-only change; confirmation dialog/notifications/state-changing actions are not required.
- **UILib examples reviewed for UI/navigation**: PASS - layout/panel/tabs/code-like blocks use `UILib/project_detail.html`, `UILib/tabs_panels.html`, `UILib/widgets.html`, `UILib/code_editor.html`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-049-dialog-debug-details.cs`; readiness check `GET http://localhost:64921/Chats`; run through compose if necessary.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific UI tests use `Portal.UiTests/UiBrowserLauncher.cs`, without direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no queues, microservices, background workouts or new storage systems.
- **Security/config/data Rules Complied with**: PASS - Access restricted to owner + `ServiceDebugPanel__LoginPattern`; secrets redacted; no new bootstrap settings.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE – No new environment variables, external connections, or secrets; an existing login pattern is used.
- **Database Project: Source of Truth for Schema**: PASS - A new table is added to `Database/dbo/Tables` and `Database.sqlproj`; the EF model is synchronized with the SQL definition.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE – The feature does not add business settings or rates.
- **Schema sync with remote target database planned**: PASS - quickstart captures schema compare/sync validation for new table and FK/indexes.
- **EF Core Models and Database Project aligned**: PASS - `ChatSessionDebugLogEntry` and mapping in `ApplicationDbContext` are designed together with the SQL table.
- **Logging and error handling planned**: PASS - debug capture best-effort; debug log write errors go to sanitized Serilog warning/error and do not break the chat response.
- Runtime service debug panel applied correctly**: PASS - FB-049 does not intentionally extend runtime-only footer debugbuffer. Use only general access rule `ServiceDebugPanel__LoginPattern`; session debug log is a separate persistent featurerequirement of FB-049 and described as DB-backed audit/debug artifact.
- **Tests/tests added or scheduled**: PASS - scheduled unit/integration tests in `Portal.Tests`, UI tests in `Portal.UiTests`, build, schema checks.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FB-049-dialog-debug-details/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── session-debug-log-contract.md
│   └── database-schema.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Data/
│   └── ApplicationDbContext.cs
├── Models/
│   └── ChatSessions/
│       ├── ChatSessionModels.cs
│       └── ChatSessionDashboardViewModels.cs
├── Services/
│   ├── ChatAi/
│   │   ├── ChatOrchestrationService.cs
│   │   ├── ChatPromptBuilder.cs
│   │   └── SimplePromptStructuredDataCollector.cs
│   ├── ChatSessions/
│   │   ├── ChatSessionDashboardQueryService.cs
│   │   └── ChatSessionDebugLogService.cs
│   ├── Calendars/
│   │   ├── AppointmentDraftService.cs
│   │   └── CalendarAppointmentCoordinator.cs
│   └── Diagnostics/
│       ├── ServiceDebugPanelAccess.cs
│       └── ServiceDebugPanelOptions.cs
├── Views/
│   └── ChatSessions/
│       └── Details.cshtml
└── wwwroot/
    └── css/style.css

Database/
├── Database.sqlproj
└── dbo/Tables/ChatSessionDebugLogEntries.sql

Portal.Tests/
└── ChatSessions/
    ├── FB049_ChatSessionDebugLogServiceTests.cs
    ├── FB049_LlmDebugLogTests.cs
    └── FB049_ChatSessionDashboardDebugTests.cs

Portal.UiTests/
└── FB-049-dialog-debug-details.cs
```

**Decision on structure**: new persistence entity is next to current Chat Session models; capture service- in `Services/ChatSessions` because it serves a session-scoped log and is called from multiple domain components; the UI remainsin the existing section of the session.

## Phase 0: Research

The research results are given in [research.md] (./research.md).

Key decisions:
- Use a separate `ChatSessionDebugLogEntries` table instead of extending `ChatSessionAiRuns` because the log includes heterogeneous events: messages, prompts, provider responses, parsing decisions, calendar validation and errors.
- Capture gate is executed in runtime processing by owner login/email via `IServiceDebugPanelAccess.IsEnabledForLogin(login)`.
- Raw provider outputs are saved entirely after redaction secrets; conventional cropping is allowed only for UI preview, but not for stored payload.
- UI shows snapshot from the database when you open the Details page; live SignalR/polling is not added.
- Retention coincides with lifetime Chat Session: deleting a session cascadingly removes debug entries.
- `ServiceDebugPanel__LoginPattern` is reused as access/capture feature flag; there are no new `.env` entries.

## Phase 1: Design

**Data model**: see [data-model.md](Z./data-model.md). Basic entity - `ChatSessionDebugLogEntry` with FK on `ChatSessions`, optional references onZZXPH2ZZ/ZZXPH3ZZ, category/component/stage/severity, content, raw provider output, details JSON, sequence number and timestamps.

**Contracts**:
- [session-debug-log-contract.md](./contracts/session-debug-log-contract.md) - backend capture contract, access rule, UI rendering contract.
- [database-schema.md](./contracts/database-schema.md) - SQL table, indexes, FK rules, sync validation.

**Quick start/checkout**: see [quickstart.md](./quickstart.md). Includes build/tests, readiness `GET http://localhost:64921/Chats`, running UI tests via compose oralready raised Portal, schema compare/sync checks, check no new `.env.example` variables and secret redaction.

**Backlog closeout**: after successful implementation, passing relevant tests and schema validation update exactly`FB-049` in `docs/Feature-Backlog.md` with `[ ]` on `[x]` until the final commit. If a blocker appears, leave `[ ]` andIdentify the blocker in the final report.

**Agent context**: Update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` so that reference to the plan points to `specs/FB-049-dialog-debug-details/plan.md`.

## Tracking complexity

There are no violations of the Constitution.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| N/A | N/A | N/A |
