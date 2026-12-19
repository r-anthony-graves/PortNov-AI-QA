# Implementation plan: Chat link management

**Branch**: `FB-006-chat-links` | **Date**: 2026-04-30 | **Spec**: [spec.md](spec.md)
**Input**: specification from `/specs/FB-006-chat-links/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for FB-006.

## Summary

Manage multiple public chat links for one chat template: tab on edit page `Chat Templates`, select server base URL from database-backed dropdown with default `https://chatby.link`, random/custom identifier, unique server+identifier pair, one-time/multiple mode, open limit, password state, activation/deactivation protection, Portal-hosted resolution link API with ZZPH5ZZ to default mode and minimum `ChatWebApp` resolver development. Full-featured chat UI, password entry, AI runtime, sending links and physically allocating APIs to a separate application remain outside scope.

## Technical Context

**Language/Version**: C# / .NET 8
**Primary Dependencies**: ASP.NET Core MVC/Razor, Razor Pages in `ChatWebApp`, EF Core, ASP.NET Core Identity, MS SQL, Serilog, xUnit/FluentAssertions, ZZXPH3Z, Font Awesome, Swagger/OpenAPIing tool for dev mode API documentation
**Storage**: common MS SQL database; runtime access via `ApplicationDbContext`; schema source of truth - `Database` project; server base URLs, link generation rules and chat links are stored in the database; EF migrations are prohibited
**Testing**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore`, `dotnet build Portal/Portal.csproj --no-restore`, `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`, Playwright UI diagnostics via `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <filter>`; `Portal.UiTests`Z requires available `Portal` on `http://localhost:64921`Z, run through `ASPNETCORE_URLS=http://localhost:64921 ASPNETCORE_ENVIRONMENT=Development dotnet run --project Portal/Portal.csproj --no-launch-profile`Z if necessary; full `dotnet build Portal.sln` tool may require SSDTing for `Database.sqlproj`ZZZZZZ
**Target Platform**: Portal ASP.NET Core MVC web app on.NET 8 + ChatWebApp ASP.NET Core Razor Pages web app on.NET 8
**Project Type**: ASP.NET Core MVC/Razor modular monolith in current Solution with separate `ChatWebApp`; link resolution API hosted in `Portal` as a separate module with future extractable boundary
**Performance Goals**: Link management and API resolution should return user results in less than 1 second with the database available and the usual number of MVP links
**Constraints**: save route `{controller=Home}/{action=Main}/{id?}`, existing layout/topbar/sidebar, Identity flow, Database-project schema workflow; do not add EF migrations, separate backend application, queues or new frontend dependencies; Swagger/OpenAPI is only available in development mode
**Scale/Scope**: one feature slice: schema + EF models, Portal MVC tab/actions, Portal API module/contracts/services, ChatWebApp minimal resolver page/handler, validation, ownership/security checks, logging, tests, quickstart and schema verification

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - Portal UI remains MVC/Razor; `ChatWebApp` remains Razor Pages; API module is added inside `Portal` without a new backend application.
- **BRD Product.Name counted**: PASS - covered by BRD 5.2.2, 6.2 US-006, 6.3 US-009/US-010 in the link resolution state.
- **Feature Backlog item selected**: PASS is implemented by FB-006: Chat Link Management.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `specs/FB-006-chat-links`, branch `FB-006-chat-links`.
- **MVP/US market/out-of-scope checked**: PASS - link management is included in MVP; full chat UI, password gate UX, AI runtime, link sending, campaigns and a separate API app outside scope.
- **UI/navigation agreed to plan**: PASS - the owner selected tab inside `Chat Templates`, several links to template, server base URL dropdown.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - Portal tab uses the existing layout, ibox, Bootstrap forms/tables, Font Awesome; ChatWebApp keeps the minimum Razor Pages surface.
- **No accidental complication/distributed components**: The API module remains inside `Portal`; a modular boundary is needed for future extraction, but does not add distributed runtime to FB-006.
- **Security/config/data Rules Complied with**: PASS - Identity ownership for Portal UI, antiforgery for state changes, public API returns only safe status, passwords not logged/stored plaintext, business settings in DB.
- **Database Project: Source of Truth for Schema**: PASS - new link tables and constraints planned in `Database/dbo/Tables`.
- **Business settings/tariffs are stored in the database**: PASS - server base URLs, identifier generation and custom link entitlement stay in MS SQL.
- **Schema sync with remote target database planned**: PASS - same controlled schema compare/sync workflow as FB-004/FB-005.
- **EF Core Models and Database Project aligned**: PASS - EF entities and `ApplicationDbContext` update together with SQL objects.
- **Logging and error handling planned**: PASS - link management, API resolution, uniqueness and save errors logged via Serilog without secrets/PII.
- **Tests/tests added or scheduled**: PASS - backend/API/validation/schema/UI checks planned.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-006-chat-links/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── chat-links-mvc-contract.md
│   ├── link-resolution-api-contract.md
│   └── chatwebapp-public-resolver-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
Portal/
├── Controllers/
│   ├── ChatsController.cs                 # add links tab/actions in template context
│   └── Api/
│       └── ChatLinkResolutionController.cs # public resolver API module route
├── Data/
│   └── ApplicationDbContext.cs
├── Models/
│   ├── Chats/
│   │   └── ChatTemplateViewModels.cs       # editor tab view model additions
│   └── ChatLinks/
│       ├── ChatLinkModels.cs               # EF/domain enums
│       ├── ChatLinkViewModels.cs           # Portal UI forms/list rows
│       └── LinkResolutionContracts.cs      # API DTOs independent from Razor view models
├── Services/
│   └── ChatLinks/
│       ├── IChatLinkService.cs
│       ├── ChatLinkService.cs
│       ├── ILinkIdentifierGenerator.cs
│       ├── LinkIdentifierGenerator.cs
│       ├── ILinkResolutionService.cs
│       └── LinkResolutionService.cs
└── Views/
    └── Chats/
        ├── Edit.cshtml
        ├── _Editor.cshtml
        ├── _LinksTab.cshtml
        └── _EditorScripts.cshtml

ChatWebApp/
├── Program.cs
├── Pages/
│   ├── Link.cshtml
│   └── Link.cshtml.cs
└── Services/
    └── LinkResolutionClient.cs

Database/
└── dbo/Tables/
    ├── ChatLinkServers.sql
    └── ChatLinks.sql

Portal.Tests/
└── ChatLinks/
    ├── ChatLinkValidationTests.cs
    ├── ChatLinkAuthorizationTests.cs
    ├── ChatLinkResolutionApiTests.cs
    ├── ChatLinkSchemaTests.cs
    └── LinkIdentifierGeneratorTests.cs

Portal.UiTests/
├── DeleteConfirmationDiagnosticsTests.cs  # Playwright UI diagnostics for delete confirmation flows
├── Portal.UiTests.csproj
└── portal-ui.local.runsettings            # local ignored credentials/settings file
```

**Structure Decision**: FB-006 expands the existing `ChatsController/Edit` instead of the new sidebar section, adds separate `Models/ChatLinks` and `Services/ChatLinks` for the modular boundary, API controller under `Portal/Controllers/Api`, minimal resolver in `ChatWebApp/Pages`, and SQL objects in ZZXPH5Z. Shared layout/topbar/default route does not change.

## Phase 0: Research

- Resolved: link management UI lives in `Chats/Edit` as links tab; route context remains `/Chats/Edit/{id}` with link state-changing POST actions under template ownership.
- Resolved: one chat template can have many `ChatLink` rows; active/deactivated/limit-reached states are per-link and do not affect sibling links.
- Resolved: public URL is composed from `ChatLinkServer.BaseUrl` + `/` + `ChatLink.Identifier`; default server row is `https://chatby.link`.
- Resolved: uniqueness is case-insensitive on `(ChatLinkServerId, IdentifierNormalized)`; display identifier preserves user input after normalization validation.
- Resolved: existing `LinkGenerationRules` remains source for random identifier length/allowed characters/max uniqueness attempts; naming in code should use "identifier" while mapping to existing rule semantics.
- Resolved: password protection in FB-006 stores only protected representation and public resolver returns `passwordRequired`; password entry/check is deferred to FB-007.
- Resolved: public resolver status is served by a Portal-hosted API module with DTOs independent of MVC view models and Swagger/OpenAPI enabled only in development.
- Resolved: `ChatWebApp` minimal resolver calls Portal API and renders only safe states: ready, password required, inactive, limit reached, not found/error; no chat session is created.
- Resolved: open count increments only for ready-state public resolution, not for password-required, inactive, not found or limit-reached states.
- Resolved: no physical API extraction in FB-006; module boundary and contract file prepare future extraction without changing `ChatWebApp` contract.

## Phase 1: Design

**Data model**: `ChatLinkServer`, `ChatLink`, enums `ChatLinkIdentifierType`, `ChatLinkUsageMode`, `ChatLinkResolutionStatus`; view models for links tab; API DTOs `LinkResolutionRequest/Response`; `ChatWebApp` resolver model. Existing `LinkGenerationRule` is reused for random identifier settings.

**Contracts**: [contracts/chat-links-mvc-contract.md](contracts/chat-links-mvc-contract.md) describes Portal routes/forms/tab behavior; [contracts/link-resolution-api-contract.md](contracts/link-resolution-api-contract.md) describes Portal-hosted API and Swagger/OpenAPI expectations; [contracts/chatwebapp-public-resolver-contract.md](contracts/chatwebapp-public-resolver-contract.md) describes `ChatWebApp` public resolver states.

**Quickstart/checks**: [quickstart.md](Zquickstart.md) captures build/test commands, Playwright UI-test ZZXPH3Z commands, API Swagger dev check, manual UI checks, ChatWebAppr resolve checks, schema ZZXPH4Z checks and no-EF-migration checks.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` on `specs/FB-006-chat-links/plan.md`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: PASS.
- **BRD Product.Name counted**: PASS.
- **Feature Backlog item selected**: PASS.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **No accidental complication/distributed components**: PASS - API remains Portal-hosted.
- **Security/config/data Rules Complied with**: PASS.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: PASS.
- **Schema sync with remote target database planned**: PASS.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS - backend/API/schema tests in `Portal.Tests`; UI confirmation/delete diagnostics in `Portal.UiTests` with Portal readiness/startup requirement.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

> Complete only if there are violations of the Constitution Check that have been explicitly agreed upon.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
