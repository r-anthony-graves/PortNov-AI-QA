# Implementation plan: Display attachments in ChatWebApp messages

**Branch**: `FB-025-chat-attachment-messages` | **Date**: 2026-05-06 | **Spec**: [spec.md](./spec.md)
**Input**: specification from `specs/FB-025-chat-attachment-messages/spec.md`

## Summary

Transfer the UX of the attachment upload result from legacy text under the composer to the ChatWebApp message list itself:Add inline attachment item with filename, attached-file icon and pending status, update it to greenCheck success or red error status with safe message in failure, do not block the sending of text messagesTime pending upload and recover successful attachment items after reload from persisted `ChatSessionAttachment` metadataFB-009. The DB circuit doesn't change.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core Razor Pages for `ChatWebApp`, ASP.NET Core MVC/Razor Views at `Portal`, EF Core,Identity/session-token flow, Serilog, existing ChatWebApp CSS/vanilla JavaScript, Bootstrap/INSPINIA/Font Awesome for Portal surfaces only  
**Storage**: MS SQL via EF Core for `ChatSessionAttachment` metadata from FB-009; binary payload remains in private filesystem storage from FB-009; Database project schema changes are not required  
**Testing**: `dotnet build Portal.sln`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter Attachments`; feature-specific Playwright tests in `Portal.UiTests/FB-025-chat-attachment-messages.cs` via `Portal.UiTests/portal-ui.local.runsettings` after readiness check `GET http://localhost:64921/Chats`  
**Target Platform**: ASP.NET Core web applications `Portal` and `ChatWebApp`, shared MS SQL database  
**Project Type**: ASP.NET Core MVC/Razor modular monolith with separate `ChatWebApp` Razor Pages project in current Solution  
**Performance Goals**: pending attachment item appears visually after file selection; reload active sessionshows persistent successful attachments along with transcript; pending upload does not block sending plain text  
**Constraints**: maintain the existing public link route `/{identifier}`, session-token/password-gate flow, FB-009 validation/quota/storage behavior,No new frontend build pipeline/icon package, no EF migrations and no DB schema diff  
**Scale/Scope**: FB-025 covers only ChatWebApp inline display uploaded/failed/pending attachment items, reload successfulattachments and UI tests; retry failed upload, drag-and-drop, deletion, Portal attachment list/download and storage rulesremain outside the scope

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: The change remains in `ChatWebApp` Razor Pages and shared Portal models/services, with no new service or frontend pipeline.
- **BRD Product.Name counted**: PASS - `docs/Product.Name-BRD.md` sections 3.3, 4, 5.4 and US-012 about client chat, transcript and attachment of documents / photos.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `FB-025: Display attachments in messages ChatWebApp′, expands FB-009.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch `FB-025-chat-attachment-messages`, spec dir `specs/FB-025-chat-attachment-messages`.
- **MVP/US market/out-of-scope checked**: PASS improves MVP client chat UX, UI copy remains English, out-of-scope is not affected.
- **UI/navigation agreed to plan**: PASS - spec `Clarifications` from 2026-05-06 captures reload behavior, failed safe message and non-blocking pending upload.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - Portal UI does not change; ChatWebApp uses existing mobile chat visual language and local CSS.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - the authorized part of Portal, tabs, confirmation dialog and notification stack are not changed; the general principle of no page-width banners is taken into account.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-025-chat-attachment-messages.cs` for success inline item, reload persisted item, failedsafe message, non-blocking pending text send, no legacy status and mobile overflow; readiness `GET http://localhost:64921/Chats``docker compose -f Util/docker-compose.yml up --build -d` is required.
- **Playwright browser-launch contract saved**: PASS - feature-specific UI tests use the common `Portal.UiTests/UiBrowserLauncher.cs` so that `PORTAL_UI_HEADLESS` and `PORTAL_UI_BROWSER_CHANNEL` of `portal-ui.local.runsettings` are applied without local override.
- **No accidental complication/distributed components**: PASS - uses the existing Razor/JS pattern and FB-009 service; new microservices, queues, storage providers are not added.
- **Security/config/data Rules Complied with**: PASS - upload authorization/validation remains in FB-009 service; UI does not disclose storage paths/internal ids/stack traces.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE – No new variables, secrets or connections.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - DB schema is unchanged; used by `ChatSessionAttachments` of FB-009.
- **Business settings/tariffs are stored in the database**: The existing attachment quota/capability/limit continues to be read from MS SQL.
- **Schema sync with remote target database planned**: NOT APPLICABLE - schema diff is not expected; quickstart captures a check for no DB changes.
- **EF Core Models and Database Project aligned**: PASS - plan requires not to change EF/Database schema; if there is a need for schema/model changes, stop implementation and return to spec/plan.
- **Logging and error handling planned**: PASS - existing attachment upload logs are saved, UI shows safe message without secrets.
- **Tests/tests added or scheduled**: PASS - `Portal.Tests` for mapping/load behavior if necessary and feature-specific `Portal.UiTests`.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-025-chat-attachment-messages/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── chatwebapp-attachment-message-ui.md
└── tasks.md
```

### Source Code (repository root)

```text
ChatWebApp/
├── Models/
│   └── ChatPageViewModels.cs          # attachment transcript/view item DTOs
├── Pages/
│   ├── Link.cshtml                    # render persisted attachment items and client templates
│   └── Link.cshtml.cs                 # upload result model composition / optional JSON response
├── Services/ChatSessions/
│   └── ChatSessionService.cs          # include available attachments in session entry result
└── wwwroot/css/
    └── chat.css                       # inline attachment message, status icon, mobile wrapping

Portal/
├── Models/ChatSessions/
│   └── ChatSessionContracts.cs        # shared transcript item shape if needed
└── Services/Attachments/
    └── ChatSessionAttachmentService.cs # existing upload contract reused; no storage rule changes

Portal.Tests/
└── Attachments/                       # reload/mapping tests if server-side contract changes

Portal.UiTests/
└── FB-025-chat-attachment-messages.cs
```

**Structure Decision**: attachment upload validation/storage remains in `Portal.Services.Attachments` from FB-009. FB-025 adds a presentation-level attachment item to the ChatWebApp transcript path: persisted successful attachments must be loaded in `ChatSessionService`/shared contracts and rendered in `Link.cshtml`; pending/failed attempts can be client-side temporary items in the page script. ChatWebApp styling stays in `ChatWebApp/wwwroot/css/chat.css`. No `Database` changes are planned.

## Phase 0: Research

- Inline attachment item source -> resolved in [research.md](./research.md): successful items come from persisted `ChatSessionAttachment` metadata; pending/failed items are client-side UI attempts.
- Upload transport -> resolved in [research.md](./research.md): progressive-enhanced `fetch` upload is preferred so pending and terminal statuses update in place; non-JS fallback may keep safe page reload without legacy success text.
- Transcript ordering -> resolved in [research.md](./research.md): persisted attachments should be merged into display sequence by `UploadedUtc` among transcript messages without writing synthetic `ChatMessage` rows.
- Safe error text -> resolved in [research.md](./research.md): use `AttachmentUploadResult.SafeMessage` when present, fallback to generic safe text.
- Database/schema process -> resolved in [research.md](./research.md): no Database project diff; if implementation discovers missing FB-009 schema, stop and handle as separate schema readiness issue.

## Phase 1: Design

**Data model**: `ChatTranscriptItem`/attachment display item for ChatWebApp, `ChatTranscriptItemKind`, `ChatTranscriptAttachmentStatus`, mapping from `ChatMessage` and `ChatSessionAttachment`; documented in [data-model.md](./data-model.md).

**Contracts**: ChatWebApp attachment upload interaction, optional JSON response shape, persisted reload behavior, safe error UI states and Playwright assertions documented in [contracts/chatwebapp-attachment-message-ui.md](./contracts/chatwebapp-attachment-message-ui.md).

**Quickstart/checks**: build, backend tests, UI readiness/compose flow, feature-specific Playwright filter, mobile/desktop layout checks and Database no-diff check documented in [quickstart.md](./quickstart.md).

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-025-chat-attachment-messages/plan.md`.

## Constitution Check

*Post-design re-check.*

- **Architecture of MVC/Razor**: PASS - design uses existing `ChatWebApp` Razor Page, shared contracts and EF runtime access.
- **BRD Product.Name counted**: PASS - client attachments remain part of chat/transcript UX.
- **Feature Backlog item selected**: PASS - FB-025.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - no unresolved UI alternatives remain.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - Portal unchanged; ChatWebApp existing style reused.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - no Portal UI surface changes.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-025-chat-attachment-messages.cs`.
- **Playwright browser-launch contract saved**: PASS browser launch is provided in `Portal.UiTests/UiBrowserLauncher.cs`; direct `playwright.Chromium.LaunchAsync(...)` is not available outside the helper.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Business settings/tariffs are stored in the database**: PASS - existing DB-backed settings retained.
- **Schema sync with remote target database planned**: NOT APPLICABLE - quickstart checks no DB diff.
- **EF Core Models and Database Project aligned**: PASS - no EF/Database shape changes planned.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

There are no violations of Constitution Check.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
