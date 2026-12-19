# Specification of the feature: Export of dialogues

**Feature Branch**: `FB-036-dialog-export`  
**Created.**: 2026-05-18  
**Status**: Draft  
**Input description**: “ZFB-036: Export of dialogues. To export dialogs add a separate item on the left menu andA separate Portal page. The user must select dialogs with filters at least by chat template, status, period.activity/completion and session text/identifier, then export the selected set to JSON, CSV, XLSX or PDF.Export is not an action within Chat Templates Events and is not mixed with email/webhook delivery.

## Purpose and boundaries

- **Purpose of the user script**: an authorized Portal user opens a separate export page, selects their own.chat sessions by clear filters and downloads the entire result of the current filters in the desired business-friendly format withoutmanually copy transcript and collected business JSON from each session.
- **Outside the region**: export as an action within ZZXPH0ZZ/email/webhook/SMS; email/webhook/SMS delivery; automatic export on occurrenceevents; scheduled/background export jobs and history of export jobs; edit transcript or collected data; delete sessions;export raw attachment file content; cross-tenant/admin export; campaign recipient export; advanced analytics/dashboard charts; direct CRMupload.
- **User roles affected**: Authorized Portal user as chat owner templates/sessions; Free plan user sees unavailability of export under tariff rights; administrator does not receive a new cross-tenant UI.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Sections 4 "Resolution Review" for post-chat actions, 5.4 "AI engine"dialog" for transcript and business JSON, 5.6 "Actions to end the chat" for export action, 6.5 US-018/US-019 "DetailsSessions" and "Data Export", 8 "Tariff Plans (MVP)" in the "Webhoek / Export" part.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-036: Export of dialogues from Events, Notifications and Exports.
- **Bug Backlog Compliance**: This is a backlog feature, not a bugfix.
- **Git workflow**: The current branch `FB-036-dialog-export` created a pre-specify hook prior to changing the spec/backlog artifacts.
- **ZMVP/US market/out-of-scope check**: the feature is included in the MVP for the US market because the BRD clearly requires the download of these sessions.export formats and tariff opportunity "Webhoek / export" for Basic/Gold. HIPAA-ready/legal archive workflows, team exports, nativeMobile export and formal SLA reporting remain outside the MVP.

## Clarifications

### Session 2026-05-18

- Q: Which menu item should I add to the export page? -> A: `Dialog Export` as the top-level item on the left menu next to `Sessions`, route/display context `/DialogExport`.
- Q: What exactly is the user exporting? -> A: All current filter result; manual string selection and bulk selection UI are not included in the MVP.
- Q: What data is included in the export dataset? A: Session metadata, collected business JSON, full transcript, summary and attachment metadata; raw attachment file content is not included in scope.
- Q: What does text search on the export page mean? A: Search matches session label/id and transcript message text; collected business JSON is not involved in the search.
- Q: What is the maximum amount of direct export in the MVP? A: Maximum 100 sessions per export.
- Q: What is the tariff capability of Dialog Export? A: Add new `DialogExport` capability; Free disabled, Basic/Gold enabled.
- Q: How to present a complete dataset in CSV/XLSX? -> A: Normalized tables: `Sessions`, `Messages`, `CollectedData`, `Attachments`; CSV returns a package of separate CSV files, XLSX uses sheet separates.
- Q: How to interpret ZZXPH0ZZ/ZZXPH1ZZ date filters? ZZXPH2ZZ/ZZXPH3ZZ are UTC calendar dates.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: new authorized Portal page for dialog export; existing `Sessions`, `Chats/Create`, `Chats/Edit`, `Events`, email and webhook screens do not receive export controls under FB-036.
- **Shapes affected**: GET form filters with fields `Chat template` (select), `Status` (select), `Period type` (Z`Last activity` or `Completed`Z),ZZXPH5ZZ/ZZXPH6ZZ UTC calendar date range, `Search` (text for session label/id and transcript message text) and `Format` (JSON),CSV, XLSX, PDF; export action starts downloading the entire result of current filters in the selected format.
- **Affected tables/lists**: basic preview/list sessions found with session label, chat template, status, started/lastactivity/completed timestamps, message count, collected data indicator and attachment count; manual row checkbox selection notadded.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: add top-level left menu item `Dialog Export` next to `Sessions`, route/display context `/DialogExport`;topbar/profile/global search not changed; breadcrumbs are not added for single-level `/DialogExport`, but if inside the Dialog Export sectionThe second level of route/view appears and must use the existing Portal breadcrumb pattern.
- **UI alternatives that require harmonization**: Owner confirmed menu label/placement, filtered-result export model and full dataset scope for MVP.
- **Selected and agreed decision**: new separate Portal page and separate left menu item ZZXPH0Z; export notembedded in the `Events` tab; download the entire result of current filters without manual string selection; datasetincludes session metadata, collected business JSON full transcript, summary and attachment metadata without rawattachment files.
- **Component style**: use existing `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap grid/form/tableclasses and Font Awesome icons for filter/export actions; do not add a new UI framework, icon package or frontend buildpipeline.
- **Portal UI Conventions: tabs do not apply because backlog requires a separate page; confirmation dialog does not applyrequired for the export itself, because the action read-only, but if there is an irreversible-like cleaning/cancellation generatedartifact, it must use shared confirmation dialog; validation/export failures and entitlement messages are shownvia standard notification stack and inline field validation without ZZXPH0ZZ/ZZXPH1ZZ.

## User scripts and check *(required)*

### User story 1 - Find dialogues for export (Priority: P1)

The user opens the export page, specifies filters by chat template, status, activity/end period and session text or identifier to obtain only relevant dialogs.

**Why is this a priority?**: Without reliable selection, export is either too noisy or forces the user to open sessions one at a time.

**Independent verification**: prepare sessions of different templates/status/date/text values for one owner and another user,open the export page, apply each filter separately and in combination, check the preservation of the query state and the ownerisolation.

**Acceptance scenarios**:

1. **Dano.** The user has sessions in multiple chat templates, ** when** he selects a specific template, ** then** the list shows only sessions of that template.
2. **Dano.** Sessions have different statuses and UTC timestamps, ** when** the user selects status and UTC period filters, **then** the list is limited to sessions corresponding to the selected conditions.
3. **Dano.** The user enters part of the session label/id or transcript message text, ** when** the filter is applied, **then** the list shows matching sessions of the current owner and does not disclose other people's data.
4. **Dano.** filters do not find data, ** when** the list is updated, ** then** Portal shows the empty state for the filter result and the action of cleaning the filters.

---

### User Story 2 - Download the filtered set in the desired format (Priority: P1)

The user selects the JSON, CSV, XLSX or PDF format, launches the export and receives a file that can be opened outside the Portal for analysis, transfer to the client or import into working tools.

**Why is this a priority?**: This is the core value of the FB-036 and BRD US-019.

**Independent verification**: Export in all four formats for the same set of sessions andCheck that the file contains a consistent set of fields, correct column/section names, normalized table layout forCSV/XLSX, escaped values and readable timestamps.

**Acceptance scenarios**:

1. **Dano.** The user selected a non-empty set of sessions and selected JSON, ** when** he launches export, ** then** Portal returns a download file with machine-readable session records.
2. **Dano.** The user has selected CSV or XLSX, ** when** export is completed, **then** the result opens asnormalized tables `Sessions`, `Messages`, `CollectedData`, `Attachments` without damaging values, formula-injection andincorrect coding.
3. **Dano.** The user has selected a PDF, ** when** export is complete, ** then** the file contains a readable report on the selected dialogs without overlaying text and without raw technical stack traces.
4. **Dano.** The result of the current filters is empty or exceeds 100 sessions, ** when ** the user launches export, ** then ** Portal does not generate an empty / dangerously large file and shows an understandable message.

---

### User history 3 - Observe tariff rights and privacy (Priority: P1)

The system allows export only to users who have access to the Webhoek/Export tariff and never includes sessions of another owner.

**Why is this a priority?**: Export contains potentially sensitive transcript and business data, so owner scope and entitlement are mandatory MVP terms.

**Independent verification**: Basic/Gold allowed state, Free disabled state, direct URL/form tampering and cross-owner session attempts.

**Acceptance scenarios**:

1. **Dano.** a user on a Basic or Gold plan, ** when** he opens an export page, ** then** he can filter his sessions and start export.
2. **Dano.** user on Free plan, ** when** he opens export page, ** then** Portal shows understandable disabled/upgrade state and does not allow downloading the file.
3. **Dano.** The user tries to export another owner’s session through query/form tampering, ** when** the request is processed, **then** the other person’s session does not fall into the result and is not disclosed in error.

---

### User Story 4 - Understand Errors and Limitations of Export (Priority: P2)

The user receives messages that inline/notification understands when there is an incorrect period, an unsupported format, no data or a temporary file generation error.

**Why is this a priority?**: Export can handle a large and sensitive dataset; errors must be safe and fixable.

**Independent verification**: Send invalid date range, unsupported format, empty result, entitlement disabled and simulated generation failure, check user-facing errors and Serilog diagnostics.

**Acceptance scenarios**:

1. **Dano.** The start date is later than the end date, ** when the user applies the filter or launches the export, ** then ** Portal shows the inline validation error and saves the entered values.
2. **Dano.** The format is manually changed to unsupported, ** when** the request is processed, **then** Portal rejects the request without file generation.
3. **Dano.** Export generation fails ** when ** the error is processed ** then ** the user sees the secure message and the operation receives a Serilog diagnostic context without transcript body or full PII dump.

### Border cases

- A user without sessions sees an empty state and does not receive a broken download.
- Filters give an empty result and offer to clean the filters.
- Date range applies to selected `Period type`; `From`/`To` are UTC calendar dates and `To` includes the whole selected UTC day.
- The session may not have completed timestamp, transcript messages, collected business JSON, summary or attachments.
- Transcript contains long messages, line transfers, quotation marks, CSV separators, Unicode symbols or formula-like values.
- Collected business JSON can be an empty object, nested object, array, numeric/boolean values or invalid historical payload; export must maintain a secure representation.
- The result must remain the owner-scoped, the collected business JSON does not participate in the search, and the query must take into account a maximum of 100 sessions per export.
- PDF should be readable for long messages and not overlay text.
- A downloadable filename must not contain raw user input, secrets, or dangerous characters.
- Repeated submit export action must not create stateful duplicates unless history/jobs is included in scope.
- Free plan or missing export entitlement must not disclose session content through direct export endpoint.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST add a separate authorized Portal page for dialog export.
- **FR-002**: The system MUST add a top-level item on the left `Dialog Export` menu next to `Sessions` for the export page.
- **FR-003**: Export page MUST show GET filters for at least chat template, session status, `Period type` (`Last activity` or`Completed`), ZZXPH3ZZ/label/id UTC calendar date range and search across session label/id plus transcript message text.
- **FR-003b**: ZZXPH0ZZ/ZZXPH1ZZ filters MUST be interpreted as UTC calendar dates; `To` includes the whole selected UTC day.
- **FR-003a**: Search MUST NOT be searched by collected business JSON in MVP; collected data is included in exports but not used for the text filter.
- **FR-004**: Filters MUST be stored in the query string and restored after refresh/back navigation.
- **FR-005**: The system MUST show preview/list found sessions before export, including session label, chat template,status, started/last activity/completed timestamps, message count, collected data indicator and attachment count.
- **FR-006**: The system MUST support export formats JSON, CSV, XLSX and PDF for the confirmed full dialog export dataset.
- **FR-007**: The user must be able to download the export file for all sessions matching the current filters.
- **FR-008: The system MUST validate date range, format, entitlement, non-empty result set and maximum 100 sessions per export before generating a file.
- **FR-009**: CSV/XLSX exports MUST escape delimiters, quotes, newlines, Unicode and formula-like cell values so that exported values do not become executable spreadsheet formulas.
- **FR-010**: The system MUST include in the export dataset session metadata, collected business JSON, full transcript, summary and attachment metadata; raw attachment file content is not included in FB-036.
- **FR-011**: JSON export MUST be machine-readable and include stable field names, timestamps in an unambiguous UTC representation and a format version.
- **FR-012**: CSV/XLSX exports MUST be tabularly readable as normalized tables `Sessions`, `Messages`, `CollectedData`,`Attachments`; CSV returns a package of separate CSV files and XLSX uses separate sheets with stable names.
- FR-013: PDF export MUST be a human-readable report for filtered dialogs and avoid raw technical diagnostics.
- **FR-014**: Export page MUST NOT add controls to `Chat Templates` `Events` tab and MUST NOT mix export with email/webhook delivery settings.
- **FR-015**: Saved export history, async job queue, scheduled recurring exports and external CRM upload are NOT included in FB-036 unless owner explicitly expands scope before planning.

### Authorization and security

- **AUTH-001**: Only authenticated Portal users can access the export page via ASP.NET Core Identity.
- **AUTH-002**: Export queries and downloads MUST filter data by current Identity user ownership of chat templates/sessions.
- **AUTH-003: All export-generating POST/state-changing-like requests must pass antiforgery validation and server-side validation, even though underlying data is read-only.
- **AUTH-004**: Export entitlement MUST use the new DB-backed plan capability `DialogExport`: Free disabled, Basic enabled, Gold enabled according to BRD MVP tariff table.
- **AUTH-005**: Export files may contain customer transcript and collected business data; UI, logs and filenames must not expose secrets, raw session token hashes, provider secrets, passwords or unnecessary PII outside the downloaded file requested by the owner.
- **AUTH-006**: Direct export endpoint tampering with session ids, owner ids, page size, format or filters must not expose sessions from another owner.
- **AUTH-007**: Operations with Identity users/roles are not changed; Identity APIs are used only to resolve current user and plan/ownership context.

### Data and models

- **Substances**: existing `ChatSession`, `ChatMessage`, `ChatSessionStructuredDataState`, `ChatSessionSummary`, `ChatSessionAttachment` metadata, `ChatTemplate`, `ChatLink`, plan capability/assignment entities.
- **Changes to ApplicationDbContext/EF Core models**: no persistent export job model is expected for MVP direct download; runtime query/export view models and service contracts may be added. If planning introduces persisted export history, it must be explicitly added back to this spec before implementation.
- **Source of business data**: common MS SQL base via EF Core runtime access in `Portal`; `ChatWebApp` does not receive a new export UI.
- **Business settings/tariffs/limits**: export entitlement uses the new `DialogExport` plan capability; maximum 100 sessions per export and any business-managed format availability must be stored in MS SQL through existing settings/plan capability/system limit tables, not YAML/JSON/static configuration.
- **File configuration**: new external connections/secrets are not expected; if implementation adds storage/provider integration for export files, `.env.example` updates with safe placeholders require separate planning.

### Database and Database Project

- **Affected Database Project Objects**: existing `ChatSessions`, `ChatMessages`, `ChatSessionStructuredDataStates`, `ChatSessionSummaries`, `ChatSessionAttachments`, `ChatTemplates`, `ChatLinks`, `PlanCapabilities`, `UserPlanAssignments` and `Database/dbo/PostDeployment/SeedSettings.sql` for `DialogExport`; no new export tables expected for direct-download MVP.
- **Expected schema diff**: no new session/export data tables; additive seed/update for new `DialogExport` plan capability with Free disabled, Basic enabled and Gold enabled.
- **Transfer/backfill/cleanup of data**: not required for direct-download export; historical sessions should export from existing records as-is.
- **Risks of deleting/changing existing data**: destructive schema changes are not allowed. Main risks are incorrect owner filtering, accidental inclusion of raw token hashes/secrets and overly expensive text search/export queries.
- **Remote target database for sync**: development/test MS SQL target used by current Portal/compose environment; production sync is outside current task and requires separate owner confirmation/backup.
- **Checking plan after schema sync**: verify additive-only diff for `DialogExport`, plan capability values for Free/Basic/Gold, absence of EF migrations, and smoke select/export for owned sessions after sync.

## Observations and errors

- **Logated events**: export page opened, filters applied, export requested, export succeeded, export rejected by entitlement, export rejected by validation or maximum 100 sessions limit, empty result, unsupported format, forbidden/tampered owner access, generation failure.
- **User errors**: inline validation for filters/date/format; notification stack for entitlement, empty result, rejected export and generation failure; no stack traces or raw technical errors in UI.
- **Developer/operational errors**: Serilog logs exception type/category, current user id, selected format, filter summary, result count, correlation/request id and failure category; logs must not contain transcript body, collected business JSON values, session token hashes, attachment content or secrets.

## Success criteria * (required)*

### Measurable results

- **SC-001**: Basic/Gold user can reach export page from authorized Portal shell in 2 clicks or fewer.
- **SC-002**: User can filter sessions by template, status, period and session text/id signal and see matching results within one page refresh/action.
- **SC-003**: 100% exported sessions in owner-isolation tests belong to the current user.
- **SC-004**: The same confirmed dataset can be downloaded in JSON, CSV, XLSX and PDF for a representative set of at least 3 sessions with transcript and collected business data.
- **SC-004a**: Export requests for more than 100 matching sessions are rejected before file generation with a clear user-facing message.
- **SC-005**: CSV/XLSX exports open in common spreadsheet tools as normalized `Sessions`, `Messages`, `CollectedData`, `Attachments` tables without broken rows, mojibake or executable formula cells from user-entered transcript/data.
- **SC-006**: Free plan export attempts are blocked by `DialogExport` before file generation and show a clear disabled/upgrade state; Basic/Gold users pass entitlement checks.
- **SC-007**: Desktop and mobile UI checks for empty, filtered, validation error, entitlement disabled and export-ready states show no overlapping controls/text and no horizontal overflow in the main workflow.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: add/update `Portal.Tests` with filter `FB036` for owner-scoped export queries, template/status/activity/completion UTC date filters, search filters where search matches session label/id and transcript message text but not collected business JSON, invalid date/format validation, `DialogExport` entitlement Free vs Basic/Gold, maximum 100 sessions per export, current-filter result export model, JSON/CSV/XLSX/PDF generation contracts, normalized CSV/XLSX table names, CSV/XLSX formula escaping, stable filenames and no EF migrations.
- **UI checks**: add `Portal.UiTests/FB-036-dialog-export.cs`; cover sidebar navigation to `Dialog Export`, filter form, empty result, validation error, entitlement disabled state, export action for at least one downloadable format or safe test seam for downloads, current-filter result export behavior, desktop/mobile layout and no overlap. Tests must launch browser only through `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB036`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: unless implementation adds external storage/provider integration for generated exports; if added, update relevant `.env.example` files with canonical safe placeholders and no real secrets.
- **Database checks**: add schema/seed text tests for `DialogExport`, run schema compare/sync plan against development/test MS SQL, verify additive-only diff and Free/Basic/Gold entitlement behavior, and confirm no EF migrations.

## Assumptions

- FB-010 Sessions dashboard, FB-011 operator transcript data, FB-009 attachment metadata and FB-027 simple business JSON are available as source data for export.
- Export is a direct owner-initiated download in MVP; saved history, async jobs and recurring exports are out of scope unless owner expands FB-036 before planning.
- Raw attachment binaries are not included in export; attachment metadata is included in the confirmed export dataset.
- Text/session identifier search targets session label/id and transcript message text; collected business JSON is export data, not search input.
- Export page uses existing Portal visual language and does not introduce a new frontend build pipeline.
