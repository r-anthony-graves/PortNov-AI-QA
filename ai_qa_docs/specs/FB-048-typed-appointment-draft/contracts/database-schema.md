# Contract: Database schema for appointment draft

## New table

`dbo.ChatSessionAppointmentDrafts`

### Required columns

| Column | SQL type | Null | Constraint / index |
|--------|----------|------|--------------------|
| `Id` | `UNIQUEIDENTIFIER` | no | PK |
| `ChatSessionId` | `UNIQUEIDENTIFIER` | no | unique index; FK to `dbo.ChatSessions(Id)` |
| `Status` | `NVARCHAR(40)` | no | CHECK in allowed values |
| `Service` | `NVARCHAR(160)` | yes | none |
| `LocalDate` | `DATE` | yes | composite diagnostics index with status/date/time if useful |
| `LocalStartTime` | `TIME(0)` | yes | composite diagnostics index with status/date/time if useful |
| `ContactPhone` | `NVARCHAR(64)` | yes | PII, no log exposure |
| `ClientName` | `NVARCHAR(160)` | yes | PII, no log exposure |
| `Email` | `NVARCHAR(254)` | yes | PII, no log exposure |
| `Notes` | `NVARCHAR(MAX)` | yes | event notes source |
| `ExtraFieldsJson` | `NVARCHAR(MAX)` | yes | JSON object for active extra field values |
| `MissingFieldsJson` | `NVARCHAR(MAX)` | yes | JSON array |
| `FieldProvenanceJson` | `NVARCHAR(MAX)` | yes | JSON object without raw transcript/PII values |
| `LastClientMessageId` | `UNIQUEIDENTIFIER` | yes | index optional |
| `UpdatedByAiRunId` | `UNIQUEIDENTIFIER` | yes | index optional |
| `BookedEventId` | `UNIQUEIDENTIFIER` | yes | optional FK/soft link to `CalendarEvents` |
| `GeneratedUtc` | `DATETIME2(7)` | yes | none |
| `FailedUtc` | `DATETIME2(7)` | yes | none |
| `ErrorCode` | `NVARCHAR(120)` | yes | none |
| `ErrorMessageSafe` | `NVARCHAR(500)` | yes | none |
| `CreatedUtc` | `DATETIME2(7)` | no | default `sysutcdatetime()` |
| `UpdatedUtc` | `DATETIME2(7)` | no | default `sysutcdatetime()`; index with `Status` |

### Status constraint

Allowed values:

- `Collecting`
- `ReadyForValidation`
- `AwaitingConfirmation`
- `Booked`
- `Blocked`
- `Failed`

### Required indexes

- `UX_ChatSessionAppointmentDrafts_Session` unique on `ChatSessionId`.
- `IX_ChatSessionAppointmentDrafts_StatusUpdated` on `Status`, `UpdatedUtc DESC`.
- `IX_ChatSessionAppointmentDrafts_LastClientMessage` filtered/indexed for diagnostics if `LastClientMessageId` is not null.

### Referential behavior

- `ChatSessionId` uses cascade delete aligned with session cleanup.
- `BookedEventId` should avoid cascade cycles; use `NO ACTION` if modeled as FK or soft-link by GUID only.

## New table

`dbo.AppointmentDraftFieldDefinitions`

### Required columns

| Column | SQL type | Null | Constraint / index |
|--------|----------|------|--------------------|
| `Id` | `UNIQUEIDENTIFIER` | no | PK |
| `FieldKey` | `NVARCHAR(80)` | no | unique index; lower-case stable key |
| `DisplayName` | `NVARCHAR(160)` | no | user-safe label |
| `ValueKind` | `NVARCHAR(40)` | no | CHECK in allowed values |
| `StorageKind` | `NVARCHAR(40)` | no | `TypedColumn` or `ExtraFieldsJson` |
| `TypedDraftProperty` | `NVARCHAR(80)` | yes | required for `TypedColumn` built-ins |
| `IsBuiltIn` | `BIT` | no | default `0` |
| `IsActive` | `BIT` | no | default `1`; index with `FieldKey` |
| `SortOrder` | `INT` | no | default `0` |
| `CreatedUtc` | `DATETIME2(7)` | no | default `sysutcdatetime()` |
| `UpdatedUtc` | `DATETIME2(7)` | no | default `sysutcdatetime()` |

### Built-in seed rows

Seed active built-ins for `service`, `date`, `time`, `phone`, `name` and `email`. Do not seed `notes` as a required-field candidate in FB-048.

## Database project updates

- Add `Database/dbo/Tables/ChatSessionAppointmentDrafts.sql`.
- Add `Database/dbo/Tables/AppointmentDraftFieldDefinitions.sql`.
- Add both table files to `Database/Database.sqlproj`.
- Do not add EF migrations.
- Keep schema changes additive except owner-approved cleanup scripts.

## Optional cleanup

Owner clarification allows full cleanup of:

- `Calendars`
- `CalendarExcludedDates`
- `CalendarEvents`
- `ChatTemplateCalendarSettings`
- appointment runtime/draft state
- related runtime/test records

Execution constraints:

- Cleanup must be explicit and documented before remote execution.
- Do not wire destructive cleanup into automatic pre-deploy unless owner/operator explicitly approves that deployment behavior.
- Record backup/rollback note in quickstart or release notes before sync.
- Never delete unrelated users, chat transcripts/messages, tariffs, billing, quotas or non-calendar settings.

## Post-sync smoke checks

1. Insert or create a test chat session.
2. Create/update a `ChatSessionAppointmentDrafts` row.
3. Verify unique `ChatSessionId` constraint.
4. Verify invalid `Status` is rejected.
5. Verify built-in active field definitions exist and `notes` is not an active required-field candidate by default.
6. Verify clean `ChatSessionStructuredDataStates.BusinessDataJson` remains separate.
7. Verify coordinator can create `CalendarEvent`, set draft `Status = Booked` and persist `BookedEventId` when configured.
