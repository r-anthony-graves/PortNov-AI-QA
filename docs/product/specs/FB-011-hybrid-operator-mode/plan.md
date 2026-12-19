# Implementation plan: Operator hybrid mode

**Branch**: `FB-011-hybrid-operator-mode` | **Date**: 2026-05-06 | **Spec**: [spec.md](./spec.md)
**Input**: specification from `specs/FB-011-hybrid-operator-mode/spec.md`

## Summary

Implement MVP-slice hybrid operator mode over the FB-010 session dashboard: online appearance of new sessions in the `Sessions` list, online updates transcript/detail without reload, built-in operator controls on the session detail page, `Pause bot`, manual operator messages only in paused state and `Resume bot`. Technical approach: ASP.NET Core SignalR inside the existing `Portal` for owner UI, separate SignalR hub inside `ChatWebApp` for an already open client page, protected internal server-to-server endpoints for events `ChatWebApp -> Portal` and `Portal -> ChatWebApp`, additive Database changes for operator sender role and bot pause state, without microservices, queues, separate operator route and messages before operator pause.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core MVC, Razor Views, SignalR, HttpClient, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome  
**Storage**: MS SQL via EF Core for session/message/operator state; schema controlled by `Database` project, then synchronized with remote target database via schema compare/sync; EF migrations prohibited  
**Testing**: `dotnet build Portal.sln`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB011`; feature-specific Playwright tests in `Portal.UiTests/FB-011-hybrid-operator-mode.cs` via `Portal.UiTests/portal-ui.local.runsettings` after readiness check `GET http://localhost:64921/Chats`  
**Target Platform**: ASP.NET Core MVC web application `Portal` + existing `ChatWebApp` public chat project in the same Solution  
**Project Type**: ASP.NET Core MVC modular monolith with shared MS SQL data store for Portal and ChatWebApp  
**Performance Goals**: 95% of new sessions and client/operator messages appear on a second open surface without manual refresh within 3 seconds in a local/test environment; state-changing actions return understandable current state without duplicate corruption with two browser tabs  
**Constraints**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow; `ChatWebApp` -> `Portal` realtime notification and `Portal` -> `ChatWebApp` operator-message notification go only through secure internal endpoints with direction-specific shared secret/signature and minimal identifiers; do not add microservices, queues, separate, tabs, tabs, native ZZPH7 browser or new pageend  
**Scale/Scope**: FB-011 covers owner-only online list/detail updates, pause/resume bot state, manual operator messages only after pause, ChatWebApp display of operator messages, backend/UI tests and Database checks; parallel AI/operator sends without, session blocking team, ZZXPH6Z pause and remain outside the first MVP-slice export

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - Operator UI stays in Portal MVC/Razor with SignalR Hub inside Portal; client-facing live transcript uses SignalR Hub inside the existing ChatWebApp project.
- **BRD Product.Name counted**: PASS - `docs/Product.Name-BRD.md` section 5.5, US-013, US-014, US-015; FB-011 relies on US-018/ZZXPH2ZZ.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-011: Hybrid operator mode'.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch `FB-011-hybrid-operator-mode`, spec dir `specs/FB-011-hybrid-operator-mode`.
- **MVP/US market/out-of-scope checked**: PASS spec captures the MVP/US market and excludes blocking, export, team inbox, assignment, SLA/presence and parallel send without pause from the first slice.
- **UI/navigation agreed to plan**: PASS - Operator UI is built into existing session detail; separate operator page and tabs are rejected; `Sessions` list receives compact online state indicators.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - use `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap forms/buttons/table and Font Awesome icons.
- **Portal UI Conventions Complied with**: PASS - tabs do not apply; pause/resume use standard confirmation dialog if issued as significant state-changing controls; notifications use standard notification stack for send/reconnect/errors.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-011-hybrid-operator-mode.cs`, readiness `GET http://localhost:64921/Chats`, compose startup if necessary.
- **Playwright browser-launch contract saved**: PASS - feature-specific tests must use `Portal.UiTests/UiBrowserLauncher.cs`, without direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - SignalR is built into existing Portal and ChatWebApp processes; cross-process notifications are implemented as minimal internal HTTP calls without queues, backplane and new services.
- **Security/config/data Rules Complied with**: PASS - Identity auth, owner-scoped Portal hub groups, client-session-scoped ChatWebApp hub groups, owner filter for reads/actions, POST + antiforgery for state-changing MVC actions/API endpoints; internal notifications are validated by ZZXPH2Z and DB re-read.
- **`.env.example` Updated for New Connections/Integrations**: PASS - planned `PortalRealtime__*` and `ChatWebAppRealtime__*` placeholders in app-specific and compose env examples.
- **Database Project: Source of Truth for Schema**: PASS - schema changes planned in `Database`, not EF migrations.
- **Business settings/tariffs are stored in the database**: PASS - operator message max length uses existing DB-backed chat message limit unless a future DB-managed limit is agreed.
- **Schema sync with remote target database planned**: PASS - schema compare/sync plan against development/test MS SQL target, verify additive enum/state changes and no destructive operations.
- **EF Core Models and Database Project aligned**: PASS - plan requires synchronized enum/property changes in C# and SQL check constraints/defaults.
- **Logging and error handling planned**: PASS - Serilog events for hub connect/disconnect, online updates, pause/resume, operator message accept/reject, AI skipped while paused, forbidden and conflicts.
- **Tests/tests added or scheduled**: PASS - backend state/ownership/concurrency/schema tests and Playwright online UI tests.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-011-hybrid-operator-mode/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── hybrid-operator-mode.md
└── checklists/
    └── requirements.md
```

### Source Code (repository root)

```text
Portal/
├── Controllers/
│   └── ChatSessionsController.cs             # existing list/detail + operator POST/online JSON endpoints
├── Hubs/
│   └── ChatSessionHub.cs                     # SignalR owner/session groups for online updates
├── Models/ChatSessions/
│   ├── ChatSessionModels.cs                  # operator sender role/state fields
│   └── ChatSessionDashboardViewModels.cs     # online/operator view models
├── Services/ChatSessions/
│   ├── ChatSessionDashboardQueryService.cs   # online snapshots and detail mapping
│   ├── ChatSessionOperatorService.cs         # pause/resume/send operator message
│   ├── ChatSessionRealtimeEventService.cs    # validates internal events and builds DB-backed snapshots
│   ├── ChatSessionRealtimeNotifier.cs        # owner-scoped hub notifications
│   └── ChatWebAppRealtimeNotificationClient.cs # Portal -> ChatWebApp internal notification client
├── Services/ChatAi/
│   └── ChatOrchestrationService.cs           # skip new AI reply while paused
├── Views/ChatSessions/
│   ├── Index.cshtml                          # online list update hooks/state indicators
│   └── Details.cshtml                        # embedded operator controls
├── Views/Shared/
│   └── _ConfirmationDialog.cshtml            # existing shared confirmation
└── wwwroot/
    └── js/
        └── chat-session-realtime.js          # local or shared SignalR client behavior

ChatWebApp/
├── Hubs/
│   └── ChatClientSessionHub.cs               # SignalR client-session groups for public transcript updates
├── Services/
│   ├── PortalRealtimeNotificationClient.cs    # ChatWebApp -> Portal internal notification client
│   └── ChatWebAppRealtimeEventService.cs      # validates Portal events and builds DB-backed client snapshots
├── Pages/
│   └── Link.cshtml                           # render operator messages in transcript
├── wwwroot/
│   └── js/
│       └── chat-client-session-realtime.js    # ChatWebApp client transcript SignalR behavior
└── Services/ChatSessions/
    └── ChatSessionService.cs                 # include operator messages in transcript items

Database/
└── dbo/Tables/
    ├── ChatSessions.sql                      # bot pause/operator audit state
    └── ChatMessages.sql                      # Operator sender role check constraint

Portal.Tests/
└── ChatSessions/
    └── ChatSessionOperatorTests.cs           # state, ownership, validation, schema

Portal.UiTests/
└── FB-011-hybrid-operator-mode.cs            # online list/detail + operator flow tests via UiBrowserLauncher
```

**Structure Decision**: keep operator mode in `ChatSessions` feature area because FB-011 extends FB-010 list/detail. Use a SignalR hub in `Portal/Hubs` for owner browser online list/detail updates, and a separate SignalR hub in `ChatWebApp/Hubs` for the public client transcript that is already open in the customer's browser. Because the two apps are separate processes, `ChatWebApp` notifies `Portal` through a protected internal HTTP endpoint for new sessions/client messages, and `Portal` notifies `ChatWebApp` through protected minimal API endpoint `POST /internal/operator-message-events` mapped in `ChatWebApp/Program.cs` for accepted operator messages. Each receiver validates the notification, reloads trusted DB-backed snapshots and only then publishes SignalR updates to its own browser clients. State-changing Portal operations remain normal authenticated server actions/services with antiforgery validation. Database changes are limited to session/message tables and synchronized with EF Core models.

## Phase 0: Research

- SignalR vs polling/SSE for Portal online updates -> resolved in [research.md](./research.md): use ASP.NET Core SignalR inside Portal monolith with owner/session groups.
- Cross-process ChatWebApp-to-Portal notifications -> resolved in [research.md](./research.md): `ChatWebApp` calls protected internal `Portal` endpoint with shared secret/signature; `Portal` re-reads trusted DB snapshots before SignalR publish.
- Portal-to-ChatWebApp operator-message notifications -> resolved in [research.md](./research.md): `Portal` calls protected internal `ChatWebApp` endpoint with separate shared secret/signature; `ChatWebApp` re-reads trusted DB snapshots before SignalR publish to client-session group.
- Operator pause state data model -> resolved in [research.md](./research.md): additive `ChatSessions` bot control state fields with default active state and audit timestamps/user id.
- Operator message sender role -> resolved in [research.md](./research.md): extend `ChatMessageSenderRole` and SQL check constraint with `Operator`; no edit/delete history.
- Pause behavior during active AI streaming -> resolved in [research.md](./research.md): current stream completes; future client messages skip AI while paused.
- Online list/detail ownership -> resolved in [research.md](./research.md): hub connections join only current Identity owner group and owned session groups; notifications carry row/message snapshots already filtered by owner.
- UI placement and controls -> resolved in [research.md](./research.md): embedded controls in existing Details page, compact list indicators, no tabs/route.
- Database/schema process -> resolved in [research.md](./research.md): additive Database project changes, no EF migrations, schema compare/sync validation.

## Phase 1: Design

**Data model**: add operator sender role, bot control state fields on `ChatSession`, operator event/audit representation, SignalR snapshot DTOs and operator form/view models; documented in [data-model.md](./data-model.md).

**Contracts**: MVC/SignalR/UI contract for `/ChatSessions`, `/ChatSessions/{sessionId}`, operator POST actions, internal ChatWebApp-to-Portal and Portal-to-ChatWebApp notification endpoints, Portal and ChatWebApp SignalR hub events, ChatWebApp transcript rendering and error states documented in [contracts/hybrid-operator-mode.md](./contracts/hybrid-operator-mode.md).

**Quickstart/checks**: build, backend tests, UI readiness/Playwright flow, `.env.example` non-applicability and Database schema compare/sync checks documented in [quickstart.md](./quickstart.md).

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-011-hybrid-operator-mode/plan.md`.

## Constitution Check

*Post-design re-check.*

- **Architecture of MVC/Razor**: PASS - design uses existing Portal MVC/Razor and in-process SignalR, plus an in-process ChatWebApp SignalR hub for the existing client page.
- **BRD Product.Name counted**: PASS - maps to BRD 5.5 and US-013/014/015.
- **Feature Backlog item selected**: PASS - FB-011.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - existing detail page embedding is fixed.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - no tabs; confirmation/notifications via shared Portal patterns.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-011-hybrid-operator-mode.cs`.
- **Playwright browser-launch contract saved**: PASS - use shared `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS - no queues/microservices; only protected internal HTTP notifications between existing projects.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: PASS - `PortalRealtime__*` and `ChatWebAppRealtime__*` placeholders planned.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: PASS.
- **Schema sync with remote target database planned**: PASS.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

There are no violations of Constitution Check.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
