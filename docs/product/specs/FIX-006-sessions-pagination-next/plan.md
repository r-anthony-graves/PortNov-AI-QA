# Implementation Plan: Sessions Pagination Next

**Branch**: `FIX-006-sessions-pagination-next` | **Date**: 2026-05-15 | **Spec**: [spec.md](spec.md)
**Input**: specification from `specs/FIX-006-sessions-pagination-next/spec.md`

## Summary

Correct Portal Sessions pagination so that the ZZXPH0ZZ/ZZXPH1ZZ buttons generate the canonical URL of the `/ChatSessions` list with the `/ChatSessions` button.Qury filters are not included in the 404 route. Add Playwright Reproduction from 26Sessions and fix pre-fix fail, then perform minimum Razor/route fix and post-fix regression.

2026-05-15: route action list named `ChatSessionsIndex`, pagination helper switched to `Url.RouteUrl(...)`, FIX-006 UIFB-010 Sessions UI suite stabilized on `DOMContentLoaded` instead of `networkidle` for realtime Sessions page.

## Technical Context

**Language/Version**: C# / .NET 8, Razor Views
**Primary Dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Bootstrap/INSPINIA, Font Awesome, Playwright in ZZXPH0Z
**Storage**: MS SQL via EF Core; Database project does not change
**Testing**: `dotnet build Portal/Portal.csproj`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatSessionDashboard"`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_006_sessions_pagination_next`
**Target Platform**: Portal authorized Sessions dashboard
**Project Type**: ASP.NET Core MVC/Razor modular monolith
**Performance Goals**: No additional DB queries; change only the generation of the pagination URL.
**Constraints**: Save attribute route `/ChatSessions`, `[Authorize]`, owner-scoped query, default route, layout/sidebar/topbar, without EF migrations and schema changes.
**Scale/Scope**: `Portal/Views/ChatSessions/Index.cshtml`, route compatibility to `Portal/Controllers/ChatSessionsController.cs`, `Portal.UiTests/FIX-006-sessions-pagination-next.cs`, Spec Kit docs, if necessary.

## Constitution Check

- **Architecture of MVC/Razor**: PASS - The fix remains in the existing MVC/Razor dashboard.
- **BRD Product.Name counted**: PASS - owner session dashboard from BRD remains available.
- **Feature Backlog item selected**: PASS - 'FB-010: Dashboard sessions'.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md`, `FIX-006`, closed 2026-05-15.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-006-sessions-pagination-next`.
- **MVP/US market/out-of-scope checked**: PASS - operational dashboard MVP path.
- **UI/navigation agreed to plan**: PASS - UI does not change, the existing transition is corrected.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS button markup/style is saved.
- **Portal UI Conventions Complied with**: PASS - existing layout/table/button conventions preserved; tabs/confirmation/notifications not applicable.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-006-sessions-pagination-next.cs`, readiness `GET http://localhost:64921/Chats`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - same test expected to fail before production fix with 404/canonical URL assertion.
- **Post-fix UI regression scheduled for bugfix**: PASS - same test must pass after fix.
- **Playwright browser-launch contract saved**: PASS - UI test uses `UiBrowserLauncher`, no direct `Chromium.LaunchAsync` in feature test.
- **No accidental complication/distributed components**: PASS - no new services/components.
- **Security/config/data Rules Complied with**: PASS - no secrets/config changes; owner-scope unchanged.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema change.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - existing dashboard log includes Page/PageSize; no PII added.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FIX-006-sessions-pagination-next/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── sessions-pagination-contract.md
└── tasks.md
```

### Source Code (repository root)

```text
Portal/
├── Controllers/ChatSessionsController.cs
└── Views/ChatSessions/Index.cshtml

Portal.UiTests/
└── FIX-006-sessions-pagination-next.cs
```

**Structure Decision**: Primary fix belongs where pagination hrefs are generated. Controller route changes are only allowed as compatibility hardening if the broken URL is already being emitted.

## Phase 0: Research

- Pagination URL root cause -> resolve by inspecting rendered `Next` href and route status in pre-fix Playwright trace.
- Route contract -> ensure list route is canonical `/ChatSessions` and detail route remains `/ChatSessions/{sessionId:guid}`.
- UI evidence strategy -> seed 26 owned sessions for current UI user and click real `Next` button.

## Phase 1: Design

**Data model**: [data-model.md](data-model.md) confirms no EF/Database schema changes.

**Contracts**: [sessions-pagination-contract.md](contracts/sessions-pagination-contract.md) defines canonical URL and filter preservation.

**Quickstart/checks**: [quickstart.md](quickstart.md) records pre/post UI commands, backend checks and build.

**Agent context**: `AGENTS.md` updated to point at this plan while FIX-006 is active.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
