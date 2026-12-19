# Implementation plan: RAG-bot of technical support

** Branch**: `FB-046-support-chat-rag` | **Date**: 2026-06-14 | ** Specification**: `specs/FB-046-support-chat-rag/spec.md`  
**Input data**: specification from `specs/FB-046-support-chat-rag/spec.md`

## Summary

Connect your existing low-left support-chat widget from FB-045 to real support bot via Portal backend. browserSend a message, bounded message history and sanitized ZZXPH0Z max 65,536 characters only in Portal;adds system prompt, calls OpenAI-compatible LiteLLM endpoint ZZXPH1ZZ/ZZXPH2ZZ with `Bot__Model=support`, `stream=true` and RAG tool `file_search`+ `pgvector-local`, then throws the chunks/tokens back into widget via `text/event-stream`. Messages, snapshots and raw provider payloadIt is stored in Database/files/browser storage.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, existing ZZXPH0ZZ/LiteLLM streaming patterns, Playwright in `Portal.UiTests` via `UiBrowserLauncher`  
**Warehouse**: MS SQL/EF Core is not used for support-chat messages or `current_page`; `Database` schema does not change  
**Testing**: xUnit/FluentAssertions in `Portal.Tests`; Playwright in ZZXPH1Z; optional integration smoke gated by environment flag for real LiteLLM endpoint  
**Target platform**: ASP.NET Core web application `Portal`  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: The first streamed chunk/token should be displayed in widget without reload; backend tests capture streaming events, UI tests capture incremental rendering. Formal SLAs are not introduced.  
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, existing layout/sidebar/topbar, Identity flow, antiforgery, Database-project schemaworkflow; browser does not call LiteLLM directly; do not add queue, separate backend service, new fronten d dpipeline or DB persistence  
**Scale/volume**: one feature slice: support-chat request DTOs, `Bot__*` configuration, support bot streaming client/service, controller SSE endpoint, widget JS streaming/current_page capture, `.env.example` docs, backend/UI/optional integration tests

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS implementation remains in `Portal` through MVC controller, Razor partial and `wwwroot/js/script.js`.
- **BRD Product.Name counted**: PASS is covered by BRD 1, 2, 3.1, 4, 5.4, 7, 9 and 11 in the web-first Portal UX, LiteLLM AI dependency, server-side orchestration boundary, security and observability parts.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-046: RAG support bot'.
- **Feature Backlog Closeout Planned**: PASS – After successful implementation and validation, `FB-046` must be upgraded from `[ ]` to `[x]` until final commit; blocker item remains open.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not a bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch/spec directory `FB-046-support-chat-rag`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - support bot improves self-service onboarding of Portal users; SLA, operator inbox, attachment support and persistence outside scope.
- **UI/navigation agreed to plan**: PASS spec captures reuse lower-left FB-045 widget, without new pages, tabs, drawer, modal or navigation.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - saved existing support chat partial/style; changes only to behavior/state.
- **Portal UI Conventions Complied with**: tabs/confirmation dialog does not apply; recoverable errors remain in the inline error region widget or existing notification pattern.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/chat_view.html` small-chat reference saved from FB-045.
- **UI tests for UI changes scheduled**: PASS - add/update `Portal.UiTests/FB-046-support-chat-rag.cs`; readiness `GET http://localhost:64921/Chats`; launch via compose if necessary.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific UI tests use `Portal.UiTests/UiBrowserLauncher.cs`; direct `playwright.Chromium.LaunchAsync(...)` is prohibited.
- **No accidental complication/distributed components**: PASS - new backend service is not entered; Portal calls the existing LiteLLM-compatible endpoint via `HttpClient`, without queues/workflow engines.
- **Security/config/data Rules Complied with**: API key remains server-side `LiteLlm__ApiKey`; ZZXPH1ZZ/ZZXPH2ZZ non-secret bootstrap settings; logs without raw message/current_page/provider payload.
- **`.env.example` Updated for New Connections/Integrations**: PASS (planned) - update `Portal/.env.example` and `Util/.env.portal.example`: `Bot__BaseUrl=http://192.168.0.234:4000`, `Bot__Model=support`; do not add real secrets.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - schema changes are missing.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - `Bot__*` are bootstrap integration settings, not business rates/limits.
- **Schema sync with remote target database planned**: NOT APPLICABLE - Database schema does not change; check for no diff.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE - EF models do not change.
- **Logging and error handling planned**: PASS - events for accepted/context sanitized/stream started/first token/completed/interrupted/failed; user recoverable errors without secrets.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - FB-046 does not use service debug panel; Serilog and UI error state are sufficient.
- **Tests/tests added or scheduled**: PASS - backend tests, UI tests, optional integration smoke, env docs checks, no Database diff checks.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FB-046-support-chat-rag/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── support-chat-stream-contract.md
│   └── bot-configuration-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── SupportChatController.cs
├── Models/
│   └── SupportChat/
│       ├── SupportChatMessageFormViewModel.cs
│       ├── SupportChatStreamRequestViewModel.cs
│       └── SupportChatStreamEventViewModel.cs
├── Services/
│   └── SupportChat/
│       ├── BotOptions.cs
│       ├── BotOptionsResolver.cs
│       ├── SupportChatCurrentPageSanitizer.cs
│       ├── SupportChatPromptBuilder.cs
│       ├── SupportChatStreamingClient.cs
│       └── SupportChatStreamingService.cs
├── Views/
│   └── Shared/
│       └── _SupportChatWidget.cshtml
└── wwwroot/
    ├── css/style.css
    └── js/script.js

Portal.Tests/
├── SupportChat/
│   └── FB046_SupportChatRagTests.cs
└── Configuration/
    └── EnvConfigurationTests.cs

Portal.UiTests/
└── FB-046-support-chat-rag.cs
```

**Decision on structure**: support-chat receives a separate `Portal/Services/SupportChat` boundary because `ChatOrchestrationService` is associated with client-sidechat sessions, quotas, persistence and structured data. style/pattern existing LiteLLM streaming/SSE, but withoutDB-backed chat-session state. Provider request DTO/building logic remains inside `SupportChatStreamingService`; separate request-builder fileIt's not created.

## Phase 0: Research

- Support bot streaming boundary -> resolved in `research.md`.
- Bot configuration and fallback -> resolved in `research.md`.
- OpenAI-compatible request shape with RAG tools/current_page -> resolved in `research.md`.
- `current_page` sanitization and limits -> resolved in `research.md`.
- Widget streaming transport -> resolved in `research.md`.
- Persistence/no Database impact -> resolved in `research.md`.

## Phase 1: Design

**Data model**: runtime-only DTOs/view models: `SupportChatStreamRequest`, `SupportChatHistoryItem`, `SupportChatStreamEvent`, `BotOptions`, `SupportBotRequest`, `SupportBotMessage`, Z`SupportBotTool`. Persistent EF/Database entities are not added.

**Contracts**: `contracts/support-chat-stream-contract.md` describes browser -> Portal SSE endpoint, Portal -> LiteLLM request, SSE event types and UI states; `contracts/bot-configuration-contract.md` describes `Bot__BaseUrl`, `Bot__Model`, fallback on `LiteLlm__BaseUrl` and secret boundary `LiteLlm__ApiKey`.

**Quick start/checkout**: `quickstart.md` captures build, backend tests, UI readiness/compose, UI tests, `.env.example` checks, optional real endpoint smoke with `RUN_SUPPORT_BOT_INTEGRATION=true`, no Database diff checks and cleanup.

**Backlog closeout**: after successful implementation and validation update exactly item `FB-046` in `docs/Feature-Backlog.md` on `[x]` tofinal commit. If build/tests/UI/provider verification is blocked, leave `[ ]` and specify the blocker in the quickstart/final report.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to refer to `specs/FB-046-support-chat-rag/plan.md`.

## Constitutional review after Phase 1

- **Architecture of MVC/Razor**: PASS design artifacts use the current Portal MVC/Razor/static assets layout.
- **UI/navigation/UILib**: PASS - no new navigation; existing lower-left widget and `UILib/chat_view.html` reference retained.
- **Security/config/data**: PASS - secret boundary, `Bot__*` env docs, current_page sanitization, no DB persistence and no raw payload logging recorded in contracts/quickstart.
- **Database workflow**: PASS/NOT APPLICABLE - schema changes absent; quickstart includes no-diff check.
- **Testing/verification**: PASS - backend/UI/env/no-DB/optional integration checks are planned.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
