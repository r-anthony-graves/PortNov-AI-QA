# Tasks: Export of dialogues

**Input data**: Design documents from `specs/FB-036-dialog-export/`
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`
**Feature Branch**: `FB-036-dialog-export`

**Tests**: backend export logic includes data access, authorization, validation, file formatting and observability.Therefore, tasks on `Portal.Tests` are mandatory. New UI functionality requires Playwright UI tests in `Portal.UiTests/FB-036-dialog-export.cs`; browserLaunch only through `Portal.UiTests/UiBrowserLauncher.cs`.

**Observability**: FB-036 contains explicit requirements for Serilog/logging/error handling. The tasks below include individual logging checks, secure errors and no transcript/collected JSON/search text/secrets logs.

**Organization**: The tasks are grouped by user story so that each story can be implemented and verified independently after the foundational phase is completed.

## Format: '[ID] [P?] [Story] Description'

`[P]` means that the task can be performed in parallel with other tasks on other files after the task is completed.prerequisites. `[US1]`, `[US2]`, `[US3]`, `[US4]` correspond to user stories from `spec.md`.

## Phase 1: Setup (Common Infrastructure)

**Appointment**: Prepare the structure of the feature without changing behavior.

- [X] T001 Verify that UI/navigation `Dialog Export` solution near ZZXPH1ZZ/ZZXPH2ZZ is fixed in specs/ZZXPH3ZZ/spec.mdZ
- [X] T002 Check that the constitution gate and ban EF migrations/no new frontend pipeline/no async jobs are fixed in specs/ZZXPH0ZZ/plan.md
- [X] T003 [P] Add package references for `ClosedXML` and PDFsharp/MigraDoc in Portal/Portal.csproj
- [X] T004 [P] Create runtime DTO/enums skeleton for export package, filters, formats and validation results in Portal/Models/DialogExport/DialogExportModels.cs
- [X] T005 [P] Create a view model skeleton for filters, preview rows, select options and entitlement state
- [X] T006 [P] Create service interface skeleton for query, capability, file service and format writers in Portal/Services/DialogExport/IDialogExportServices.cs
- [X] T007 [P] Create shared backend test data helper for owned/cross-owner sessions, messages, collected data, summaries, attachments and plan capabilities in Portal.Tests/DialogExport/FB036_DialogExportTestData.cs
- [X] T008 [P] Create Playwright test class skeleton with `FB036` naming and launch via `UiBrowserLauncher` in Portal.UiTests/ZZXPH2ZZ.cs

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: A common framework that blocks user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T009 Check existing MVC routes, default route and authorized shell behavior in ZZXPH0Z
- [X] T010 Update DB seed for capability `DialogExport` (Free disabled, Basic/Gold enabled) and system limit `DialogExport.MaxSessions = 100` in Database/dbo/PostDeployment/SeedSettings.sql
- [X] T011 Add schema/seed tests for `DialogExport`, `DialogExport.MaxSessions`, no export tables and no EF migrations in Portal.Tests/DialogExport/FB036_DialogExportSchemaTests.cs
- [X] T012 [P] Update shared settings test seed for `DialogExport` capability and `DialogExport.MaxSessions` limit in Portal.Tests/Settings/SettingsTestData.cs
- [X] T013 Share filter, format, period type, export package and normalized record contracts in Portal/Models/DialogExport/DialogExportModels.cs
- [X] T014 index/filter/preview/entitlement view models and select list of contracts in Portal/Models/DialogExport/DialogExportViewModels.cs
- [X] T015 Check interfaces for `IDialogExportQueryService`, `IDialogExportCapabilityService`, `IDialogExportFileService` and writers in Portal/Services/DialogExport/IDialogExportServices.cs
- [X] T016 Shared filter normalization and validation helpers for UTC calendar dates, format parsing and trimmed search in ZZXPH0Z
- [X] T017 Implement capability/limit reader for current user `DialogExport` entitlement and max sessions in Portal/Services/DialogExport/DialogExportCapabilityService.cs
- [X] T018 [P] Add foundational capability tests for missing/explicit Free/Basic/Gold capability and max sessions fallback in Portal.Tests/DialogExport/FB036_DialogExportCapabilityTests.cs
- [X] T019 Register DialogExport services and writers in DI without changing the default route in ZZXPH0Z
- [X] T020 Create `[Authorize]` controller skeleton for `GET /DialogExport` and `POST /DialogExport/Download` in Portal/Controllers/DialogExportController.cs
- [X] T021 Create PII-safe Serilog event names/constants for page opened, filters applied, export requested/succeeded/rejected/failed in Portal/Services/DialogExport/DialogExportLogEvents.cs

**Checkpoint: Foundation is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Find dialogs for export (Priority: P1)

**Purpose**: The user opens a separate export page, applies filters by template, status, UTC period/date range and session text/id signal, sees the owner-scoped preview of the sessions found.

**Independent verification**: Prepare owned and cross-owner sessions of different templates/status/date/text values, open `/DialogExport`, apply filters separately and in combination, check query string persistence, empty state and owner isolation.

### Tests / Verification for User History 1

- [X] T022 [P] [US1] Add query tests for owner isolation, template/status filters, UTC LastActivity/Completed period filters and pagination-free preview count in Portal.Tests/DialogExport/FB036_DialogExportQueryTests.cs
- [X] T023 [P] [US1] Add search tests for session label/id and transcript message body matches, excluding collected business JSON search in Portal.Tests/DialogExport/FB036_DialogExportSearchTests.cs
- [X] T024 [P] [US1] Add controller GET tests for query string state, invalid date model state and template/status options to Portal.Tests/DialogExport/FB036_DialogExportControllerTests.cs
- [X] T025 [US1] Add UI tests for sidebar navigation, filter persistence, empty result and clear filters behavior in Portal.UiTests/ZZXPH0ZZ.cs

### Implementation of user history 1

- [X] T026 [US1] Implement owner-scoped base query and available template/status options in Portal/Services/DialogExport/DialogExportQueryService.cs
- [X] T027 Implement `LastActivity` and `Completed` UTC calendar date filters with inclusive `To` day boundary in Portal/Services/DialogExport/DialogExportQueryService.cs
- [X] T028 [US1] Implement search by session label/id and transcript message text without searching by collected business JSON in Portal/Services/DialogExport/DialogExportQueryService.cs
- [X] T029 [US1] Preview projection with message count, collected data indicator and attachment count in Portal/Services/DialogExport/DialogExportQueryService.cs
- [X] T030 [US1] Implement GET `Index` action with normalized filters, capability state and preview model in ZZXPH2Z
- [X] T031 [US1] Implement filter form, format selector placeholder and preview table using `wrapper wrapper-content`, `ibox`, Bootstrap and Font Awesome in Portal/Views/DialogExport/Index.cshtml
- [X] T032 [ZUS1] Add top-level sidebar item `Dialog Export` next to ZZXPH1ZZ/ZZXPH2ZZ in Portal/Views/Shared/_Navigation.cshtml
- [X] T033 [US1] Check the breadcrumb policy for Dialog Export: for single-level `/DialogExport` do not add breadcrumbs.Appearance of the second level route/view to use the existing Portal breadcrumb pattern in Portal/Views/DialogExport/Index.cshtml
- [X] T034 [US1] Implement empty state and clear filters link without native alert/confirm
- [X] T035 [US1] Add PII-safe logging for page opened and filters applied without raw search text in Portal/Controllers/DialogExportController.cs

**Checkpoint: US1 is functional and verifiable independently.

---

## Phase 4: User Story 2 - Download the filtered set in the desired format (Priority: P1)

**Purpose**: The user selects JSON, CSV, XLSX or PDF and downloads all current owner-scoped result set of current filters in the agreed format.

**Independent verification**: for one set of at least 3 sessions, export in all four formats andCheck stable fields, normalized CSV/XLSX tables, formula-safe cells, readable timestamps, safe filenames and no rawattachment content.

### Tests / Verification for User History 2

- [X] T036 [P] [US2] Add package assembly tests for session metadata, transcript, collected data, summary, attachment metadata and no raw attachment storage keys in Portal.Tests/DialogExport/FB036_DialogExportPackageTests.cs
- [X] T037 [P] [US2] Add package tests for invalid historical `BusinessDataJson` exporting as safe `InvalidBusinessJson` collected-data row without raw exception details in Portal.Tests/DialogExport/FB036_DialogExportPackageTests.cs
- [X] T038 [P] [US2] Add JSON writer contract tests for `formatVersion`, UTC timestamps, stable field names and content type in Portal.Tests/DialogExport/FB036_DialogExportJsonWriterTests.cs
- [X] T039 [P] [US2] Add CSV ZIP writer tests for `Sessions.csv`, `Messages.csv`, `CollectedData.csv`, `Attachments.csv`, UTF-8, escaping and formula neutralization in Portal.Tests/DialogExport/FB036_DialogExportCsvWriterTests.cs
- [X] T040 [P] [US2] Add XLSX writer tests for sheets `Sessions`, `Messages`, `CollectedData`, `Attachments`, headers and formula neutralization in Portal.Tests/DialogExport/FB036_DialogExportXlsxWriterTests.cs
- [X] T041 [P] [US2] Add PDF writer smoke tests for readable grouped sessions, long transcript wrapping and no technical stack traces in Portal.Tests/DialogExport/FB036_DialogExportPdfWriterTests.cs

### Implementation of user history 2

- [X] T042 [US2] Export package assembly from current filters with ordered transcript messages and collected data flattening
- [X] T043 [ZUS2] Implement an invalid historical `BusinessDataJson` handling as safe `CollectedData` row with `Source = InvalidBusinessJson` and no generation crash in Portal/Services/DialogExport/DialogExportQueryService.cs
- [X] T044 [US2] `DialogExportFileService` orchestration for format dispatch, content type, empty result and file response payload in ZZXPH2Z
- [X] T045 Implement JSON writer using `System.Text.Json` and stable contract fields in Portal/Services/DialogExport/DialogExportJsonWriter.cs
- [X] T046 [P] [US2] Implement CSV ZIP package writer using `ZipArchive`, UTF-8 and formula-safe CSV escaping in Portal/Services/DialogExport/DialogExportCsvPackageWriter.cs
- [X] T047 [P] [US2] Implement XLSX writer using `ClosedXML` with normalized sheets and formula-safe cell values in Portal/Services/DialogExport/DialogExportXlsxWriter.cs
- [X] T048 Implement PDF writer using PDFsharp/MigraDoc with readable grouped report and wrapped long text in Portal/Services/DialogExport/DialogExportPdfWriter.cs
- [X] T049 [US2] Safe filename generation with fixed `dialog-export` prefix, UTC timestamp and no raw user input
- [X] T050 [US2] Implement antiforgery-protected POST ZZXPH0Z action that exports all sessions matching current filters in Portal/Controllers/DialogExportController.cs
- [X] T051 [US2] Connect download form to current GET filters and selected format without manual row checkboxes in Portal/Views/DialogExport/Index.cshtml
- [X] T052 [US2] Add UI test for successful export action for one downloadable format or safe test seam for download response to Portal.UiTests/ZZXPH0ZZ.cs
- [X] T053 [US2] Add PII-safe logging for export requested and export succeeded with format/result count/correlation id to Portal/Services/DialogExport/DialogExportFileService.cs
- [X] T054 [US2] Check that export controls are not added to Chat Templates Events tab and webhook/email screens in Portal/Views/Chats/_EventsTab.cshtml

**Checkpoint**: US2 is functional and verifiable independently with US1 filters.

---

## Phase 5: User history 3 - Observe tariff rights and privacy (Priority: P1)

**Purpose**: Export is only available to users with `DialogExport` capability, and all preview/download paths retain owner scope and safe disclosure behavior.

**Independent verification**: Free user sees disabled/upgrade state and cannot download, Basic/Gold can filter/export, direct URL/form tampering with owner/session/filter values cannot reveal cross-owner data.

### Tests / Verification for User History 3

- [X] T055 [P] [US3] Add entitlement tests for Free disabled, Basic/Gold enabled and download blocked before writer call in Portal.Tests/DialogExport/FB036_DialogExportEntitlementTests.cs
- [X] T056 [P] [US3] Add privacy/tampering tests for cross-owner template/session attempts, ignored owner ids and no foreign sessions in package in Portal.Tests/DialogExport/FB036_DialogExportPrivacyTests.cs
- [X] T057 [US3] Add UI tests for Free disabled state, Basic/Gold enabled state and direct tampering no-disclosure behavior in Portal.UiTests/ZZXPH0ZZ.cs

### Implementation of user history 3

- [X] T058 [US3] Strengthening capability service so missing/disabled ZZXPH0Z blocks download and returns clear disabled reason in Portal/Services/DialogExport/DialogExportCapabilityService.cs
- [X] T059 [US3] Apply entitlement state to GET page model without disclosing session content to disabled users in Portal/Controllers/DialogExportController.cs
- [X] T060 [US3] Apply entitlement guard to POST `Download` before query package generation and writer dispatch to Portal/Controllers/DialogExportController.cs
- [X] T061 [US3] Check Owner filters on sessions, templates, messages, summaries, structured data and attachments in Portal/Services/DialogExport/DialogExportQueryService.cs
- [X] T062 [US3] Limit export records safe fields and exclude token hashes, attachment storage keys, provider secrets and passwords in Portal/Models/DialogExport/DialogExportModels.cs
- [X] T063 [US3] disabled/upgrade state with non-color-only affordance and disabled export action in Portal/Views/DialogExport/Index.cshtml
- [X] T064 [US3] Add PII-safe logging category for entitlement rejection and tampered owner access without transcript/search/collected values in Portal/Services/DialogExport/DialogExportLogEvents.cs
- [X] T065 [US3] Check that view does not send owner id, session ids or page size as trusted inputs in download form to Portal/Views/DialogExport/Index.cshtml

**Checkpoint: US3 is functional and verifiable independently with Free/Basic/Gold and cross-owner data.

---

## Phase 6: User Story 4 - Understand Errors and Limitations of Export (Priority: P2)

**Purpose**: The user receives inline/notification messages for invalid date range, unsupported format, empty result, >100 sessions and generation failure, and the operation receives PII-safe diagnostics.

*Independent verification**: send invalid date range, unsupported format, empty result, more-than-100 result,entitlement disabled and simulated generation failure; check preserved input values, safe user messages and serilogcontext without transcript/search/collected data.

### Tests / Verification for User History 4

- [X] T066 [P] [US4] Add validation tests for invalid UTC date range, unsupported format, empty result and more-than-100 result rejection in Portal.Tests/DialogExport/FB036_DialogExportValidationTests.cs
- [X] T067 [P] [US4] Add observability tests with test logger ensuring transcript body, collected JSON values and raw search text are not logged in Portal.Tests/DialogExport/FB036_DialogExportObservabilityTests.cs
- [ ] T068 [US4] Add UI tests for inline validation, warning notifications, preserved filters and simulated generation failure in Portal.UiTests/ZZXPH0ZZ.cs

### Implementation of user history 4

- [X] T069 [US4] Implement validation result codes/messages for invalid dates, unsupported formats, empty result and over-limit result in Portal/Services/DialogExport/DialogExportFilterValidator.cs
- [X] T070 [US4] max sessions count guard before package generation and writer dispatch in Portal/Services/DialogExport/DialogExportFileService.cs
- [X] T071 [ZUS4] Implement safe redirect back to `Index` with `TempData["WarningMessage"]` or `TempData["ErrorMessage"]` on validation/limit/generation failures in Portal/Controllers/DialogExportController.cs
- [X] T072 [US4] Inline field validation and notification stack messages while preserving entered filter values in Portal/Views/DialogExport/Index.cshtml
- [X] T073 [US4] writer/generation exceptions into safe failure category without stack traces in UI
- [X] T074 [US4] Add Serilog diagnostics for rejected/failed export with user id, format, sanitized filter summary, result count and correlation id only in Portal/Services/DialogExport/DialogExportFileService.cs

**Checkpoint: US4 completes safe error and diagnostic behavior.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final testing and overall improvements.

- [X] T075 [P] Update actual package names, build/test commands and any blocked checks in specs/ZZXPH0ZZ/quickstart.md
- [X] T076 [P] Check no EF migrations and new export tables in Database/dbo/Tables and Portal/Data; task does not change files
- [X] T077 [P] Check that FB-036 does not require new secrets/external integrations and `.env.example`, Portal/.env.example, ChatWebApp/.env.example do not require updates
- [ ] T078 Execute restore/build validation: `dotnet build Portal.sln` for Portal.sln
- [X] T079 Run backend tests: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB036` for Portal.Tests/Portal.Tests.csproj
- [X] T080 Check availability `http://localhost:64921/Chats`; if Portal is not running, raise stack via Util/docker-compose.yml
- [X] T081 Perform UI tests: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB036` for Portal.UiTests/Portal.UiTests.csproj
- [X] T082 If the compose stack was raised only for UI tests, stop it using Util/docker-compose.yml
- [X] T083 Check desktop/mobile UI, empty/error/disabled/export-ready states, keyboard focus and no overlap/no horizontal overflow in Portal/Views/DialogExport/Index.cshtml
- [X] T084 Check that feature-specific UI tests do not call `playwright.Chromium.LaunchAsync(...)` directly outside Portal.UiTests/UiBrowserLauncher.cs
- [X] T085 Check observability: logs include required event categories and exclude secrets, transcript body, raw search text and collected JSON values in Portal/Services/DialogExport/DialogExportFileService.cs
- [X] T086 Database schema compare/sync plan for additive-only `DialogExport` seed and no data loss risk in Database/dbo/PostDeployment/SeedSettings.sql
- [X] T087 Perform schema/seed tests: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB036_DialogExportSchema` for Portal.Tests/Portal.Tests.csproj
- [X] T088 Check compliance with Portal UI conventions, shared notifications and navigation placement in docs/Portal-UI-Conventions.md

**Open/blocked notes**:
- T068 partially covered by UI tests for inline validation, warning notification and preserved filter values; simulated writer-generation failure is not exposed through a UI test seam.
- T078 was executed, but `Database/Database.sqlproj` is blocked in dotnet CLI by missing local SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets`; targeted project builds passed.

---

## Dependencies and implementation

1. Phase 1 Setup has no dependencies.
2. Phase 2 Foundational depends on Phase 1 and blocks all user stories.
3. US1 depends on Foundation and should land first because it provides filter/preview query and page shell.
4. US2 depends on US1 filters and package source data.
5. US3 depends on Foundation and can be implemented after US1 page shell exists; final P1 readiness requires US1, US2 and US3.
6. US4 depends on US1-US3 behavior and completes P2 validation/observability polish.
7. Final polish runs after the selected scope.

```mermaid
graph TD
    Setup["Phase 1 Setup"] --> Foundation["Phase 2 Foundational"]
    Foundation --> US1["US1 Filter and Preview"]
    US1 --> US2["US2 Download Formats"]
    Foundation --> US3["US3 Entitlement and Privacy"]
    US1 --> US3
    US2 --> US4["US4 Errors and Limits"]
    US3 --> US4
    US4 --> Polish["Final Polish"]
```

## Parallel Execution Examples

### US1

After Foundation, tests `T022`, `T023` and `T024` can be written in parallel because they target separate files. `T026` to `T029` should stay sequential because they build the same query service. `T031` and `T032` can run in parallel after `T030` establishes the model shape.

### US2

After `T040` defines package shape, writer tasks `T042`, `T043`, `T044` and `T045` can run in parallel because each owns a separate writer file. Writer tests `T036`, `T037`, `T038` and `T039` can also run in parallel because they target separate test files.

### US3

`T052` and `T053` can run in parallel because entitlement and privacy tests use separate files. `T056` and `T060` can be coordinated after `T055` so controller and view states stay aligned.

### US4

`T063` and `T064` can run in parallel. `T066` and `T071` touch different services, but `T067`, `T068` and `T070` should stay ordered because they shape failure flow.

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Implement US1 for filter/preview.
3. Implement US2 for direct downloads.
4. Implement US3 before treating the P1 slice as releasable
5. Backend tests and targeted UI tests for the P1 slice.

### Incremental delivery

1. Foundation ready.
2. US1 independently testable preview.
3. US2 independently testable downloads for all formats.
4. US3 entitlement/privacy hardening before exposing downloads.
5. US4 error/limit/diagnostic behavior.
6. Final build, backend, UI and Database checks.

## Independent verification criteria

**US1**: owned sessions only, filters persist in query string, template/status/UTC period/search filters work, collected JSON is not searched, empty state appears.

**US2**: same filtered dataset downloads in JSON, CSV ZIP, XLSX and PDF with stable fields, normalized tables, safe filenames and formula-safe CSV/XLSX values.

**US3**: Free plan cannot download, Basic/Gold can download, direct tampering cannot include cross-owner sessions or disclose foreign identifiers.

**US4**: invalid dates, unsupported format, empty result, more-than-100 result and generation failure produce safe user messages and PII-safe logs.

## Notes

- Do not add EF migrations or code first schema workflow.
- Do not add async export jobs, saved export history, queues, external storage, CRM upload or scheduled exports.
- Do not add raw attachment binaries to export files.
- Do not add export controls to Chat Templates Events, email or webhook screens.
- `docs/Portal-UI-Conventions.md` for notifications, layout and navigation behavior.
- All UI tests for this feature must use `Portal.UiTests/UiBrowserLauncher.cs`.
- `.env.example` updates are not expected unless implementation introduces a new external integration; if that happens, stop and update spec/plan first.

