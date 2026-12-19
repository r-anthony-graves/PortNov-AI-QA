# Implementation plan: Basic ChatWebApp client

**Branch**: `FB-007-basic-chatwebapp` | **Date**: 2026-05-01 | **Spec**: [spec.md](spec.md)
**Input**: specification from `/specs/FB-007-basic-chatwebapp/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for FB-007.

## Summary

Implement the basic client `ChatWebApp`: public opening chat link without registration, password gate for secure links, mobile-first chat UI with single-line composer and Send button, saving anonymous client session and ordered transcript in the common MS SQL database, static system acknowledgement to FB-008, as well as strict blocking of further messages when deactivating link after the session starts. AI orchestration, field tracking, attachments, Portal session dashboard and completion/export flows remain outside scope.

## Technical Context

**Language/Version**: C# / .NET 8
**Primary Dependencies**: ASP.NET Core Razor Pages in `ChatWebApp`, ASP.NET Core MVC/Razor in ZZXPH1Z, EF Core, ASP.NET Core Identity password hashing APIs for password where compatible verification with existing ZZH3Z storage, MS SQL, Serilog, ZZXPH5Z, Playwright UI tests via ZZXPH2Z
**Storage**: common MS SQL database; runtime access via EF Core and ZZXPH0ZZ/shared model boundary; schema is source of truth in `Database` project; EF migrations prohibited; message/session limits stored in database-backed settings
**Testing**: `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`, `dotnet build Portal/Portal.csproj --no-restore`, `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore`, `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <filter>`; before UI tests check `http://localhost:64921/Chats`, if necessary, lift Portal standard command from `AGENTS.md`Z
**Target Platform**: `ChatWebApp` ASP.NET Core Razor Pages web app + `Portal` ASP.NET Core MVC API/data module on.NET 8
**Project Type**: current Solution with modular `Portal` and separate `ChatWebApp` agreed upon; non-microservice architecture
**Performance Goals**: active link opens and shows chat UI in less than 3 seconds for 95% of test clients with available database; sending a message to transcript in less than 1 second with normal local MVP load
**Constraints**: save `Portal` route `{controller=Home}/{action=Main}/{id?}`, existing Identity flow, layout/sidebar/topbar, Database-project schema workflow; do not add EF migrations, separate backend application, queues, realtime framework or frontend build pipeline; `ChatWebApp` does not require customer registration and does not write ZZXPH4Z body in logs
**Scale/Scope**: one feature slice: schema + EF models for sessions/messages, shared/session services, `ChatWebApp` password gate and chat UI, static acknowledgement, session token/browser-session handling, validation, observability, backend/schema/UI and quickstart checks

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - `ChatWebApp` remains Razor Pages, `Portal` remains MVC/Razor/API module; no new backend service is added.
- **BRD Product.Name counted**: PASS - coated with BRD 3.3, 4, 5.2.2, 5.4 in preparation, 6.3 US-009/US-010/US-011.
- **Feature Backlog item selected**: PASS is implemented by FB-007: Basic ChatWebApp client.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `specs/FB-007-basic-chatwebapp`, branch `FB-007-basic-chatwebapp`.
- **MVP/US market/out-of-scope checked**: PASS - client web chat is included in MVP; AI runtime, attachments, Portal dashboard, export/actions and campaigns are clearly outside scope.
- **UI/navigation agreed to plan**: PASS - the owner has chosen single-line composer + Send, static acknowledgement and blocking messages after deactivation of the link.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: Portal UI does not change; `ChatWebApp` uses its own lightweight responsive UI without new frontend dependencies.
- **Portal UI Conventions Complied with**: NOT APPLICABLE for Portal UI - FB-007 does not add Portal tabs/dialogs/notifications; `ChatWebApp` does not use Portal layout.
- **No accidental complication/distributed components**: PASS - Uses existing Solution and shared database; separate microservices, queues and realtime infra are not added.
- **Security/config/data Rules Complied with**: PASS - session anonymous, password checked server-side, plaintext password and transcript body not logged, business limits in DB.
- **Database Project: Source of Truth for Schema**: PASS - new session/message objects planned in `Database/dbo/Tables`.
- **Business settings/tariffs are stored in the database**: PASS - message length/session message limits via ZZXPH0ZZ/database-backed settings.
- **Schema sync with remote target database planned**: PASS - controlled schema compare/sync workflow as FB-004..FB-006; the current smoke check performed is recorded as local target smoke.
- **EF Core Models and Database Project aligned**: PASS - `ApplicationDbContext` and SQL objects update together.
- **Logging and error handling planned**: PASS - session start, password gate, message validation/save, link inactive/limit states logged without secrets/PII body.
- **Tests/tests added or scheduled**: PASS - backend/schema tests in `Portal.Tests`; Portal and ChatWebApp UI flow tests planned in `Portal.UiTests`.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-007-basic-chatwebapp/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── chatwebapp-ui-contract.md
│   ├── chat-session-service-contract.md
│   └── password-gate-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
ChatWebApp/
├── Program.cs
├── Data/
│   └── ChatWebAppDbContextFactory.cs       # if shared Portal context registration needs isolation
├── Models/
│   ├── ChatSessionModels.cs                # EF/domain-facing models if not placed in Portal shared model namespace
│   └── ChatPageViewModels.cs               # password gate/chat page state
├── Pages/
│   ├── Link.cshtml                         # replace resolver placeholder with gate/chat states
│   └── Link.cshtml.cs
├── Services/
│   ├── LinkResolutionClient.cs             # keep existing safe resolver client
│   ├── IChatSessionService.cs
│   ├── ChatSessionService.cs
│   ├── IChatLinkPasswordVerifier.cs
│   └── ChatLinkPasswordVerifier.cs
└── wwwroot/
    └── css/chat.css                        # local responsive chat styles if static files are preferred over page styles

Portal/
├── Data/
│   └── ApplicationDbContext.cs             # DbSet/model configuration for sessions/messages
├── Models/
│   └── ChatSessions/
│       ├── ChatSessionModels.cs
│       └── ChatSessionContracts.cs
└── Services/
    └── ChatLinks/
        └── LinkResolutionService.cs        # adjust open-count semantics for session start if needed

Database/
└── dbo/Tables/
    ├── ChatSessions.sql
    └── ChatMessages.sql

Portal.Tests/
└── ChatSessions/
    ├── ChatSessionServiceTests.cs
    ├── ChatSessionValidationTests.cs
    ├── ChatSessionSchemaTests.cs
    └── ChatLinkPasswordGateTests.cs

Portal.UiTests/
└── ChatWebAppDiagnosticsTests.cs           # Playwright diagnostics for public link, password gate, chat composer
```

**Structure Decision**: FB-007 extends the existing `ChatWebApp/Pages/Link` instead of the new public route, adds session/transcript service boundary, stores EF models next to the Portal data model so `ApplicationDbContext` stays aligned with `Database`, adds SQL schema objects in `Database/dbo/Tables`, and adds focused tests under `Portal.Tests/ChatSessions` plus Playwright diagnostics under `Portal.UiTests`.

## Phase 0: Research

- Resolved: `ChatWebApp` remains Razor Pages and uses the existing `/{identifier}` route; route renders unavailable/password/chat states from one page model to keep public URL stable.
- Resolved: session start, not simple link resolve, becomes the FB-007 open-count boundary; refresh of an existing browser session must not increment `OpenCount`.
- Resolved: protected links show password gate first; successful password verification creates/continues session and stores only a browser-session authorization marker/token, not plaintext password.
- Resolved: message composer is single-line input + Send; Enter submits, empty/whitespace messages are blocked.
- Resolved: before FB-008 each accepted client message is followed by a static system acknowledgement stored/displayed as a system message or generated deterministic view item according to service contract.
- Resolved: if a link is deactivated after a session starts, existing transcript remains readable for that browser session, but new messages are rejected with a safe unavailable message.
- Resolved: max message length and max messages per session use database-backed ZZXPH0ZZ/runtime settings with MVP defaults; no file config business rules.
- Resolved: no SignalR/realtime dependency in FB-007; page POST/redirect or lightweight fetch enhancement is sufficient for MVP.
- Resolved: transcript bodies are persisted in MS SQL but not written to structured logs; logs use ids/statuses/counts only.
- Resolved: Database project adds `ChatSessions` and `ChatMessages`; no EF migrations.

## Phase 1: Design

**Data model**: `ChatSession`, `ChatMessage`, enums `ChatSessionStatus`, `ChatMessageSenderRole`, `ChatMessageStatus`; session token/hash and password gate marker; FK relationships to `ChatLinks`, `ChatTemplates`, `AspNetUsers`; settings rows for `ChatMessage.MaxLength` and `ChatSession.MaxMessages`.

**Contracts**: [contracts/chatwebapp-ui-contract.md](contracts/chatwebapp-ui-contract.md) describes public route states and forms; [contracts/chat-session-service-contract.md](contracts/chat-session-service-contract.md) describes session start/message append/open-count semantics; [contracts/password-gate-contract.md](contracts/password-gate-contract.md) describes protected link password verification and safe failures.

**Quickstart/checks**: [quickstart.md](quickstart.md) fixes build/test commands, Portal readiness/startup requirements for Playwright, ChatWebApp manual/UI checks, session/transcript DB checks, schema compare/sync checks and no-EF-migrations check.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` on `specs/FB-007-basic-chatwebapp/plan.md`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: PASS.
- **BRD Product.Name counted**: PASS.
- **Feature Backlog item selected**: PASS.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: NOT APPLICABLE for Portal UI; ChatWebApp UI contract is feature-local.
- **No accidental complication/distributed components**: PASS - no new backend app/realtime infra.
- **Security/config/data Rules Complied with**: PASS.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: PASS.
- **Schema sync with remote target database planned**: The current smoke check is recorded as local target smoke.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

> Complete only if there are violations of the Constitution Check that have been explicitly agreed upon.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
