# Implementation plan: Chat investments

**Branch**: `FB-009-chat-attachments` | **Date**: 2026-05-05 | **Spec**: [spec.md](./spec.md)
**Input**: specification from `specs/FB-009-chat-attachments/spec.md`

## Summary

Implement MVP attachments for the chat session: the ChatWebApp client downloads the valid file via the icon button next to the message field, the system validates the tariff/size/type allowlist, stores the metadata in MS SQL and the binary file in the private filesystem storage, and the owner sees the temporary minimum session attachments list in the Portal. The metadata scheme is added through the `Database` project; EF migrations are not used.

## Technical Context

**Language/Version**: C# / .NET 8
**Primary Dependencies**: ASP.NET Core MVC/Razor Pages, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome
**Storage**: MS SQL via EF Core for metadata, business data and business settings; schema is managed by the `Database` project, then synchronized with the remote target database via schema ZZXPH1Z; binary payload is stored in a private filesystem storage root from bootstrap env/config
**Testing**: `dotnet build Portal.sln`; `dotnet test Portal.Tests/Portal.Tests.csproj`; feature-specific Playwright tests in `Portal.UiTests/FB-009-chat-attachments.cs` via `Portal.UiTests/portal-ui.local.runsettings` after readiness check `GET http://localhost:64921/Chats`
**Target Platform**: ASP.NET Core web applications `Portal` and `ChatWebApp`, shared MS SQL database
**Project Type**: ASP.NET Core MVC/Razor modular monolith with separate `ChatWebApp` project in current Solution
**Performance Goals**: Happy path upload of a valid file is completed in 30 seconds; the session attachment list is opened to the owner without knowing the technical file id
**Constraints**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow; do not add external storage service to MVP; do not guarantee direct camera capture as acceptance criteria
**Scale/Scope**: FB-009 covers upload, validation, metadata persistence, owner-only view/download and UI tests; deletion, OCR/AI- analysis, bulk export and full session dashboard remain outside scope

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - Portal remains MVC/Razor, ChatWebApp remains Razor Pages project in current Solution.
- **BRD Product.Name counted**: PASS - `docs/Product.Name-BRD.md` Sections 6.3 US-012, 7, 8, 9.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `FB-009: Chat investments.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch `FB-009-chat-attachments`, spec dir `specs/FB-009-chat-attachments`.
- **MVP/US market/out-of-scope checked**: PASS spec fixes the MVP/US market and excludes OCR, bulk export, public links, teams.
- **UI/navigation agreed to plan**: PASS - spec `Clarifications` from 2026-05-05 fixes the temporary session attachments list and icon button upload.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - Portal list uses `_Layout`, `ibox`, Bootstrap table and Font Awesome actions.
- **Portal UI Conventions Complied with**: PASS - destructive actions are not added; Portal result/error states use notification stack; tabs are not required.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-009-chat-attachments.cs` with upload control, success/error, Portal list, forbidden/empty, desktop/mobile checks; readiness `GET http://localhost:64921/Chats`, if necessary `docker compose -f Util/docker-compose.yml up --build -d`.
- **No accidental complication/distributed components**: PASS: Private filesystem storage is chosen instead of a new external service.
- **Security/config/data Rules Complied with**: PASS - owner-only access, session-token upload flow, allowlist validation, private storage, no raw file content in logs.
- **`.env.example` Updated for New Connections/Integrations**: PASS - when implementing add `CHAT_ATTACHMENTS_STORAGE_ROOT` as a non-secret bootstrap path; if using compose volume, add safe placeholder/comment.
- **Database Project: Source of Truth for Schema**: PASS - A new metadata table is added to `Database/dbo/Tables/ChatSessionAttachments.sql` and `Database.sqlproj`.
- **Business settings/tariffs are stored in the database**: PASS - capacity `Attachments` and max size limit are read from MS SQL settings/limits.
- **Schema sync with remote target database planned**: PASS - schema compare/sync for development/test MS SQL compose DB, production beyond the current task.
- **EF Core Models and Database Project aligned**: PASS - add EF model/DbSet/config for `ChatSessionAttachment` and matching SQL table.
- **Logging and error handling planned**: PASS - Serilog events for success/reject/storage/forbidden without file and secret content.
- **Tests/tests added or scheduled**: PASS - `Portal.Tests`, `Portal.UiTests`, build, schema checks.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-009-chat-attachments/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── attachment-endpoints.md
└── tasks.md
```

### Source Code (repository root)

```text
Portal/
├── Controllers/              # owner-only attachment list/download actions
├── Views/                    # temporary session attachments list view/partial
├── Data/                     # ApplicationDbContext ChatSessionAttachment mapping
├── Models/ChatSessions/      # ChatSessionAttachment entity/view models
├── Services/Attachments/     # validation, storage, metadata services
└── wwwroot/                  # Portal styling only if local reusable UI needs it

ChatWebApp/
├── Pages/Link.cshtml         # icon button file input in composer
├── Pages/Link.cshtml.cs      # upload handler binding
├── Services/Attachments/     # client-session upload orchestration if kept app-local
└── wwwroot/css/chat.css      # mobile composer attachment styling

Database/
└── dbo/Tables/ChatSessionAttachments.sql

Portal.Tests/
└── Attachments/              # validation, quota, storage metadata, authorization tests

Portal.UiTests/
└── FB-009-chat-attachments.cs
```

**Structure Decision**: shared domain entities and EF mappings live in `Portal` because `ChatWebApp` already references Portal models and `ApplicationDbContext`. Attachment business services may live in `Portal/Services/Attachments` if reusable from both apps; app-specific handlers stay in `ChatWebApp/Pages` and `Portal/Controllers`. Database schema remains in `Database`.

## Phase 0: Research

- Private storage backend -> resolved in [research.md](./research.md): filesystem root from bootstrap config for MVP.
- Attachment quota/size source -> resolved in [research.md](./research.md): existing `PlanCapabilities.Attachments` plus DB-backed size limit.
- Content type allowlist and browser upload behavior -> resolved in [research.md](./research.md): validate extension and server-observed content type against PDF/JPEG/PNG/DOC/DOCX/HEIC; file picker only, no mandatory camera capture.
- Owner-only Portal access -> resolved in [research.md](./research.md): Identity user id must match `ChatSession.OwnerUserId`.
- Database/schema process -> resolved in [research.md](./research.md): Database project table plus EF model, no migrations.

## Phase 1: Design

**Data model**: `ChatSessionAttachment` metadata entity, relationship to `ChatSession`, attachment status enum, validation result DTOs, storage object key/path contract; documented in [data-model.md](./data-model.md).

**Contracts**: ChatWebApp upload handler, Portal list/download routes, validation errors and UI states documented in [contracts/attachment-endpoints.md](./contracts/attachment-endpoints.md).

**Quickstart/checks**: build, backend tests, `.env.example` `CHAT_ATTACHMENTS_STORAGE_ROOT` check, UI readiness/Playwright flow, Database schema compare/sync documented in [quickstart.md](./quickstart.md).

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-009-chat-attachments/plan.md`.

## Constitution Check

*Post-design re-check.*

- **Architecture of MVC/Razor**: PASS - contracts/design use existing Portal MVC and ChatWebApp Razor Pages.
- **BRD Product.Name counted**: PASS - US-012, storage, tariff, system limits carried into data model and tests.
- **Feature Backlog item selected**: PASS - FB-009.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS - out-of-scope remains outside contracts.
- **UI/navigation agreed to plan**: PASS - no unresolved UI alternatives.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-009-chat-attachments.cs`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: PASS - required during implementation for `CHAT_ATTACHMENTS_STORAGE_ROOT`.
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
