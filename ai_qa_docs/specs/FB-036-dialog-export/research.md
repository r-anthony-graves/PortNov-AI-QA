# Research: Export of dialogues

## Decision: Direct owner-initiated export without persisting export jobs

**Rationale**: The specification limits export to the current filter result and a maximum of 100 sessions. It allows it.generate files synchronously in Portal request flow without a separate queue, background worker, export jobs table, orDownload history. This approach is consistent with the MVP and the constitution: fewer distributed components, less persistent.State, simple owner-scope validation.

**Alternatives considered**:
- Persisted export jobs/history: useful for large uploads, but goes beyond the scope of FB-036 and requires new tables, cleanup policy, status jobs and UI history.
- Background queue: Excessive for 100 sessions and direct download MVP.

## Decision: Separate `DialogExport` service/controller over existing chat-session models

**Rationale**: Export is a separate page and a separate navigation entry, so receives `DialogExportController`, `Portal/Views/DialogExport/Index.cshtml`and services under `Portal/Services/DialogExport`. At the same time, the data source remains existing: `ChatSession`, `ChatMessage`, `ChatSessionStructuredDataState`, `ChatSessionSummary`.`ChatSessionAttachment`, `ChatTemplate`, `ChatLink`. It avoids duplicating session dashboard and preserves owner-scope query logic closeto export specific filtering/formatting.

**Alternatives considered**:
- `ChatSessionsController`: route/page semantics mix dashboard and export workflow.
- Add export action to ZZXPH0ZZ/ZZXPH1ZZ: spec/backlog prohibited; export must not mix with email/webhook delivery.

## Decision: Search = session label/id + transcript message text, owner-scoped

**Rationale**: Clarify has recorded that it does not search for collected business JSON. Query should first scope by`OwnerUserId`, then apply template/status/date filters and search over session id/derived short label plus `ChatMessages.Body`. Search result stillexports the full dataset for matching sessions. Search must not log the raw search text when it may contain PII.

**Alternatives considered**:
- Search only by session id/label: simpler but does not satisfy backlog.
- Search collected JSON too: broader but adds expensive/ambiguous JSON text search and increases PII exposure in filter semantics.

## Decision: `DialogExport` capability and `DialogExport.MaxSessions` DB-backed limit

**Rationale**: Owner chose new `DialogExport` capability instead of reusing `WebhookExport`. Seed values: Free disabled, Basic enabled, Gold enabled. Maximum direct export size is 100 sessions and should be stored as a business-managed setting in MS SQL, preferably `SystemLimits` key `DialogExport.MaxSessions` with value `100` and unit `sessions`. This keeps entitlement and limits aligned with existing plan/capability/system-limit infrastructure.

**Alternatives considered**:
- Reuse `WebhookExport`: already seeded but couples two paid features that owner wants separated.
- Hardcode 100 in code: violates DB-backed business limit policy.
- RuntimeSettings instead of SystemLimits: possible, but existing numeric platform caps already use `SystemLimits`.

## Decision: JSON, CSV ZIP, XLSX workbook and PDF report writers are separate services

**Rationale**: The same normalized export DTO should feed all format writers. Separate writer services make format-specific escaping, packaging and tests smaller. JSON uses `System.Text.Json`; CSV package uses `ZipArchive` with one CSV per normalized table; XLSX uses `ClosedXML`; PDF uses `PDFsharp/MigraDoc`.

**Sources**:
- ClosedXML NuGet shows MIT license: [nuget.org/packages/ClosedXML](https://www.nuget.org/packages/ClosedXML/)
- PDFsharp official docs state PDFsharp/MigraDoc projects are MIT licensed: [docs.pdfsharp.net License FAQ](https://docs.pdfsharp.net/General/License/License-FAQ.html)

**Alternatives considered**:
- Manual XLSX OpenXML: avoids package but increases implementation risk and test burden.
- QuestPDF for PDF: strong API, but official licensing has commercial thresholds; PDFsharp/MigraDoc MIT is simpler for project uncertainty. Source checked: [QuestPDF license](https://www.questpdf.com/license/)
- One monolithic `ExportService`: simpler initially but harder to test CSV formula escaping, XLSX sheet layout and PDF wrapping independently.

## Decision: CSV/XLSX use normalized tables

**Rationale**: Full transcript, collected data and attachment metadata do not fit cleanly into one session row. Normalized tables keep spreadsheets readable and testable:

- `Sessions`
- `Messages`
- `CollectedData`
- `Attachments`

CSV returns a ZIP package with separate files named after these tables. XLSX returns one workbook with the same sheet names. Each child table includes `SessionId` and `SessionLabel` to preserve relationships.

**Alternatives considered**:
- One row per session with transcript in one escaped cell: poor readability, high risk of giant cells and line-break issues.
- One row per message with repeated session metadata: acceptable for transcript but awkward for collected data and attachments.

## Decision: Formula-safe text escaping for CSV/XLSX

**Rationale**: Transcript and collected values are user-entered or AI-generated and may begin with `=`, `+`, `-`, `@`, tab or carriage return. CSV/XLSX writers must neutralize formula-like cells before export while preserving readable text. Tests should cover delimiter, quote, newline, Unicode and formula-like inputs.

**Alternatives considered**:
- Only quote CSV values: insufficient for spreadsheet formula injection.
- Exclude transcript from CSV/XLSX: contradicts confirmed dataset.

## Decision: UTC calendar dates for `From`/`To`

**Rationale**: Existing session timestamps are UTC and clarify selected UTC date filters. `From` is inclusive at `00:00:00` UTC; `To` includes the whole selected UTC day by using an exclusive next-day boundary. `Period type` selects `LastActivityUtc` or `CompletedUtc`; sessions with null `CompletedUtc` do not match completed-period filters.

**Alternatives considered**:
- Browser local date conversion: more user-friendly later, but requires timezone UI/logic not in spec.
- Server local time: ambiguous across deployments and test environments.

## Decision: Safe logging and filenames

**Rationale**: Export files can contain PII. Logs should include user id, selected format, sanitized filter summary, result count, failure category and correlation/request id, but not transcript body, collected JSON values, raw search text or attachment contents. File names should use a fixed prefix, UTC timestamp and format, e.g. `dialog-export-20260518T120000Z.zip`, without raw user input.

**Alternatives considered**:
- Include filter text in logs/filename for debugging: too much PII risk.
- Use browser-provided names: unstable and may include unsafe characters.
