# Implementation plan: Export of dialogues

** Branch**: `FB-036-dialog-export` | **Date**: 2026-05-18 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FB-036-dialog-export/spec.md`

**Note**: This plan was completed by the `/speckit.plan` team.

## Summary

Add to Portal a separate top-level sidebar `Dialog Export` next to `Sessions` and a separate authorized page`/DialogExport`, where the session owner filters chat template, status, UTC period type/date range and search bysession label/id + transcript text, sees the preview of the found sessions and downloads the entire current filter result in theJSON, CSV, XLSX or PDF. Direct export limited to 100 sessions, protected by owner scope and new DB-backed capability`DialogExport` (Freely disabled, Basic/Gold enabled) Exports include session metadata, collected business JSON, fulltranscript, summary and attachment metadata; raw attachment files are not included. CSV/XLSX uses normalizedtables `Sessions`, `Messages`, `CollectedData`, `Attachments`; CSV returns as a ZIP packet of individual CSV files, XLSX as a workbookwith separate sheets. The solution remains inside the MVC/Razor modular monolith, without async job history, external services, EF.migrations or a new front-end pipeline.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, existing Portal notification stack, `System.Text.Json`, `System.IO.Compression.ZipArchive` for CSV package, planned backend package `ClosedXML` for XLSX, planned backend package `PDFsharp/MigraDoc` for PDF report generation  
**Warehouse**: MS SQL via EF Core for sessions/transcript/summary/attachments, `DialogExport` plan capability and `DialogExport.MaxSessions` system limit; schema/seedmanaged by the `Database` project, then synchronized with the remote target database via schema compare/sync; EF migrationsforbidden  
**Testing**: `dotnet build Portal.sln`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB036`; feature-specific Playwright tests in `Portal.UiTests/FB-036-dialog-export.cs` through `Portal.UiTests/portal-ui.local.runsettings` after readiness check `GET http://localhost:64921/Chats`; browser launch only through `Portal.UiTests/UiBrowserLauncher.cs`  
**Target platform**: ASP.NET Core web application `Portal`; `ChatWebApp` does not receive UI changes and remains only a source of persisted ZZXPH2Z  
**Type of project**: ASP.NET Core MVC modular monolith  
Productivity objectives**: filtered preview and direct export must handle up to 100 matching sessions withoutasync jobs; requests over 100 matching sessions are rejected before file generation; owner-scope queries must avoidexport or scanning unrelated owners' data; generated files should stream/return as download without writing persistentlyexport  
**Limitations**: save route `{controller=Home}/{action=Main}/{id?}`, existing layout/sidebar/topbar/profile/global search, Identity flow, Database-project schema workflow,no EF migrations, no new frontend framework/build pipeline, no raw attachment binaries, no saved export jobs/history, no email/webhook/SMS/event-triggeredexport, no transcript/body/collected JSON values in logs  
**Scale/volume**: one new controller/page/service set in `Portal`; one sidebar item; one owner-scoped export query pipeline; four direct download format writers; one new plan capability seed and one system limit seed; backend/unit/schema tests and Playwright UI tests; no new persistent export tables

## Constitutional review

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - UI is implemented in `Portal` MVC controller/Razor views; export services remain within modular monolith.
- **BRD Product.Name counted**: PASS - implements `docs/Product.Name-BRD.md` 4, 5.4, 5.6, 6.5 US-018/US-019 and 8 tariff row "Webhoek / export".
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-036: Export of dialogues'.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not `FIX-XXX`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec dir: `FB-036-dialog-export`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS - direct dialog export is MVP; team/legal archive/scheduled jobs/CRM upload/raw attachment bundles remain out of scope.
- **UI/navigation agreed to plan**: PASS - spec clarifies `Dialog Export` top-level sidebar item next to `Sessions`, route `/DialogExport`, no topbar/profile/global search changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - use `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap forms/tables/buttons and Font Awesome icons.
- **Portal UI Conventions Complied with**: PASS - no tabs; no destructive confirmation needed for read-only export; validation/export/entitlement results use notification stack and inline validation.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-036-dialog-export.cs`; readiness `GET http://localhost:64921/Chats`; compose startup when needed.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific tests use only `Portal.UiTests/UiBrowserLauncher.cs`, no direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no async export queue, no external storage, no microservice, no workflow engine.
- **Security/config/data Rules Complied with**: PASS - Identity auth, owner-scoped queries, antiforgery for download POST, DB-backed capability/limit, PII-safe logs and filenames.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new external service/bootstrap secret; package additions do not require env variables.
- **Database Project: Source of Truth for Schema**: PASS - `DialogExport` capability and `DialogExport.MaxSessions` limit are seeded through `Database/dbo/PostDeployment/SeedSettings.sql`; no EF migrations.
- **Business settings/tariffs are stored in the database**: PASS - `DialogExport` capability and max sessions limit are DB-backed.
- **Schema sync with remote target database planned**: PASS - controlled schema compare/sync to development/test MS SQL target with post-sync capability/limit smoke checks.
- **EF Core Models and Database Project aligned**: PASS - no new persistent entity expected; if implementation adds one, it must update EF model and Database project together.
- **Logging and error handling planned**: PASS - Serilog events for page open, filters, request, success, entitlement rejection, validation/limit rejection, empty result, tampering and generation failure without transcript/PII payloads.
- **Tests/tests added or scheduled**: PASS - backend export query/format/capability/limit/schema tests and Playwright UI tests planned.
- **Documentation and specifications in Russian**: PASS - feature docs in Russian with technical identifiers in English.

## Structure of the project

### Documentation of this feature

```text
specs/FB-036-dialog-export/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── dialog-export-ui-contract.md
│   ├── dialog-export-data-contract.md
│   └── dialog-export-security-contract.md
└── checklists/
    └── requirements.md
```

### Source code from the repository root

```text
Portal/
├── Controllers/
│   └── DialogExportController.cs             # GET preview and POST download actions
├── Models/
│   └── DialogExport/
│       ├── DialogExportViewModels.cs         # filters, preview rows, format options
│       └── DialogExportModels.cs             # export DTOs/records if not service-local
├── Services/
│   └── DialogExport/
│       ├── IDialogExportServices.cs          # query, capability, writer interfaces
│       ├── DialogExportQueryService.cs       # owner-scoped filtering/projection
│       ├── DialogExportCapabilityService.cs  # DialogExport plan capability + limit
│       ├── DialogExportFileService.cs        # orchestrates format writers
│       ├── DialogExportJsonWriter.cs
│       ├── DialogExportCsvPackageWriter.cs
│       ├── DialogExportXlsxWriter.cs
│       └── DialogExportPdfWriter.cs
├── Views/
│   └── DialogExport/
│       └── Index.cshtml                      # filters, preview list, format/download action
├── Views/
│   └── Shared/
│       └── _Navigation.cshtml                # add Dialog Export item next to Conversations/Sessions
└── Program.cs                                # DI registrations for DialogExport services

Database/
└── dbo/
    └── PostDeployment/
        └── SeedSettings.sql                  # add DialogExport capability and DialogExport.MaxSessions limit

Portal.Tests/
├── DialogExport/
│   ├── FB036_DialogExportQueryTests.cs
│   ├── FB036_DialogExportWriterTests.cs
│   ├── FB036_DialogExportCapabilityTests.cs
│   └── FB036_DialogExportSchemaTests.cs
└── Settings/
    └── existing settings/capability tests updated if needed

Portal.UiTests/
└── FB-036-dialog-export.cs
```

**Decision on structure**: FB-036 gets its own `DialogExport` controller/service/model folder because it is a distinct page and workflow, but query code reuses existing `ChatSession`/`ChatMessage`/`ChatSessionStructuredDataState`/`ChatSessionSummary`/`ChatSessionAttachment` domain models instead of adding export tables. Format writers are separated behind small interfaces so JSON/CSV/XLSX/PDF behavior can be tested independently without coupling UI/controller tests to file internals.

## Phase 0: Research

- Direct export vs persistent jobs -> the solution is fixed in [research.md] (research.md).
- Owner-scoped query and transcript search -> the solution is fixed in [research.md] (research.md).
- `DialogExport` capability and `DialogExport.MaxSessions` DB settings -> solution is fixed in [research.md] (research.md).
- Export writer dependencies and format strategy -> the solution is fixed in [research.md] (research.md).
- CSV/XLSX normalized layout -> solution is fixed in [research.md] (research.md).
- PDF human-readable report generation -> the solution is fixed in [research.md] (research.md).
- Security, PII-safe logging and filename boundaries -> the solution is fixed in [research.md] (research.md).

## Phase 1: Design

**Data model**: [data-model.md](data-model.md) describes runtime view models, export DTOs, query filters, entitlement/limit settings, normalized table records and validation/state transitions. No new persistent export tables are planned.

**Contracts**: contracts define the user-visible page flow, download request/response behavior, normalized export data shape and security/limit boundaries:
- [dialog-export-ui-contract.md](contracts/dialog-export-ui-contract.md)
- [dialog-export-data-contract.md](contracts/dialog-export-data-contract.md)
- [dialog-export-security-contract.md](contracts/dialog-export-security-contract.md)

**Quick start/checkout**: [quickstart.md](quickstart.md) describes package restore/build, backend tests (`FB036`), UI tests (`FB036`), readiness check on `http://localhost:64921/Chats`, compose startup fallback, `.env.example` check, Database seed/schema checks and post-sync smoke tests.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-036-dialog-export/plan.md`.

## Review of the Constitution after Design

- **Architecture of MVC/Razor**: PASS - design keeps UI in Portal MVC/Razor and export services inside Portal.
- **BRD Product.Name counted**: PASS - design implements US-019 data export and keeps email/webhook/SMS separate.
- **Feature Backlog item selected**: PASS - `FB-036`.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - `Dialog Export` sidebar item and separate page are fixed in spec.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - no tabs; notifications/inline validation planned; no native alert/confirm.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-036-dialog-export.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS.
- **No accidental complication/distributed components**: PASS - no new service boundary, job queue or external storage.
- **Security/config/data Rules Complied with**: PASS - owner scope, antiforgery download, `DialogExport` capability, max limit, PII-safe logging and safe filenames.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: PASS.
- **Schema sync with remote target database planned**: PASS.
- **EF Core Models and Database Project aligned**: PASS - no persistent entity expected; seed changes are Database-only and consumed through existing EF models.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Tracking complexity

There are no violations of the Constitution.

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
