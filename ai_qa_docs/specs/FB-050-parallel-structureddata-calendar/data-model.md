# Data Model: FB-050 Parallel StructuredData collection

FB-050 does not introduce new tables, columns, EF entities or Database project objects. This document captures existing data entities and invariants that the orchestration refactor must preserve.

## Existing entity: ChatSession

Purpose: session runtime aggregate for one ChatWebApp conversation.

Relevant fields:
- `Id`
- `OwnerUserId`
- `ChatTemplateId`
- `Status`
- `BotControlState`
- `SessionTokenHash`
- navigation `Messages`
- navigation `StructuredDataState`
- navigation `AppointmentDraft`

Invariants:
- Client message must be persisted before any extraction or coordinator work.
- If `BotControlState == Paused`, FB-050 must not mutate `StructuredDataState` or `AppointmentDraft` for the accepted turn.
- Active calendar behavior is resolved through existing `ChatTemplateCalendarSettings` and active `Calendar`.

## Existing entity: ChatMessage

Purpose: transcript message persisted for client, assistant, operator and system-generated replies.

Relevant fields:
- `Id`
- `ChatSessionId`
- `SenderRole`
- `SequenceNumber`
- `Body`
- `Status`
- `CreatedUtc`
- optional `AiRunId`

Invariants:
- Accepted client message is the trigger for both extraction projections when bot is active.
- Server-authored coordinator replies are persisted as assistant/system-generated messages through existing flow.
- Paused bot turns persist only the client message and return accepted/completed stream events without extraction or coordinator side effects.

## Existing entity: ChatSessionAppointmentDraft

Purpose: typed appointment projection used as the sole deterministic booking source.

Relevant fields:
- `ChatSessionId`
- `Status`
- typed fields such as `Service`, `LocalDate`, `LocalStartTime`, `ContactPhone`, `ClientName`, `Email`, `Notes`
- `MissingFieldsJson`
- `FieldProvenanceJson`
- `LastClientMessageId`
- `UpdatedByAiRunId`
- optional `BookedEventId`
- safe error fields

Invariants:
- Updated before calendar coordinator for active calendar turns.
- May diverge from `StructuredDataState.BusinessDataJson`.
- Is not copied into `StructuredDataState`.
- Used by coordinator for service/date/time/contact/confirmation/availability/duplicate decisions.
- Not updated while bot is paused.

State flow:
1. `AppointmentDraftService.UpdateAsync` creates/updates draft for active calendar assignment.
2. Draft may become `Collecting`, `ReadyForValidation` or `Failed`.
3. Coordinator may then move draft to `Collecting`, `ReadyForValidation`, `AwaitingConfirmation`, `Booked` or `Blocked` based on deterministic calendar validation.

## Existing entity: ChatSessionStructuredDataState

Purpose: clean business JSON projection shown in Portal `Collected fields` and used by export/webhook visibility.

Relevant fields:
- `ChatSessionId`
- `Status`
- `BusinessDataJson`
- `MissingFieldsJson`
- `IsComplete`
- `LastClientMessageId`
- `GeneratedUtc`
- `FailedUtc`
- safe error fields

Invariants:
- Updated from owner `### Extraction rules ###` only.
- Does not affect calendar booking readiness or coordinator decisions.
- `IsComplete` is ignored by booking.
- May diverge from `AppointmentDraft`.
- Successful update must trigger existing `collectedFieldsChanged` notification when coordinator later bypasses normal provider response.
- Not updated while bot is paused.

## Existing entity: ChatTemplateCalendarSetting and Calendar

Purpose: determine whether a chat template is calendar-enabled and which deterministic calendar rules apply.

Relevant fields:
- `ChatTemplateCalendarSetting.ChatTemplateId`
- `ChatTemplateCalendarSetting.OwnerUserId`
- `ChatTemplateCalendarSetting.CalendarId`
- `Calendar.Status`
- calendar availability/confirmation/rule fields from FB-047

Invariants:
- Active calendar assignment enables appointment draft flow.
- Missing/inactive/archived calendar prevents booking and draft handling according to existing calendar rules.
- No-calendar templates continue ordinary structured collection only.

## Existing entity: ChatSessionDebugLogEntry

Purpose: FB-049 persisted debug snapshot for debug-authorized owners.

Invariants:
- FB-050 does not add debug schema.
- Existing debug capture may record structured extraction, draft extraction and coordinator decisions when enabled.
- Structured extraction failures should remain diagnosable through existing Serilog and debug entries.

## No Schema Changes

- `Database` project: unchanged.
- EF Core model mapping: unchanged.
- Backfill/cleanup: none.
- Remote schema sync: not required.
