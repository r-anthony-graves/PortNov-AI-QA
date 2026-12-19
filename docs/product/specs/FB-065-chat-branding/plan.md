# Implementation plan: FB-065 Branding of client chat

** Branch**: `FB-065-chat-branding` | **Date**: 2026-07-22 | ** Specification**: [spec.md](spec.md)
**Input data**: specification from `specs/FB-065-chat-branding/spec.md`

## Summary

Add owner-scoped branding settings for chat template: always visible tab `Branding` in `Chat Templates -> Edit`, downloadsquare PNG/JPEG/GIF logo up to 1 MB, three optional `#RRGGBB` background color and operations individual clear/reset all. PortalUses the existing capability of `ChatBranding` and Webhooks disabled-state pattern, and ChatWebApp applies branding only in theactive chat state after logging in via runtime view model and CSS variables; password gate and unavailable states remaindefault Product.Name.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Razor Pages, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Playwright existing ZZXPH3Z
**Warehouse**: MS SQL via EF Core for metadata/settings and business settings; schema managed by the `Database` projectsynchronized with remote target database via schema compare/sync; not EF migrations; ZZXPH1ZZ/DACPAC is verified via VisualStudio MSBuild with SSDT
**Testing**: `Portal.Tests` for backend/service/schema/runtime resolution; `Portal.UiTests` Playwright via `Portal.UiTests/UiBrowserLauncher.cs`; app-only build through `dotnet build` relevant projects; Database/full-solution check through Visual Studio MSBuild with SSDT
**Target platform**: ASP.NET Core web application: Portal MVC + ChatWebApp Razor Pages
**Type of project**: ASP.NET Core MVC modular monolith with an agreed separate `ChatWebApp` project in the same solution
**Productivity objectives**: active chat render must read branding in one DB lookup together with link/session context; logo 50x50 px, max 1 MB, without blocking external network call
**Limitations**: Save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow, existing Chat Templates tab pattern, existing ChatWebApp public states
**Scale/volume**: one new DB table, EF model/DbSet/configuration, Portal service/controller/view/tab/view models, shared branding resolution/storage services, ChatWebApp view model/Razor/CSS update, targeted backend/UI tests

## Constitutional review

GATE: Passed before Phase 0 research and retested after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - Portal remains MVC/Razor Views, ChatWebApp remains Razor Pages project; no new distributed components are introduced.
- **BRD Product.Name counted**: PASS spec refers to BRD sections 4, 4.1, 5.2, 6.2, 6.3, 8; the feature improves customer chat experience and paid differentiation.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md` contains the open item `ZFB-065: Branding client chat`.
- **Feature Backlog Closeout Planned**: PASS - After successful implementation and validation of exactly item `FB-065` will be upgraded from `[ ]` to `[x]` to final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not a bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - spec directory `specs/FB-065-chat-branding`, branch `FB-065-chat-branding`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS spec fixes paid Business differentiation, without custom domains, mobile apps, teams or direct billing changes.
- **UI/navigation agreed to plan**: PASS - Owner has requested the `Branding` tab in `Chat Templates -> Edit`; spec captures the absence of inconsistent alternatives.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: The plan uses existing `ibox`, Bootstrap form classes, `btn`, Font Awesome icons and Portal tab partial.
- **Portal UI Conventions Complied with**: PASS - tabs via ZZXPH0ZZ/ZZXPH1ZZ, operation messages via TempData notification stack, reset all via shared confirmation dialog.
- **UILib examples reviewed for UI/navigation**: PASS - verified by `UILib/tabs.html`, `UILib/form_basic.html`, `UILib/buttons.html`; existing `_WebhooksTab.cshtml` is used as Portal reference for `alert alert-info` and disabled controls.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-065-chat-branding.cs`, readiness `GET http://localhost:64921/Chats`, compose fallback `docker compose -f Util/docker-compose.yml up --build -d`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific UI tests use `Portal.UiTests/UiBrowserLauncher.cs`, without direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - Capacity, Storage, DB and Runtime remain within the existing Portal/ChatWebApp solution.
- **Security/config/data Rules Complied with**: PASS - logo binaries are not tracked and not placed in `wwwroot`; POST actions with antiforgery, owner/capability checks and sanitized errors.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - No new secrets/connections is planned; existing ZZXPH0ZZ/ZZXPH1ZZ. will be used if the implementation introduces a separate storage root, `.env.example` will become mandatory.
- **Database Project: Source of Truth for Schema**: The new table is added to `Database/dbo/Tables` and `Database.sqlproj`.
- **Database project does not include environment-specific SQL security bindings**: PASS - users/logins/server principals/role memberships are not added.
- **SSDT/MSBuild check selected correctly**: PASS - when changing `Database.sqlproj`, use Visual Studio MSBuild with an SSDT, such as `MSBuild.exe Portal.sln /restore:false`; not `dotnet build Portal.sln`.
- **Business settings/tariffs are stored in the database**: The existing DB-backed `PlanCapabilities` key `ChatBranding` is used, seed values do not change.
- **Schema sync with remote target database planned**: PASS - quickstart includes schema compare/sync review for the new table, FK/index/constraints and no security bindings.
- **EF Core Models and Database Project aligned**: PASS - planned EF ZZXPH0Z and matching SQL object.
- **Logging and error handling planned**: save/reject/reset/storage/read fallback/capability blocked events are logged without raw bytes, physical paths or object keys in user-facing messages.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - Extended runtime debug panel is not used.
- **Tests/tests added or scheduled**: PASS - backend, schema and UI coverage described in ZZXPH0Z
- **Documentation and specifications in Russian**: PASS - plan/research/data model/contracts/quickstart are conducted in Russian.

## Structure of the project

### Documentation of this feature

```text
specs/FB-065-chat-branding/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── chat-branding-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Database/
├── Database.sqlproj
└── dbo/Tables/ChatTemplateBrandingSettings.sql

Portal/
├── Controllers/ChatsController.cs
├── Data/ApplicationDbContext.cs
├── Models/Chats/ChatTemplateModels.cs
├── Models/Chats/ChatTemplateViewModels.cs
├── Services/Chats/ChatTemplateBranding*.cs
├── Services/Attachments/...
├── Views/Chats/_EditorTabs.cshtml
├── Views/Chats/_EditorScripts.cshtml
└── Views/Chats/_BrandingTab.cshtml

ChatWebApp/
├── Models/ChatPageViewModels.cs
├── Pages/Link.cshtml
├── Pages/Link.cshtml.cs
├── Services/ChatSessions/ChatSessionService.cs
└── wwwroot/css/chat.css

Portal.Tests/
├── Chats/FB065_ChatTemplateBranding*.cs
└── Attachments or Database schema tests as needed

Portal.UiTests/
└── FB-065-chat-branding.cs
```

**Decision on structure**: branding settings belong to chat template and owner, so the model and Portal tab live side by sidewith `Portal.Models.Chats`, `Portal.Services.Chats` and `Portal/Views/Chats`; public rendering extends the existing ZZXPH3ZZ/ZZXPH4ZZ path to ChatWebApp so that branding does notPassed through a separate public API before entering.

## Phase 0: Research

- Use of existing `ChatBranding` capability - resolved in [research.md](research.md).
- Storage logo binaries without tracked `wwwroot` - resolved in [research.md] (research.md).
- Image validation for PNG/JPEG/GIF without new frontend/backend dependency - resolved in [research.md](Zresearch.md).
- Runtime application scope only active chat state - resolved in [research.md] (Zresearch.md).
- Auto readable foreground/border colors - resolved in [research.md](research.md).
- UI/navigation references - resolved through `UILib/tabs.html`, `UILib/form_basic.html`, `UILib/buttons.html` and existing `_WebhooksTab.cshtml`.
- Database/schema process - resolved in [research.md](research.md) and [data-model.md](data-model.md).

## Phase 1: Design

**Data model**: owner-scoped `ChatTemplateBrandingSetting` DB/EF entity with optional logo metadata/storage key and optional `HeaderBackgroundColor`, `MessagesBackgroundColor`, `WindowBackgroundColor`; Portal tab view models and ChatWebApp runtime branding view model are defined in [data-model.md](data-model.md).

**Contracts**: UI, POST actions and ChatWebApp runtime contract are documented in [contracts/chat-branding-contract.md](contracts/chat-branding-contract.md).

**Quick start/checkout**: implementation/build/test/schema/UI flow is documented in [quickstart.md](quickstart.md). Minimum checks include `dotnet build Portal/Portal.csproj --no-restore`, `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`, `Portal.Tests`, `Portal.UiTests` with standard readiness/compose flow, and SSDT MSBuild for Database/full solution.

**Backlog closeout**: after implementation and successful checks, update exactly `FB-065` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If any blocker remains, keep `[ ]` and record blocker in final report.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-065-chat-branding/plan.md`.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
