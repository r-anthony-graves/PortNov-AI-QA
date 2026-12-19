# Implementation Plan: Quick Setup Agent

** Branch**: `FB-071-quick-setup-agent` | **Date**: 2026-08-13 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FB-071-quick-setup-agent/spec.md`

## Summary

Implement the authorized `Quick Setup` section in `Portal` immediately after `Dashboard`: fixed-height chat-like master`ChatWebApp`, which shows the English start message, list only active `SystemPromptTemplates`, accepts System selectionTemplate, or free description, requires in-chat confirmation before creating any artifacts and then through the general public.The mechanisms are created by the usual `ChatTemplate`, optional ZZXPH6ZZ/ZZXPH7ZZ and default `ChatLink`. Full raw dialogs are saved in MS SQLindefinitely for product analysis and are not used to restore a UI session.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, existing `ChatWebApp` chat styling references, existing LiteLLM-compatible HTTP configuration, existing `IActiveChatQuotaService`, `IChatLinkService`, `ICalendarSettingsService`, `IChatTemplateCalendarSettingsService`, `ISystemPromptTemplateCatalogService`, `ILinkMessageTemplateService`  
**Warehouse**: MS SQL via EF Core for quick setup conversation/transcript analysis data and existing artifact tables; schemamanaged by the `Database` project, then synchronized with the target database via schema compare/sync; EF migrations are prohibited;ZZXPH1ZZ/DACPAC is verified through Visual Studio MSBuild with SSDT  
**Testing**: `dotnet build Portal/Portal.csproj --no-restore`; `Portal.Tests` for orchestrator, agent contract/parser, template selection, calendar intent, confirmationgate, atomic/idempotent finalization, transcript persistence, model override and owner scoping; `Portal.UiTests/FB-071-quick-setup-agent.cs` via `UiBrowserLauncher.cs` forsidebar/page/chat flows; Database/full-solution check via Visual Studio MSBuild with SSDT, for example `MSBuild.exe Portal.sln /restore:false`  
**Target platform**: ASP.NET Core web application `Portal`; `ChatWebApp` does not change except by using its URL via the existing Chat Link model.  
**Type of project**: ASP.NET Core MVC modular monolith with common Database project as source of truth circuit  
**Productivity objectives**: one Quick Setup turn performs no more than one LiteLLM request bound by transcript/template context,indexed transcript writes and no user-facing resume query; artifact finalization performs one confirmation-gatedtransaction and does not block external services beyond configured LiteLLM and database  
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, existing layout/sidebar/topbar/Identity flow, Database-project workflow, no EF migrations, noattachments/file upload, no new microservice/queue/frontend framework, no UserPromptTemplates in Quick Setup prompt/context, no raw transcript bodies inSerilog/runtime debug logs, no ordinary user-facing transcript analysis UI  
**Scale/volume**: new MVC controller/view/view models/static CSS/JS in `Portal`, new quick setup services under `Portal/Services/QuickSetup`, additive EF models and Database tables, `.env.example` updates, backend/UI/schema tests and Feature Backlog closeout

## Constitutional review

GATE: Passed before Phase 0 research and retested after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - The feature remains inside the existing `Portal` MVC/Razor app; no new frontend stack, microservice or separate worker process is added.
- **BRD Product.Name counted**: PASS spec refers to `docs/Product.Name-BRD.md` sections 1, 2, 3.1, 4, 5.2.1, 5.2.2, 5.2.3, 5.4, 6.2 US-003/US-004/US-006 and existing calendar booking capacity.
- **Feature Backlog item selected**: `docs/Feature-Backlog.md` contains open item `FB-071: Quick Setup agent`.
- **Feature Backlog Closeout Planned**: PASS - After successful implementation and validation, exactly item `FB-071` will be upgraded from `[ ]` to `[x]` until final commit; blocker item remains open.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not a bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec directory are `FB-071-quick-setup-agent`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - Feature accelerates US-market MVP time-to-first-template; team accounts, native mobile, billing invoices, HIPAA workflow, Google Calendar and formal SLA remain out of scope.
- **UI/navigation agreed to plan**: PASS spec captures a separate sidebar item after `Dashboard`, fixed-height chat panel, no attachments and in-chat confirmation.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - new page uses `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap form/buttons and Font Awesome.
- **Portal UI Conventions Complied with**: PASS - native ZZXPH0ZZ/ZZXPH1ZZ is not used; Quick Setup artifact confirmation is an in-chat assistant summary/action; notifications use ZZXPH2ZZ/ZZXPH3ZZ where page-level result is needed; no new tabs/page banners.
- **UILib examples reviewed for UI/navigation**: PASS - spec records `UILib/layouts.html`, `UILib/chat_view.html`, `UILib/form_basic.html`, `UILib/form_wizard.html`, `UILib/notifications.html`; implementation also follows `ChatWebApp/Pages/Link.cshtml` and `ChatWebApp/wwwroot/css/chat.css`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-071-quick-setup-agent.cs` for nav order, initial message/System Template list, selected template flow with confirmation, custom flow, calendar-name flow, link rendering/opening, page-leave reset, fixed-height transcript, no attachment controls and desktop/mobile layout; readiness check `GET http://localhost:64921/Chats`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature tests use `Portal.UiTests/UiBrowserLauncher.cs` and do not call `playwright.Chromium.LaunchAsync(...)` directly.
- **No accidental complication/distributed components**: PASS - Quick Setup is an in-process MVC/service feature; no external queue/workflow engine.
- **Security/config/data Rules Complied with**: PASS - authenticated/owner-scoped endpoints, antiforgery on state changes, existing LiteLLM host/key, new model-only env override, raw transcripts only in dedicated DB tables, sanitized logs.
- **`.env.example` Updated for New Connections/Integrations**: PASS - update `Portal/.env.example` and `Util/.env.portal.example` with `QuickSetupAgent__Model=gpt-oss:120b-cloud`; no new host/key secret.
- **Database Project: Source of Truth for Schema**: PASS - additive quick setup transcript tables are planned in `Database/dbo/Tables` and `Database.sqlproj`; EF migrations remain forbidden.
- **Database project does not include environment-specific SQL security bindings**: PASS - no SQL users/logins/server principals/role memberships are planned.
- **SSDT/MSBuild check selected correctly**: PASS - Database/full-solution validation uses Visual Studio MSBuild with SSDT, e.g. `MSBuild.exe Portal.sln /restore:false`; `dotnet build Portal.sln` is not used as `.sqlproj` validation.
- **Business settings/tariffs are stored in the database**: PASS - existing Chat Template quotas and link generation rules stay DB-backed; Quick Setup adds only bootstrap model override.
- **Schema sync with remote target database planned**: PASS - quickstart covers additive schema compare/sync and post-sync smoke checks.
- **EF Core Models and Database Project aligned**: PASS - planned `ApplicationDbContext` DbSets/configuration mirror SQL tables, indexes, constraints and FKs.
- **Logging and error handling planned**: PASS - Serilog safe categories for page opened, catalog loaded, agent turn, calendar intent, confirmation, artifact finalization, failure/status; no raw bodies/secrets.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - FB-071 uses Serilog and dedicated transcript tables; service debug panel is not required.
- **Tests/tests added or scheduled**: PASS - backend, DB/schema, UI and env-example checks are documented in quickstart.
- **Documentation and specifications in Russian**: PASS - planning artifacts are Russian; identifiers remain English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-071-quick-setup-agent/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── artifact-finalization-contract.md
│   ├── quick-setup-agent-contract.md
│   └── quick-setup-ui-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source code from the repository root

```text
Database/
├── Database.sqlproj
└── dbo/Tables/
    ├── QuickSetupConversations.sql
    └── QuickSetupConversationMessages.sql

Portal/
├── Program.cs                                      # register Quick Setup services/settings/client
├── Controllers/
│   └── QuickSetupController.cs                    # authenticated page and AJAX/POST endpoints
├── Data/
│   └── ApplicationDbContext.cs                    # DbSets/configuration for Quick Setup transcript entities
├── Models/
│   └── QuickSetup/
│       ├── QuickSetupModels.cs                    # EF entities/enums
│       └── QuickSetupViewModels.cs                # page/AJAX DTOs
├── Services/
│   └── QuickSetup/
│       ├── QuickSetupConversationService.cs       # start/reset/persist raw messages/status
│       ├── QuickSetupAgentOrchestrator.cs         # state machine for template/custom/calendar/confirmation
│       ├── QuickSetupAgentClient.cs               # LiteLLM-compatible non-streaming JSON request
│       ├── QuickSetupAgentSettingsResolver.cs     # existing base/key + QuickSetupAgent__Model override
│       ├── QuickSetupPromptBuilder.cs             # System Templates examples + no User Templates
│       ├── QuickSetupAgentResponseParser.cs       # strict JSON contract validation/fallback errors
│       ├── QuickSetupCalendarIntentDetector.cs
│       ├── QuickSetupArtifactFinalizer.cs         # confirmation-gated, idempotent artifact transaction
│       └── QuickSetupPublicUrlBuilder.cs          # derive URL from created ChatLink/server config
├── Views/
│   ├── QuickSetup/
│   │   └── Index.cshtml
│   └── Shared/
│       └── _Navigation.cshtml                     # add Quick Setup after Dashboard
└── wwwroot/
    ├── css/style.css                              # scoped quick-setup/chat-panel styles
    └── js/quick-setup.js                          # transcript/composer/template/confirmation flow

Portal.Tests/
└── QuickSetup/FB071_*.cs

Portal.UiTests/
└── FB-071-quick-setup-agent.cs

Portal/.env.example
Util/.env.portal.example
```

**Decision on structure**: Quick Setup gets a separate `Portal.Services.QuickSetup` boundary because it coordinates AI, transcriptpersistence and artifact creation across Chats/Calendars/Links, but artifact ownership remains in existing domain services. UI is anormal authenticated MVC page. Transcript persistence is additive business analysis data, so it requires EF models andmatching Database project tables.

## Phase 0: Research

- UI/navigation and styling -> resolved in [research.md](research.md): standalone Portal page, sidebar item after Dashboard, INSPINIA/Bootstrap `ibox` shell and adapted ChatWebApp message/composer classes without attachments.
- System template source -> resolved in [research.md](research.md): active `SystemPromptTemplates` only; `UserPromptTemplates` excluded from list and prompt examples.
- Inference configuration -> resolved in [research.md](research.md): `QuickSetupAgent__Model` overrides only model name; existing LiteLLM base URL and API key remain source of host/key; fallback to existing `LiteLlm__Model` if absent.
- Agent contract and prompt shape -> resolved in [research.md](research.md) and [contracts/quick-setup-agent-contract.md](contracts/quick-setup-agent-contract.md): strict JSON response with phase, assistant message, draft template, calendar intent/name request and setup summary; generated prompt uses MVP simple prompt markers.
- Selected template flow -> resolved in [research.md](research.md): deterministic draft from selected System Template, no template-content questions, still requires setup summary confirmation.
- Calendar-backed flow -> resolved in [research.md](research.md): clear scheduling/booking/event intent only; ask only `Calendar name`, then show summary confirmation, then create Calendar/default assignment after confirmation.
- Artifact finalization -> resolved in [research.md](research.md) and [contracts/artifact-finalization-contract.md](contracts/artifact-finalization-contract.md): one confirmation-gated idempotent finalization transaction that uses existing domain services and rolls back if required template/calendar/link creation fails.
- Transcript persistence/reset -> resolved in [research.md](research.md) and [data-model.md](data-model.md): start fresh visible dialog on each GET, abandon previous non-terminal Quick Setup conversations for owner, persist raw messages indefinitely for analysis only.
- Database/schema process -> resolved in [quickstart.md](quickstart.md): additive tables, no EF migrations, SSDT/MSBuild validation and controlled schema sync.

## Phase 1: Design

**Data model**: `QuickSetupConversation` and `QuickSetupConversationMessage` are defined in [data-model.md](data-model.md). Created artifacts stay in existing `ChatTemplates`, `Calendars`, `ChatTemplateCalendarSettings` and `ChatLinks`.

**Contracts**: [contracts/quick-setup-ui-contract.md](contracts/quick-setup-ui-contract.md) covers MVC/AJAX endpoints, DTOs, antiforgery and UI state transitions; [contracts/quick-setup-agent-contract.md](contracts/quick-setup-agent-contract.md) covers LiteLLM request/response JSON contract and prompt constraints; [contracts/artifact-finalization-contract.md](contracts/artifact-finalization-contract.md) covers confirmation, idempotency, transaction sequence and failure semantics.

**Quick start/checkout**: [quickstart.md](quickstart.md) documents implementation checkpoints, app build, backend tests, UI test readiness/compose flow, `.env.example` verification, Database/SSDT validation, schema sync smoke checks and Feature Backlog closeout.

**Backlog closeout**: after successful implementation and verification, update exactly `FB-071` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If any blocker remains, keep `[ ]` and record blocker/follow-up in the final implementation report.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-071-quick-setup-agent/plan.md`.

## Tracking complexity

There are no violations of Constitution Check.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
