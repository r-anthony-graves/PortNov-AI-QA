# Data Model: FB-048 Typed appointment draft

## Entity: ChatSessionAppointmentDraft

Internal runtime state for one calendar-enabled chat session. One row per `ChatSession`.

### Fields

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `Id` | `uniqueidentifier` | yes | Primary key. |
| `ChatSessionId` | `uniqueidentifier` | yes | Unique FK to `dbo.ChatSessions`; cascade cleanup with session. |
| `Status` | `nvarchar(40)` / enum | yes | `Collecting`, `ReadyForValidation`, `AwaitingConfirmation`, `Booked`, `Blocked`, `Failed`. |
| `Service` | `nvarchar(160)` | no | Requested appointment service/reason. |
| `LocalDate` | `date` | no | Calendar-local appointment date. |
| `LocalStartTime` | `time(0)` | no | Calendar-local appointment start time. |
| `ContactPhone` | `nvarchar(64)` | no | PII; never log raw value. |
| `ClientName` | `nvarchar(160)` | no | PII; never log raw value. |
| `Email` | `nvarchar(254)` | no | PII; validate basic email shape when present; never log raw value. |
| `Notes` | `nvarchar(max)` | no | Short appointment notes or JSON array serialized text; used for event notes summary, not logs. |
| `ExtraFieldsJson` | `nvarchar(max)` | no | JSON object for active supported fields beyond the built-in typed columns; no raw transcript snippets. |
| `MissingFieldsJson` | `nvarchar(max)` | no | JSON array of active supported missing fields. |
| `FieldProvenanceJson` | `nvarchar(max)` | no | JSON object keyed by field with source, client message id, AI run id and updated timestamp; no raw transcript snippets. |
| `LastClientMessageId` | `uniqueidentifier` | no | Last client message that changed or validated draft. |
| `UpdatedByAiRunId` | `uniqueidentifier` | no | LLM extraction run that produced the accepted update, if any. |
| `BookedEventId` | `uniqueidentifier` | no | Optional link to created `CalendarEvent` when status is `Booked`. |
| `GeneratedUtc` | `datetime2(7)` | no | Last successful LLM extraction time. |
| `FailedUtc` | `datetime2(7)` | no | Last failed extraction/schema validation time. |
| `ErrorCode` | `nvarchar(120)` | no | Safe machine-readable failure code. |
| `ErrorMessageSafe` | `nvarchar(500)` | no | User/developer-safe failure text without PII. |
| `CreatedUtc` | `datetime2(7)` | yes | Default `sysutcdatetime()`. |
| `UpdatedUtc` | `datetime2(7)` | yes | Updated on each accepted merge/status transition. |

### Relationships

- `ChatSessionAppointmentDraft.ChatSessionId` -> `ChatSessions.Id`, one-to-one, unique.
- `ChatSessionAppointmentDraft.LastClientMessageId` references a `ChatMessages.Id` conceptually; FK optional to avoid deployment coupling if existing message cleanup path would be complicated.
- `ChatSessionAppointmentDraft.UpdatedByAiRunId` references a `ChatSessionAiRuns.Id` conceptually; FK optional.
- `ChatSessionAppointmentDraft.BookedEventId` may reference `CalendarEvents.Id` with `NO ACTION` or remain soft-linked by id; implementation should avoid circular cascade behavior.

### Validation Rules

- `Status` must be one of the six booking-aware values.
- `LocalDate` and `LocalStartTime` must either both be null or be validated together before status can become `ReadyForValidation`, `AwaitingConfirmation` or `Booked`.
- `Email`, when present, must satisfy a basic email shape; invalid values are rejected from the merge and keep previous valid value.
- `ContactPhone`, when present, is stored as supplied/normalized enough for matching; no custom identity/security logic.
- `MissingFieldsJson` must be a JSON array of active supported field names only. Initial built-ins are `service`, `date`, `time`, `phone`, `name`, `email`; `notes` is not active for required-field blocking by default.
- `ExtraFieldsJson` keys must be active supported field definitions whose `StorageKind` is `ExtraFieldsJson`; unsupported keys are rejected and do not overwrite the previous draft.
- `FieldProvenanceJson` must be valid JSON and must not include raw transcript text, phone, email, name or extra field values.
- `BookedEventId` should be set when status becomes `Booked`.

### State Transitions

```text
Collecting
  -> ReadyForValidation        when required supported fields are present
  -> Failed                    when extraction/schema validation fails

ReadyForValidation
  -> AwaitingConfirmation      when calendar requires confirmation and user has not confirmed
  -> Booked                    when deterministic booking succeeds
  -> Blocked                   when deterministic rules reject the draft
  -> Collecting                when a later correction removes required data
  -> Failed                    when extraction/schema validation fails

AwaitingConfirmation
  -> Booked                    after explicit confirmation and successful validation
  -> Blocked                   if slot/rules become invalid before confirmation
  -> Collecting                if client changes service/date/time/contact fields
  -> Failed                    when extraction/schema validation fails

Booked
  -> Collecting                only if implementation explicitly supports a new appointment request after existing booked event handling; otherwise remains terminal for the current session

Blocked
  -> Collecting                when client provides a correction or missing data
  -> ReadyForValidation        when correction makes the draft complete again

Failed
  -> Collecting                after a later valid extraction/merge
```

## Entity: AppointmentDraftFieldDefinition

Database-backed catalog for appointment intake fields that may be extracted, marked missing or used as required-field gates. Built-in rows are seeded by the Database project; future rows can extend intake without changing clean business JSON.

### Fields

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `Id` | `uniqueidentifier` | yes | Primary key. |
| `FieldKey` | `nvarchar(80)` | yes | Stable key such as `service`, `date`, `time`, `phone`, `name`, `email`; unique. |
| `DisplayName` | `nvarchar(160)` | yes | User-safe label for clarification prompts. |
| `ValueKind` | `nvarchar(40)` | yes | `Text`, `Date`, `Time`, `Phone`, `Email`, `Name`, `StringArray`. |
| `StorageKind` | `nvarchar(40)` | yes | `TypedColumn` for built-ins, `ExtraFieldsJson` for future fields. |
| `TypedDraftProperty` | `nvarchar(80)` | no | `Service`, `LocalDate`, `LocalStartTime`, `ContactPhone`, `ClientName` or `Email` for built-ins. |
| `IsBuiltIn` | `bit` | yes | True for initial built-in rows. |
| `IsActive` | `bit` | yes | Only active rows participate in required-field detection. |
| `SortOrder` | `int` | yes | Stable prompt/clarification order. |
| `CreatedUtc` | `datetime2(7)` | yes | Default `sysutcdatetime()`. |
| `UpdatedUtc` | `datetime2(7)` | yes | Updated on definition changes. |

### Seeded built-ins

| FieldKey | TypedDraftProperty | ValueKind |
|----------|--------------------|-----------|
| `service` | `Service` | `Text` |
| `date` | `LocalDate` | `Date` |
| `time` | `LocalStartTime` | `Time` |
| `phone` | `ContactPhone` | `Phone` |
| `name` | `ClientName` | `Name` |
| `email` | `Email` | `Email` |

`notes` is intentionally not seeded as a required-field candidate in FB-048; notes may still be collected into the typed draft as optional event-summary content.

### Validation Rules

- `FieldKey` must be lower-case, stable and unique.
- `TypedColumn` definitions must map to a known typed draft property.
- `ExtraFieldsJson` definitions must not reuse built-in keys.
- Inactive definitions are ignored by required-field parsing and missing-field validation.

## Existing Entity: ChatSession

Add navigation:

- `AppointmentDraft: ChatSessionAppointmentDraft?`

No changes to session identity, token, password gate, status or bot pause fields.

## Existing Entity: ChatSessionStructuredDataState

No schema changes. It remains the clean business JSON state for Portal Sessions, exports and notifications.

Rules:

- Appointment draft/provenance/status must not be stored in `BusinessDataJson`.
- Owner-defined `Extraction rules` still update business JSON.
- Calendar fallback appointment extraction should no longer be the coordinator source of truth.

## Existing Entity: CalendarEvent

No required schema changes. Existing AI event creation remains through `CalendarBookingService`.

Interaction:

- `CalendarEvent.ChatSessionId` still identifies AI-created booking for duplicate prevention.
- `ChatSessionAppointmentDraft.BookedEventId` may link to the created event for traceability.
- Existing unique active AI booking per calendar/session remains the final duplicate guard.

## DTOs / Service Models

### AppointmentDraftExtractionEnvelope

Validated JSON returned by LLM extraction service.

```json
{
  "draft": {
    "service": "Oil change",
    "localDate": "2026-07-03",
    "localStartTime": "13:00",
    "contactPhone": "555-123-4567",
    "clientName": "Avery Stone",
    "email": "avery@example.test",
    "notes": ["Customer prefers afternoon"],
    "extraFields": {}
  },
  "missingFields": ["phone"]
}
```

Rules:

- Unknown top-level fields fail schema validation.
- Unknown core draft fields fail schema validation.
- `extraFields` keys are accepted only when they match active supported field definitions with `StorageKind = ExtraFieldsJson`.
- Null values do not erase existing valid draft values unless latest user turn explicitly corrected/removed the field.
- Dates are ISO `yyyy-MM-dd`; times are `HH:mm` 24-hour local calendar time.

### AppointmentDraftUpdateResult

- `Succeeded`
- `Draft`
- `UpdatedFields`
- `RejectedFields`
- `ErrorCode`
- `ErrorMessageSafe`

### AppointmentRequiredFieldPolicy

Computed from the whole `ChatTemplate.SystemPrompt` and active `AppointmentDraftFieldDefinition` rows:

- `RequiredFields`: active supported fields only.
- `AllowedServices`: existing allowed service list from prompt constraints.
- Requirement wording must be explicit: required, mandatory, must provide, before scheduling.
- Incidental mentions do not make a field required.
- Built-in active fields are `service`, `date`, `time`, `phone`, `name`, `email`.
- `notes` is not a required-field candidate by default.

## Data Cleanup

Clarification allows full cleanup of calendars, calendar settings, calendar events, appointment state and related runtime/test records. Design constraints:

- No automatic destructive cleanup in remote sync without explicit owner/operator approval.
- Cleanup scripts, if needed, must be documented before execution.
- Unrelated users, transcripts, chat messages, tariffs, billing, quotas and non-calendar data must not be deleted.
