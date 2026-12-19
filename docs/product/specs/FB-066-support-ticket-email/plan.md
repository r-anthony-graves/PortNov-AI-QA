# Implementation Plan: FB-066 Email Ticket for Technical Support

** Branch**: `FB-066-support-ticket-email` | **Date**: 2026-07-22 | ** Specification**: [spec.md](spec.md)
**Input data**: specification from `specs/FB-066-support-ticket-email/spec.md`

## Summary

Expand the existing Help & Technical support chat so that, with the explicit intention to create a ticket, the server translatesdialog in the ticket collection flow, collected a description of the problem, Identity login, criticality, method of communication and contact,saved persistent `SupportTicket`, sent plain-text email to DB-backed recipient `artem.oganesyan@gmail.com` through the current Portal emailgateway and showed the success/error user the result directly in support-widget. LLM can help with intent/copy/extraction suggestions.The server remains the authority for draft, validation, rate limit and delivery decision.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Playwright, existing support chat streaming/RAG services, existing `ILinkDeliveryProvider` email gateway and `ProviderSettings`
**Warehouse**: MS SQL via EF Core for support-ticket records and business settings; schema managed by the `Database` projectthen synchronized to the target database via schema compare/sync; not EF migrations; ZZXPH1ZZ/DACPAC is verified via Visual StudioMSBuild with SSDT
**Testing**: `Portal.Tests` for backend/service/schema/delivery/rate-limit coverage; `Portal.UiTests` Playwright via `Portal.UiTests/UiBrowserLauncher.cs`; app-only build via `dotnet build Portal/Portal.csproj --no-restore`; Database/full-solution check via Visual Studio MSBuild with SSDT
**Target platform**: ASP.NET Core Portal MVC application; ChatWebApp unchanged
**Type of project**: ASP.NET Core MVC modular monolith shared with Database project
**Productivity objectives**: ticket flow must execute bounded DB queries for draft/rate limit, do not blockbrowser-side email calls, send no more than one delivery attempt to completed submit action, use indexedrolling 24-hour lookup
**Limitations**: save route/layout/sidebar/topbar/Identity flow, existing `_SupportChatWidget`, current `/SupportChat/Message` streaming contract, Database-projectschema workflow, current email gateway configuration; do not add a new page, modal, operator inbox, emailtemplates/branding, new SMTP config or second transport in MVP
**Scale/volume**: new DB table, EF model/DbSet/configuration, support-ticket orchestration/draft services, support-ticket delivery adapter over existing email gateway, prompt/streaming integration, JS/widget regression coverage, backend/UI tests and docs

## Constitutional review

GATE: Passed before Phase 0 research and retested after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS feature remains inside Portal MVC/Razor and existing support-widget; distributed components are not added.
- **BRD Product.Name counted**: PASS spec refers to BRD sections 1, 2, 3.1, 4, 5.7, 7 and 11; support escalation remains web-first Portal capability.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md` contains an open item 'ZFB-066: Email Ticket of Technical Support'.
- **Feature Backlog Closeout Planned**: PASS - After successful implementation and validation of exactly item `FB-066` will be upgraded from `[ ]` to `[x]` to final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not a bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - spec directory `specs/FB-066-support-ticket-email`, branch `FB-066-support-ticket-email`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - MVP uses the current email gateway, without operator inbox, formal SLA workflow, teams, native mobile or second transport.
- **UI/navigation agreed to plan**: PASS - the owner set the script in Help & Technical support chat; spec fixes the absence of a new page / sidebar/tab/modal.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS changes are limited to existing support-widget markup/styles and chat messages.
- **Portal UI Conventions Complied with**: PASS - tabs/confirmation dialog/navigation changes do not apply; recoverable results remain inline in widget, optional global notifications must go through `window.Portal.notify`.
- **UILib examples reviewed for UI/navigation**: PASS - verified by `UILib/chat_view.html` (`small-chat-box`, `#small-chat`, `form-chat`) and `UILib/notifications.html` for success/error patterns.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-066-support-ticket-email.cs`, readiness `GET http://localhost:64921/Chats`, compose fallback `docker compose -f Util/docker-compose.yml up --build -d`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific UI tests use `Portal.UiTests/UiBrowserLauncher.cs`, without direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - Adds support-ticket service boundary within the existing Portal app.
- **Security/config/data Rules Complied with**: PASS - Identity login is taken server-side, ticket PII is not logged raw, email secrets remain server-side.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - No new secrets/env variables are planned; recipient is stored in DB-backed `ProviderSettings`.
- **Database Project: Source of Truth for Schema**: PASS - `dbo.SupportTickets` and indexes/constraints are added to `Database/dbo/Tables` and `Database.sqlproj`.
- **Database project does not include environment-specific SQL security bindings**: PASS - SQL users/logins/server principals/role memberships are not added.
- **SSDT/MSBuild check selected correctly**: PASS - when changing `Database.sqlproj`, use Visual Studio MSBuild with an SSDT, such as `MSBuild.exe Portal.sln /restore:false`; not `dotnet build Portal.sln`.
- **Business settings/tariffs are stored in the database**: PASS - support recipient baseline is stored as active `ProviderSettings` row `SupportTicket.RecipientEmail`.
- **Schema sync with remote target database planned**: PASS - quickstart includes schema diff/sync validation for `dbo.SupportTickets` and receive setting.
- **EF Core Models and Database Project aligned**: PASS - planned EF `SupportTicket` model/DbSet mirrors SQL table and constraints.
- **Logging and error handling planned**: PASS - planned events include intent/draft/delivery/rate-limit/duplicate outcomes with correlation id and safe categories only.
- **Runtime service debug panel applied correctly**: PASS - if extended diagnostics are emitted under existing `SupportChat` source, they remain sanitized/runtime-only and exclude raw problem/contact/email body.
- **Tests/tests added or scheduled**: PASS - backend, DB, delivery, rate-limit, duplicate, non-ticket regression and UI flow checks documented.
- **Documentation and specifications in Russian**: PASS - plan/research/data model/contracts/quickstart are conducted in Russian.

## Structure of the project

### Documentation of this feature

```text
specs/FB-066-support-ticket-email/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── support-ticket-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Database/
├── Database.sqlproj
├── dbo/Tables/SupportTickets.sql
└── dbo/PostDeployment/SeedSettings.sql

Portal/
├── Controllers/SupportChatController.cs
├── Data/ApplicationDbContext.cs
├── Models/SupportChat/...
├── Models/Settings/SettingsModels.cs
├── Services/SupportChat/...
├── Services/Delivery/...
├── Services/Settings/SettingsReader.cs
├── Views/Shared/_SupportChatWidget.cshtml
├── wwwroot/js/script.js
└── wwwroot/css/style.css

Portal.Tests/
└── SupportChat/FB066_*.cs

Portal.UiTests/
└── FB-066-support-ticket-email.cs
```

**Decision on structure**: support-ticket orchestration belongs next to `Portal.Services.SupportChat` because the user flow starts and completes inside the existing support chat. Delivery is isolated behind a support-ticket-specific service/adapter over current `ILinkDeliveryProvider`, so future non-email transport does not leak into widget/controller code. Persistent records are runtime business data, therefore EF model/DbSet and matching `Database` object are required.

## Phase 0: Research

- Server-owned ticket orchestration vs LLM-authoritative send decision - resolved in [research.md](research.md).
- Persistent `SupportTicket` table and rolling 24-hour rate-limit lookup - resolved in [research.md](research.md) and [data-model.md](data-model.md).
- Current email gateway reuse and future transport boundary - resolved in [research.md](research.md) and [contracts/support-ticket-contract.md](contracts/support-ticket-contract.md).
- Support recipient as DB-backed `ProviderSettings` baseline - resolved in [research.md](research.md) and [data-model.md](data-model.md).
- Existing support-widget UI pattern without navigation changes - resolved through `UILib/chat_view.html`, `UILib/notifications.html`, spec UI section and [contracts/support-ticket-contract.md](contracts/support-ticket-contract.md).
- PII-safe logging/debug panel behavior - resolved in [research.md](research.md).
- Database/schema process - resolved in [research.md](research.md), [data-model.md](data-model.md) and [quickstart.md](quickstart.md).

## Phase 1: Design

**Data model**: runtime `SupportTicketDraft`, persistent `SupportTicket` entity/table, transport-agnostic delivery request/result and recipient setting are defined in [data-model.md](data-model.md).

**Contracts**: support-chat streaming behavior, server draft authority, email body, status transitions, rate limit, duplicate suppression and future transport boundary are documented in [contracts/support-ticket-contract.md](contracts/support-ticket-contract.md).

**Quick start/checkout**: implementation/build/test/schema/UI flow is documented in [quickstart.md](quickstart.md). Minimum checks include `dotnet build Portal/Portal.csproj --no-restore`, `Portal.Tests` with `FB066`, `Portal.UiTests` with standard `/Chats` readiness/compose flow, and Visual Studio MSBuild with SSDT for Database/full solution.

**Backlog closeout**: after implementation and successful checks, update exactly `FB-066` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If any blocker remains, keep `[ ]` and record blocker in final report.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-066-support-ticket-email/plan.md`.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
