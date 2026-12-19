# Real-time investment in Portal Sessions

**Branch**: `FB-026-realtime-attachments` | **Date**: 2026-05-08 | **Spec**: [spec.md](./spec.md)
**Input**: specification from `specs/FB-026-realtime-attachments/spec.md`

## Summary

Implement detail-only realtime appearance of successful client attachments on the individual session page, whereThe operator works. `ChatWebApp` sends existing protected internal notification to `Portal` after persistent uploadnew event type `ClientAttachmentUploaded` and `AttachmentId`; `Portal` re-read attachment metadata from the common MS SQL with a check-scope,Publishes SignalR event only in the session/owner group, and `Portal/wwwroot/js/chat-session-realtime.js` adds attachment item to the existing `Attachments` block.reload and no new behavior on the `Sessions` common list.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core MVC, Razor Views, SignalR, HttpClient, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome  
*Storage**: MS SQL via EF Core for session/attachment metadata; binary attachment storage remains the existing `IAttachmentStorage`;the scheme is managed by the `Database` project, but for FB-026 the expected schema diff is not available; EF migrations are prohibited  
**Testing**: `dotnet build Portal.sln`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB026`; feature-specific Playwright tests in `Portal.UiTests/FB-026-realtime-attachments.cs` via `Portal.UiTests/portal-ui.local.runsettings` after readiness check `GET http://localhost:64921/Chats`  
**Target Platform**: existing ASP.NET Core MVC `Portal` + separate existing `ChatWebApp` project in the same Solution  
**Project Type**: ASP.NET Core MVC modular monolith with existing separate ChatWebApp, shared MS SQL, protected internal HTTP notifications, and in-process SignalR hubs  
**Performance Goals**: 95% successful attachments appear on an already-open Portal session detail/operator page within 3 seconds after ChatWebApp upload completes in local/test environment  
**Constraints**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow, existing `PortalRealtime__*`configuration, existing attachment upload/download rules, and owner/session SignalR group isolation; do not add realtimeattachment count updates to the general `Sessions` list  
**Scale/Scope**: one new internal event type, one owner-scoped attachment DTO/query, one SignalR event, one JS detail-page append handler, backend tests, feature-specific UI tests; no new pages, tabs, modals, sidebar items, storage backend, business settings, schema diff, or general list realtime behavior

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - UI change stays inside existing Portal session detail Razor page and existing JS/SignalR layer; ChatWebApp only emits internal notification after upload.
- **BRD Product.Name counted**: PASS - maps to `docs/Product.Name-BRD.md` sections 4, 5.4, 5.5, US-012, US-013, US-018, and retention rules.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-026: Realtime investments in Portal Sessions'.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec directory are `FB-026-realtime-attachments`.
- **MVP/US market/out-of-scope checked**: PASS - MVP/US market confirmed; no team accounts, billing, HIPAA workflow, native app, formal SLA, or export work.
- **UI/navigation agreed to plan**: PASS - clarification fixes detail/operator page only; general Sessions list realtime count is explicitly excluded.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - append uses existing `ibox` Attachments block and Font Awesome paperclip/download style.
- **Portal UI Conventions Complied with**: PASS - no tabs/destructive actions; recoverable realtime errors use standard notification stack if surfaced.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-026-realtime-attachments.cs`; readiness `GET http://localhost:64921/Chats`; compose startup if needed.
- **Playwright browser-launch contract saved**: PASS - feature-specific tests must use `Portal.UiTests/UiBrowserLauncher.cs`, no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - extend existing internal HTTP notification and existing Portal SignalR; no queues, microservices, backplane, or new service boundary.
- **Security/config/data Rules Complied with**: PASS - protected internal endpoint, DB re-read, owner-scope DTO, Identity authorization, no storage paths/secrets in browser payload.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - uses existing `PortalRealtime__*` and attachment storage placeholders; no new configuration expected.
- **Database Project: Source of Truth for Schema**: PASS - no schema diff expected; if diff appears, it must go through `Database`, not EF migrations.
- **Business settings/tariffs are stored in the database**: PASS - no new business settings; existing attachment capability/limits remain DB-backed from FB-009/FB-004.
- **Schema sync with remote target database planned**: NOT APPLICABLE - no planned schema changes; verify no EF migrations/Database diff.
- **EF Core Models and Database Project aligned**: PASS - use existing `ChatSessionAttachment` entity/table; only DTO/query/service contract changes planned.
- **Logging and error handling planned**: PASS - log accepted/rejected `ClientAttachmentUploaded`, missing attachment/session, owner mismatch, publish failures without file content/secrets.
- **Tests/tests added or scheduled**: PASS - backend event/owner/idempotency tests and Playwright detail-only UI tests planned.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-026-realtime-attachments/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── realtime-attachments.md
└── checklists/
    └── requirements.md
```

### Source Code (repository root)

```text
Portal/
├── Controllers/
│   └── ChatSessionRealtimeEventsController.cs      # existing protected internal endpoint
├── Models/ChatSessions/
│   ├── ChatSessionContracts.cs                     # event payload + attachment DTO
│   └── ChatSessionDashboardViewModels.cs           # detail attachment view model reuse/DTO if needed
├── Services/ChatSessions/
│   ├── ChatSessionDashboardContracts.cs            # query/notifier/client service contracts
│   ├── ChatSessionDashboardQueryService.cs         # owner-scoped attachment DTO query
│   ├── ChatSessionRealtimeEventService.cs          # process ClientAttachmentUploaded
│   └── ChatSessionRealtimeNotifier.cs              # publish attachmentAppended to session/owner groups
├── Views/ChatSessions/
│   └── Details.cshtml                              # data attributes for attachments block if needed
└── wwwroot/js/
    └── chat-session-realtime.js                    # attachment append/idempotency handler

ChatWebApp/
├── Pages/
│   └── Link.cshtml.cs                              # call notification client after successful upload
└── Services/
    └── PortalRealtimeNotificationClient.cs         # NotifyClientAttachmentUploadedAsync

Portal.Tests/
└── ChatSessions/
    └── ChatSessionRealtimeAttachmentTests.cs       # planned feature-specific backend tests

Portal.UiTests/
└── FB-026-realtime-attachments.cs                  # Playwright tests via UiBrowserLauncher

Database/
└── dbo/Tables/
    └── ChatSessionAttachments.sql                  # existing table, no planned diff
```

**Structure Decision**: keep FB-026 in the existing `ChatSessions` realtime area because the feature extends FB-011 owner/session SignalR behavior and FB-010 session detail UI. Reuse the existing protected `POST /internal/chat-session-events` endpoint and `RealtimeNotificationEvent` shape by adding `AttachmentId` and event type `ClientAttachmentUploaded`; use a new owner-scoped query/notifier method for an attachment DTO. The general `Sessions` list remains served by existing DB-backed queries and existing FB-011 events only; FB-026 does not subscribe list UI to attachment updates.

## Phase 0: Research

- ChatWebApp-to-Portal notification approach -> resolved in [research.md](./research.md): extend existing protected internal HTTP notification, no new endpoint/service.
- Attachment DTO source of truth -> resolved in [research.md](./research.md): Portal re-reads from MS SQL with owner-scope; event payload contains only identifiers.
- SignalR event scope -> resolved in [research.md](./research.md): publish `attachmentAppended` to session group and owner group, client handler ignores non-current session.
- Detail-only UI behavior -> resolved in [research.md](./research.md): update only existing session detail/operator page; no general list count update.
- Idempotency/duplicates -> resolved in [research.md](./research.md): browser de-dupes by `attachmentId`; server DTO is DB-backed and event replays are safe.
- Database/schema process -> resolved in [research.md](./research.md): no planned Database diff; verify no EF migrations and no schema changes.

## Phase 1: Design

**Data model**: no new persistent entities; add/reuse `RealtimeNotificationEvent.AttachmentId`, owner-scoped `ChatSessionAttachmentDto`, and existing `ChatSessionAttachmentReferenceViewModel` fields for detail rendering; documented in [data-model.md](./data-model.md).

**Contracts**: protected internal event contract, Portal SignalR `attachmentAppended` event, detail DOM/UI contract and non-contract for general Sessions list documented in [contracts/realtime-attachments.md](./contracts/realtime-attachments.md).

**Quickstart/checks**: build, backend test filter, Portal readiness/compose UI test flow, `.env.example` non-applicability, and Database no-diff checks documented in [quickstart.md](./quickstart.md).

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-026-realtime-attachments/plan.md`.

## Constitution Check

*Post-design re-check.*

- **Architecture of MVC/Razor**: PASS - design only extends existing Portal MVC/Razor detail page and existing SignalR/JS.
- **BRD Product.Name counted**: PASS.
- **Feature Backlog item selected**: PASS.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - detail/operator-only is recorded in spec and design artifacts.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS.
- **UI tests for UI changes scheduled**: PASS.
- **Playwright browser-launch contract saved**: PASS.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: PASS.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

There are no violations of Constitution Check.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
