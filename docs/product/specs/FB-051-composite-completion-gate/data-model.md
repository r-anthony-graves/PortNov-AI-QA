# Data Model: FB-051 Composite completion gate

FB-051 introduces no new tables, EF entities or Database project objects. It defines how existing runtime state participates in final chat completion.

## Existing Entities

### ChatSession

- `Status`: remains `Active`, `Blocked`, `CompletedPlaceholder`, or `AbandonedPlaceholder`.
- `AiState`: final completion uses `Completed`.
- `CompletedUtc`: set when composite gate completes the session.
- `CompletionReason`: set to one of the FB-051 completion reason categories.
- Relationships used by gate: `ChatTemplate`, `StructuredDataState`, `AppointmentDraft`.

### ChatTemplate

- `SystemPrompt`: source for explicit `### Extraction rules ###` detection.
- `CompletionMessage`: optional message persisted after final completion if quota allows.

### ChatSessionStructuredDataState

- `Status`: `Completed` is required for structured success.
- `IsComplete`: must be `true` for structured success.
- `BusinessDataJson`: not used to decide appointment booking or flow enablement.

### ChatTemplateCalendarSetting and Calendar

- Active owner/template calendar assignment enables appointment flow.
- Assignment with null, missing, archived or inactive calendar does not count as enabled appointment flow.

### ChatSessionAppointmentDraft

- `Status == Booked` is the only appointment success signal for completion.
- `Collecting`, `ReadyForValidation`, `AwaitingConfirmation`, `Blocked`, `Failed` are incomplete states.
- `BookedEventId` may be present for diagnostics but is not the primary completion signal.

### CalendarEvent

- Existing active AI-created event may cause coordinator duplicate handling.
- Duplicate booking is completion success only if draft status becomes `Booked`.

## Derived Flow State

| Flow | Enabled when | Successful when | Incomplete when |
|------|--------------|-----------------|-----------------|
| Structured data | Valid explicit non-empty `### Extraction rules ###` | `StructuredDataState.Status == Completed` and `IsComplete == true` | state missing, pending, failed, completed with `IsComplete == false` |
| Appointment | Active calendar assignment for session owner/template | `AppointmentDraft.Status == Booked` | draft missing or status `Collecting`, `ReadyForValidation`, `AwaitingConfirmation`, `Blocked`, `Failed` |

## Completion Matrix

| Structured enabled | Appointment enabled | Structured success | Appointment success | Complete? | Reason |
|--------------------|---------------------|--------------------|---------------------|-----------|--------|
| false | false | N/A | N/A | No | none |
| true | false | true | N/A | Yes | structured-only |
| true | false | false | N/A | No | waiting for structured |
| false | true | N/A | true | Yes | appointment-only |
| false | true | N/A | false | No | waiting for appointment |
| true | true | true | true | Yes | combined |
| true | true | true | false | No | waiting for appointment |
| true | true | false | true | No | waiting for structured |
| true | true | false | false | No | waiting for both |

## Completion Reason Categories

Implementation should use stable string constants fitting `ChatSessions.CompletionReason`:

- `SimpleStructuredDataComplete` or backward-compatible equivalent for structured-only completion.
- `AppointmentBookedComplete` for appointment-only completion.
- `StructuredDataAndAppointmentComplete` for combined completion.

If the existing structured-only constant remains named `SimpleStructuredDataComplete`, tests should assert backward compatibility for older analytics/export assumptions.

## State Transitions

### Structured-only

1. Session is active.
2. Structured flow enabled by prompt marker.
3. Structured state becomes `Completed` and `IsComplete = true`.
4. Composite gate sets session completed state and structured-only reason.

### Appointment-only

1. Session is active.
2. Appointment flow enabled by active calendar assignment.
3. Coordinator creates or recognizes an active event for this session.
4. Draft status is `Booked`.
5. Composite gate sets session completed state and appointment-only reason.

### Mixed

1. Session is active.
2. Both flows are enabled.
3. Each turn may update structured state, appointment draft, or both.
4. Composite gate keeps session active until both success signals are true.
5. When both signals are true, gate sets session completed state and combined reason.

## Data and Schema Impact

- No `Database/Database.sqlproj` changes expected.
- No `Database/dbo/Tables/*` changes expected.
- No EF migrations.
- No backfill or cleanup.
- Existing sessions may complete under old rules; FB-051 applies to runtime decisions after implementation and does not require historical recomputation.
