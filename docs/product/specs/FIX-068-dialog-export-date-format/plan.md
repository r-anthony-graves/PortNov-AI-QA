# FIX-068 Dialog Export date format

** Branch**: `FIX-068-dialog-export-date-format` | **Date**: 2026-07-22 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FIX-068-dialog-export-date-format/spec.md`

## Summary

Make local timestamps in Dialog Export compact: preview table and downloaded local columns should render`MM/dd/yyyy h:mm tt (TZ)`, e.g. `09/07/2026 4:38 AM (PDT)`. Add Dialog Export-specific local-time display mode in `portal-local-time.js`use it only in `Portal/Views/DialogExport/Index.cshtml`, and add an export-specific server formatter for local package columns while preserving UTCcolumns.

## Technical context

**Language/version**: C# / .NET 8, Razor, JavaScript.  
**Basic dependencies**: ASP.NET Core MVC, EF Core, Bootstrap/INSPINIA, Microsoft.Playwright, existing `Portal.Services.Time`.  
**Warehouse**: MS SQL through existing Dialog Export query service; schema unchanged.  
**Testing**: xUnit backend tests in `Portal.Tests`; Playwright xUnit tests in `Portal.UiTests`; app build via `dotnet build Portal/Portal.csproj --no-restore`.  
**Target platform**: ASP.NET Core Portal.  
**Type of project**: ASP.NET Core MVC modular monolith.  
**Productivity objectives**: no measurable runtime impact; format-only operations.  
**Limitations**: preserve Dialog Export routes, hidden browser timezone fields, UTC audit columns, entitlement checks, export formats, Database workflow and no new frontend pipeline.  
**Scale/volume**: Dialog Export Razor preview, local-time JS formatting, Dialog Export query/service tests, focused UI test and Spec Kit docs/backlog.

## Constitutional review

- **Architecture of MVC/Razor**: PASS. Existing Razor/JS/service boundaries are preserved.
- **BRD Product.Name counted**: PASS. Export readability improves existing dialog management workflow.
- **Feature Backlog item selected**: PASS. Related `FB-036` and `FB-064`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS. `docs/Bug-Backlog.md` item `FIX-068`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS. `FIX-068-dialog-export-date-format`.
- **Dedicated git branch created for bugfix**: PASS. Current branch `FIX-068-dialog-export-date-format`.
- **Final commit for bugfix scheduled**: PASS. `fix(FIX-068): dialog export date format`.
- **MVP/US market/out-of-scope checked**: PASS. Owner-provided US numeric date format is scoped to Dialog Export.
- **UI/navigation agreed to plan**: PASS. Owner provided exact target format; no navigation change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS. Existing forms/download buttons remain unchanged.
- **UILib examples reviewed for UI/navigation**: PASS. `UILib/table_basic.html`, `UILib/form_basic.html`.
- **UI tests for UI changes scheduled**: PASS. `Portal.UiTests/FIX-068-dialog-export-date-format.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS. Expected fail before JS/Razor production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS. Same filter must pass.
- **Playwright browser-launch contract saved**: PASS. Test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS. No auth/config/data storage changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE; no schema changes.
- **Database project does not include environment-specific SQL security bindings**: PASS. None added.
- **SSDT/MSBuild check selected correctly**: PASS. App-only build; SSDT not required.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS. Existing fallback diagnostics remain enough.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-068-dialog-export-date-format/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md

Portal/Views/DialogExport/
└── Index.cshtml

Portal/wwwroot/js/
└── portal-local-time.js

Portal/Services/DialogExport/
└── DialogExportQueryService.cs

Portal.Tests/DialogExport/
└── FB064_DialogExportLocalColumnsTests.cs

Portal.UiTests/
└── FIX-068-dialog-export-date-format.cs
```

**Decision on structure**: keep generic timestamp formatter unchanged for other Portal pages; introduce Dialog Export-specific compact mode at the view/JS and package-query boundary.

## Phase 0: Research

- Current browser display is controlled by `Portal/wwwroot/js/portal-local-time.js`, which formats `.js-local-time` as `MMM d, yyyy, h:mm tt TZ (UTC offset)` unless `data-local-time-format="compact"` removes timezone entirely.
- Dialog Export preview uses `.js-local-time` without a format override in `Portal/Views/DialogExport/Index.cshtml`.
- Downloaded package local columns are generated by `DialogExportQueryService` through `ILocalTimeFormatter`, so they currently inherit the long FB-064 format.
- `UILib/table_basic.html` supports compact table cells; no new component or navigation pattern is needed.

## Phase 1: Design

**Data model**: no data model changes. Local timestamp strings remain presentation/export fields in existing records.

**Contracts**: Dialog Export local display contract: `MM/dd/yyyy h:mm tt (TZ)` with abbreviation derived from the timestamp timezone. UTC export columns remain ISO 8601 UTC values.

**Quick start/checkout**: See [quickstart.md](./quickstart.md).

**Backlog closeout**: Close `FIX-068` in `docs/Bug-Backlog.md` only after pre/post UI trace, focused backend tests, app build, browser-launch scan, no-schema/no-env checks and final commit.

**Agent context**: `AGENTS.md` points to this plan.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| None | Not applicable | Not applicable |
