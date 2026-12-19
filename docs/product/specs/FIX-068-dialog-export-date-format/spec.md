# Bugfix specification: FIX-068 Dialog Export date format

**Feature Branch**: `FIX-068-dialog-export-date-format`  
**Created.**: 2026-07-22  
**Status**: Draft  
**Input description**: "you need to change the format of the date display in Dialog Export. The format is too long now. You need to bring to the form 09/07/2026 4:38 AM (PDT).

## Purpose and boundaries

- **Purpose of the user script**: The authorized user opens `Dialog Export`, browses preview/download local timestamps and sees compact browser-local values such as `09/07/2026 4:38 AM (PDT)` instead of long month-name plus numeric-offset labels.
- **Outside the region**: UTC storage/audit columns, date filter semantics, export formats set, entitlement logic, routes, navigation/sidebar/topbar, Database schema, frontend pipeline, ZZXPH2Z Portal timestamp displays.
- **User roles affected**: Authorized Portal account holder downloading dialog export.
- **BRD compliance**: `docs/Product.Name-BRD.md` sections for dialog/session management and export/action flows.
- **backlog correspondence**: `docs/Feature-Backlog.md`: `FB-036: Dialog Export` and timestamp contract from `ZFB-064: Local display timestamps and timezone-safe booking`; bugfix `FIX-068`.
- **Backlog closeout: not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-068`, status open to pre/post UI trace, backend tests, build/no-schema checks and final commit.
- **Git workflow**: dedicated branch `FIX-068-dialog-export-date-format` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory, expected `fix(FIX-068): dialog export date format` message.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP as readability polish for existing export workflow; the `MM/dd/yyyy h:mm tt (TZ)` format corresponds to the US-market date display in the owner-provided example.

## Current defect

- **Observable behavior**: Dialog Export local timestamps render with a long label, e.g. month name plus timezone abbreviation and numeric offset (`Sep 7, 2026, 4:38 AM PDT (UTC-07:00)`).
- **Expected behaviour**: Dialog Export local timestamps render as `MM/dd/yyyy h:mm tt (TZ)`, for example `09/07/2026 4:38 AM (PDT)`.
- **Reproducibility**: always for Dialog Export preview rows and local timestamp fields generated for export packages when browser timezone is available.
- **Influence on the user/business**: tables and exported files are harder to scan; timestamp columns become wider than needed.
- **Probable area of failure**: `Portal/wwwroot/js/portal-local-time.js` for preview display and `Portal.Services.DialogExport` local timestamp formatting for downloaded export packages.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-068-dialog-export-date-format.cs`, filter `FullyQualifiedName~FIX_068_dialog_export_date_format`, expected fail before production fix because the last activity cell still contains the long FB-064 timestamp format.

## UI, navigation and coordination

- **Pages affected**: `/DialogExport`.
- **Shapes affected**: existing filter/download forms preserve hidden browser timezone fields; no behavior changes.
- **Affected tables/lists**: Dialog Export preview table timestamp columns `Started`, `Last activity`, `Completed`.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Owner provided exact target format.
- **Selected and agreed decision**: use compact Dialog Export format `MM/dd/yyyy h:mm tt (TZ)` for preview and local export columns; keep explicit UTC columns in downloaded packages unchanged.
- **UILib reference examples**: `UILib/table_basic.html` for compact table timestamp cells; `UILib/form_basic.html` for unchanged filter/download forms.
- **Component style**: existing `_Layout`, `wrapper-content`, `ibox`, Bootstrap table and Font Awesome download buttons remain unchanged.
- **Portal UI Conventions**: no new tabs, confirmations or notifications; existing form and notification patterns are preserved.

## User scenarios and verification

### User Story 1 - Compact Dialog Export timestamps (Priority: P1)

Dialog Export and can scan timestamp columns without long timezone offset text.

**Why is this a priority?**: this is the full user-visible defect and affects the primary preview table.

**Independent verification**: seed a session with `LastActivityUtc = 2026-09-07T11:38:00Z`, open Dialog Export in browser timezone `America/Los_Angeles`, and assert the last activity cell is exactly `09/07/2026 4:38 AM (PDT)`.

**Acceptance scenarios**:

1. **Dano.** browser timezone `America/Los_Angeles` and `LastActivityUtc = 2026-09-07T11:38:00Z`, ** when** the user opens `/DialogExport`, **then** `Last activity` displays `09/07/2026 4:38 AM (PDT)`.
2. **Dano.** The same export package is built with browser timezone context, ** when** downloads user CSV/XLSX/JSON/PDF,Local timestamp fields use the same compact format while `*Utc` fields remain ISO UTC audit values.

### Border cases

- Browser timezone unavailable: Dialog Export keeps safe UTC/fallback behavior and does not invent a local timestamp.
- DST abbreviation is derived from the actual instant, so summer dates show `PDT` and winter dates show `PST`.
- Null completed timestamp remains blank/null and is displayed as `-` in preview.
- UTC columns in export files remain unchanged for audit/integration consumers.

## Requirements

### Functional requirements

- **FR-001**: Dialog Export preview timestamps MUST support a compact local format `MM/dd/yyyy h:mm tt (TZ)`.
- **FR-002**: Dialog Export downloaded package local timestamp columns (`StartedLocal`, `LastActivityLocal`, `CompletedLocal`, `CreatedLocal`, `UploadedLocal`) MUST use the same compact format when browser timezone is applied.
- **FR-003**: Explicit UTC fields and columns MUST remain ISO UTC values and retain existing names.
- **FR-004**: Fix MUST NOT change date filter boundaries, search/filter behavior, export entitlement checks or available export formats.

### Authorization and security

- **AUTH-001**: `/DialogExport` and downloads remain authenticated-only and owner-scoped.
- **AUTH-002**: Existing download POST antiforgery and server-side validation remain unchanged.
- **AUTH-003**: Browser timezone hidden fields remain untrusted request input and are validated through existing resolver.

### Data and models

- **Substances**: existing Dialog Export package/session/message/attachment records and request-scoped browser time context.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL data through EF Core query service.
- **Business settings/tariffs/limits**: unchanged.
- **File configuration**: No new env/config variables.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: not applicable; SQL users/logins/server principals/role memberships not added.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: No need.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: Existing browser timezone fallback diagnostics remain.
- **Runtime service debug panel**: not used.
- **User errors**: existing invalid date/timezone fallback messages remain unchanged.
- **Developer/operational errors**: no new diagnostics required; verify no secrets/PII are added to logs.

## Criteria for success

### Measurable results

- **SC-001**: `Portal.UiTests/FIX-068-dialog-export-date-format.cs` passes after fix and captures the exact preview value `09/07/2026 4:38 AM (PDT)`.
- **SC-002**: Focused DialogExport backend tests confirm local export columns use compact format while UTC fields remain ISO UTC.
- **SC-003**: `dotnet build Portal/Portal.csproj --no-restore` succeeds.
- **SC-004**: No `Database/` or env-template files change.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: focused tests under `Portal.Tests/DialogExport` and `Portal.Tests/Time` for Dialog Export compact local formatting.
- **UI checks**: `Portal.UiTests/FIX-068-dialog-export-date-format.cs`; `UILib/table_basic.html` and `UILib/form_basic.html` as references; desktop preview timestamp assertion.
- **Pre-fix UI Verification for Bugfix**: before production code change, run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_068_dialog_export_date_format`; expected fail on long timestamp format.
- **Post-fix UI Verification for Bugfix**: same filter must pass after JS/service changes; result recorded in `quickstart.md`.
- **Git branch/commit for bugfix**: final commit on `FIX-068-dialog-export-date-format`, message `fix(FIX-068): dialog export date format`.
- **Launching UI tests**: standard order from `AGENTS.md`: check `http://localhost:64921/Chats`, compose fallback if needed, run through shared `UiBrowserLauncher`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema changes; confirm no `Database/` diffs.
- **Feature Backlog Closeout: Not applicable to bugfix.

## Assumptions

- Owner-provided target `09/07/2026 4:38 AM (PDT)` is the canonical US-style `MM/dd/yyyy h:mm tt (TZ)` format.
- The compact format is scoped to Dialog Export; other Portal/ChatWebApp timestamp displays retain the existing FB-064 format unless explicitly updated later.
- Keeping UTC audit columns unchanged protects integrations and avoids data contract churn.
