# Contract: Appointment draft runtime

FB-048 does not add public HTTP endpoints. This contract describes internal service and orchestration behavior that tests must verify.

## Orchestration Sequence

1. ChatWebApp accepts and persists a client message through the existing `ChatOrchestrationService` path.
2. If the session has an active calendar assignment, `AppointmentDraftService.UpdateAsync(...)` runs LLM-assisted extraction against:
   - full transcript,
   - latest client message,
   - previous typed draft,
   - parsed `Dialog instructions`,
   - parsed `Extraction rules`,
   - Database-backed active supported field catalog,
   - prompt-derived required field policy.
3. The extraction response is schema validated and merged into `ChatSessionAppointmentDraft`.
4. If bot is paused, no server-authored booking reply or event creation occurs; draft update may be persisted for owner visibility/future continuation.
5. If bot is active, `CalendarAppointmentCoordinator` reads the typed draft and validates:
   - required supported fields,
   - allowed service,
   - booking horizon,
   - allowed weekdays,
   - excluded dates,
   - working hours,
   - capacity,
   - duplicate booking,
   - confirmation-before-add.
6. If coordinator returns `ShouldBypassProvider`, ChatWebApp streams existing server-authored reply events.
7. If coordinator does not handle the turn, provider chat continues with prompt guidance that LLM must not claim availability or booking unless server supplied that result.

## Service Interfaces

### `IAppointmentDraftService`

```csharp
Task<AppointmentDraftUpdateResult> UpdateAsync(
    ChatSession session,
    ChatMessage clientMessage,
    DateTime nowUtc,
    CancellationToken cancellationToken = default);
```

Contract:

- Creates a draft row if none exists.
- Calls LiteLLM-compatible extraction only for calendar-enabled sessions.
- Loads active `AppointmentDraftFieldDefinition` rows before prompt construction and schema validation.
- Validates response JSON before merge.
- Preserves previous valid values when extraction is null/ambiguous.
- Updates status to `Collecting`, `ReadyForValidation` or `Failed` based on merge/schema result.
- Logs safe reason codes only.

### `ICalendarAppointmentCoordinator`

Existing signature can remain:

```csharp
Task<AppointmentBookingResult> TryHandleAsync(
    ChatSession session,
    ChatMessage clientMessage,
    DateTime nowUtc,
    CancellationToken cancellationToken = default);
```

Contract changes:

- Reads `ChatSession.AppointmentDraft` or loads it by `ChatSessionId`.
- Does not derive appointment fields by generic scan of `BusinessDataJson`.
- Updates draft status to `ReadyForValidation`, `AwaitingConfirmation`, `Booked`, `Blocked` or `Failed` according to deterministic result.
- Creates `CalendarEvent` only via `CalendarBookingService.CreateAiEventAsync`.

## LLM Extraction Prompt Contract

The extraction prompt must instruct the provider to return JSON only:

```json
{
  "draft": {
    "service": null,
    "localDate": null,
    "localStartTime": null,
    "contactPhone": null,
    "clientName": null,
    "email": null,
    "notes": [],
    "extraFields": {}
  },
  "missingFields": []
}
```

Rules:

- `localDate` uses `yyyy-MM-dd` when resolved.
- `localStartTime` uses `HH:mm` calendar-local time.
- `notes` is a bounded array of short strings or an empty array.
- `extraFields` is a JSON object keyed only by active supported field definitions whose storage is `ExtraFieldsJson`.
- `missingFields` may include only active supported field keys; initial built-ins are `service`, `date`, `time`, `phone`, `name`, `email`, and `notes` is not included by default.
- Provider must not include availability, booking status, diagnostics, confidence, hidden chain-of-thought or coordinator decisions.
- Provider must use transcript context for short replies.
- Provider must not invent missing fields.

## Merge Contract

- Latest explicit correction wins for the corrected field.
- Suggested slot selection updates only `localDate` and `localStartTime`.
- Null from extraction does not erase non-null draft fields.
- Invalid email/date/time/unknown core fields or unsupported `extraFields` keys are rejected and previous valid values remain.
- Provenance records source and IDs, not raw PII values.

## Coordinator Response Contract

| Condition | Draft status | Event created | Provider bypass |
|-----------|--------------|---------------|-----------------|
| Missing required service/date/time/contact/active extra field | `Collecting` | No | Depends on server-authored clarification; yes if user-safe message exists |
| Unsupported service | `Blocked` | No | Yes |
| Calendar invalid/archived | `Blocked` | No | Yes |
| Slot outside horizon | `Blocked` | No | Yes |
| Slot unavailable/capacity exceeded | `Blocked` | No | Yes |
| Confirmation required, not confirmed | `AwaitingConfirmation` | No | Yes |
| Valid and confirmed/not requiring confirmation | `Booked` | Yes | Yes |
| Extraction/schema failure | `Failed` | No | No unless safe deterministic message is available |

## Clean Business JSON Contract

- Owner-defined simple extraction continues to update `ChatSessionStructuredDataState`.
- Calendar appointment draft fields and provenance must not appear in Portal collected fields, export payloads or event notification collected data unless the owner separately asked for those fields in clean extraction rules.
- Database-backed appointment intake field definitions affect only appointment draft extraction/validation and do not create clean business JSON fields by themselves.
