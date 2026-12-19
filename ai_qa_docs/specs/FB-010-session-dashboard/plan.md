# Implementation plan: Dashboard sessions

> **UPDATED BY FB-028 (2026-05-13)**: Portal Sessions collected fields now use simple `ChatSessionStructuredDataState`; historical `ChatSessionFieldValues` references are obsolete and must not be used for new dashboard work.
**Branch**: `FB-010-session-dashboard` | **Date**: 2026-05-06 | **Spec**: [spec.md](./spec.md)
**Input**: specification from `specs/FB-010-session-dashboard/spec.md`

## Summary

Implement read-only dashboard for chat sessions in Portal: new sidebar `Sessions` item, list-first page with basic UI-status/template/date GET filters, pagination detail and separate page for session summary, transcript, collected fields and attachment references. UI-status is calculated from `ChatSessionStatus` + `AiState`; session label in MVP anonymous `Session #<short-id>`. UI remains calm and scanned: no tabs, drawers, modal transcript preview, bulk actions, and operator controls. After FB-028 collected fields are read from simple `ChatSessionStructuredDataState`; if the current business JSON is missing, pending, failed or not parsed, the UI shows `Unknown`.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome  
**Storage**: MS SQL via EF Core for session/transcript/field/attachment data; schema managed by `Database` project; EF migrations not used  
**Testing**: `dotnet build Portal.sln`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB010`; feature-specific Playwright tests in `Portal.UiTests/FB-010-session-dashboard.cs` via `Portal.UiTests/portal-ui.local.runsettings` after readiness check `GET http://localhost:64921/Chats`  
**Target Platform**: ASP.NET Core MVC web application `Portal`  
**Project Type**: ASP.NET Core MVC modular monolith with shared MS SQL data store for Portal and ChatWebApp  
**Performance Goals**: the user opens the list and details of the desired session in 3 clicks or less; up to 100 sessions as a result of the filter are displayed without horizontal overflow on the desktop and without overlays on mobile  
**Constraints**: save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow; do not add real-time/operator/export controls; do not add a new frontend framework or build pipeline  
**Scale/Scope**: FB-010 covers owner-only list, filters, pagination, detail read view, transcript, collected fields, attachment references, backend tests and UI tests; state-changing actions and ZZXPH2Z remain outside the scope

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - new functionality is added to Portal via MVC controller, Razor views and view models.
- **BRD Product.Name counted**: PASS - `docs/Product.Name-BRD.md` sections 5.4, 5.9.2, 6.5, US-017, US-018.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-010: Dashboard sessions'.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch `FB-010-session-dashboard`, spec dir `specs/FB-010-session-dashboard`.
- **MVP/US market/out-of-scope checked**: PASS spec fixes the MVP/US market and excludes operator mode, export, campaigns, advanced analytics.
- **UI/navigation agreed to plan**: PASS spec captures one sidebar `Sessions`, list-first page, detail page and minimum filters.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - use `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap table/forms and Font Awesome icons.
- **Portal UI Conventions Complied with**: PASS - tabs/destructive confirmation does not apply; notifications are used via shared notification stack for recoverable errors.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-010-session-dashboard.cs`, readiness `GET http://localhost:64921/Chats`, if necessary compose startup.
- **Playwright browser-launch contract saved**: PASS - feature-specific tests must use `Portal.UiTests/UiBrowserLauncher.cs`, direct `playwright.Chromium.LaunchAsync(...)` is prohibited.
- **No accidental complication/distributed components**: PASS - read-only Portal dashboard without new services, realtime channels or external analytics.
- **Security/config/data Rules Complied with**: PASS - Identity authenticated access and owner filter for each query/detail route.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - No new env variables.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - schema changes not planned; existing Database tables already include required session/message/field/attachment data.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE – No new business-managed settings.
- **Schema sync with remote target database planned**: NOT APPLICABLE - schema diff is not expected; if unexpected schema change, return to the spec/plan update.
- **EF Core Models and Database Project aligned**: PASS - Existing EF models and Database objects are already aligned for the dashboard read model.
- **Logging and error handling planned**: PASS - Serilog for list/detail access, forbidden/not found and data load errors without transcript/PII payload.
- **Tests/tests added or scheduled**: PASS - backend query tests, UI navigation/filter/detail tests, build.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-010-session-dashboard/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── session-dashboard.md
└── checklists/
    └── requirements.md
```

### Source Code (repository root)

```text
Portal/
├── Controllers/
│   └── ChatSessionsController.cs          # list/detail GET actions
├── Models/ChatSessions/
│   └── ChatSessionDashboardViewModels.cs  # list, filter, detail, transcript, field view models
├── Views/ChatSessions/
│   ├── Index.cshtml                       # Sessions list + compact filters
│   └── Details.cshtml                     # session summary, transcript, fields, attachments
├── Views/Shared/
│   └── _Navigation.cshtml                 # one Sessions sidebar item
└── wwwroot/
    └── css/style.css                      # only small reusable tweaks if existing classes are insufficient

Portal.Tests/
└── ChatSessions/
    └── ChatSessionDashboardTests.cs       # query/filter/ownership/detail mapping tests

Portal.UiTests/
└── FB-010-session-dashboard.cs            # feature-specific Playwright UI tests via UiBrowserLauncher
```

**Structure Decision**: dashboard logic stays in `Portal` because it is authenticated owner UI. Use a dedicated `ChatSessionsController` rather than expanding `ChatSessionAttachmentsController`, because attachments are only one detail subsection. Keep view models in `Portal/Models/ChatSessions` next to existing session models and attachment view models. No new Database files are expected.

## Phase 0: Research

- Session dashboard route/navigation -> resolved in [research.md](./research.md): `ChatSessionsController` with `/ChatSessions` list and `/ChatSessions/{id}` detail; sidebar text "Sessions".
- UI density and filters -> resolved in [research.md](./research.md): three visible GET filters only: combined UI-status, chat template, date range; no advanced drawer for MVP.
- Owner-only data access -> resolved in [research.md](./research.md): every query filters by `OwnerUserId == current Identity user id`; direct foreign access returns `NotFound`.
- Data/schema readiness -> resolved in [research.md](./research.md): existing tables and indexes cover list/detail; no schema change planned.
- Transcript/collected-fields rendering -> resolved in [research.md](./research.md): chronological transcript and compact field summary, read-only.

## Phase 1: Design

**Data model**: read-only view models for combined UI-status filters, anonymous session labels, paged session rows, detail summary, transcript messages, collected field rows and attachment rows; documented in [data-model.md](./data-model.md).

**Contracts**: MVC route/UI contract for `/ChatSessions`, `/ChatSessions/{sessionId}`, query parameters, empty/error states and authorization behavior documented in [contracts/session-dashboard.md](./contracts/session-dashboard.md).

**Quickstart/checks**: build, backend tests, UI readiness/Playwright flow, `.env.example` non-applicability and Database no-diff check documented in [quickstart.md](./quickstart.md).

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-010-session-dashboard/plan.md`.

## Constitution Check

*Post-design re-check.*

- **Architecture of MVC/Razor**: PASS - design uses existing Portal MVC/Razor boundaries.
- **BRD Product.Name counted**: PASS - dashboard and details map to US-017/US-018.
- **Feature Backlog item selected**: PASS - FB-010.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - no unresolved UI alternatives remain.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - notifications only; no tabs/confirmation.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-010-session-dashboard.cs`.
- **Playwright browser-launch contract saved**: PASS - use shared `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema diff planned.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

There are no violations of Constitution Check.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
