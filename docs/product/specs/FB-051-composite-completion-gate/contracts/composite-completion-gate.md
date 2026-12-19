# Contract: FB-051 Composite completion gate

This is an internal runtime contract. No public HTTP endpoint, route, request DTO or database schema contract changes are introduced.

## Gate Input

The gate evaluates a `ChatSession` plus enough related state to avoid hidden queries where possible:

- `ChatSession.ChatTemplate.SystemPrompt`
- `ChatSession.StructuredDataState`
- `ChatSession.AppointmentDraft`
- active calendar assignment status for `ChatSession.ChatTemplateId` and `OwnerUserId`
- current UTC timestamp for state transition

If related state is not loaded, implementation may explicitly query it in the service. Querying must remain bounded to the current session/template/owner.

## Gate Output

The gate should return a value equivalent to:

```text
CompositeCompletionDecision
- CanComplete: bool
- IsAlreadyCompleted: bool
- StructuredFlowEnabled: bool
- StructuredFlowComplete: bool
- AppointmentFlowEnabled: bool
- AppointmentFlowComplete: bool
- CompletionReason: string?
- BlockedReason: string?
```

`CompletionReason` is populated only when `CanComplete == true`.

## Flow Enablement

### Structured Flow

Enabled only when system prompt contains a valid, explicit, non-empty `### Extraction rules ###` section.

Not enabled when:

- marker is absent;
- marker is empty/whitespace;
- marker parsing falls back to the whole prompt because markers are duplicate or reordered.

### Appointment Flow

Enabled only when current owner/template has an active calendar assignment.

Not enabled when:

- no calendar assignment exists;
- assignment has no calendar;
- calendar is archived/inactive;
- an appointment draft exists but no active calendar assignment exists.

## Flow Completion

### Structured Flow Complete

```text
StructuredDataState.Status == Completed
and StructuredDataState.IsComplete == true
```

### Appointment Flow Complete

```text
AppointmentDraft.Status == Booked
```

`AppointmentBookingStatus.DuplicateBooking` is not checked directly by the gate. Coordinator must translate duplicate success to draft `Booked`.

## Session Transition

When `CanComplete == true` and session is not already completed:

1. Set `ChatSession.AiState = Completed`.
2. Set `ChatSession.Status = CompletedPlaceholder`.
3. Set `ChatSession.CompletedUtc`.
4. Set `ChatSession.CompletionReason`.
5. Set `ChatSession.UpdatedUtc`.

If session is already completed, the gate returns an idempotent no-op decision and does not change timestamps or reason.

## Call Sites

### Normal Provider Branch

After assistant message persistence and quota handling:

1. Apply composite gate.
2. If completed, persist configured completion message when quota allows.
3. Save changes.
4. Generate summary.
5. Dispatch `ChatCompleted`.
6. Return stream `Completed` event with `IsSessionCompleted = true` and optional completion message text.

### Server-authored Calendar Branch

After server-authored assistant message persistence and quota handling:

1. Apply composite gate.
2. If completed, persist configured completion message when quota allows.
3. Save changes.
4. Generate summary.
5. Dispatch `ChatCompleted`.
6. Return server-authored stream `Completed` event with actual `IsSessionCompleted` value.

The server-authored branch must not hardcode `IsSessionCompleted = false`.

## Idempotency

The following must not duplicate completion side effects:

- retry of the same client message;
- repeated confirmation after booking;
- duplicate booking response for an already booked session;
- repeated call to the completion helper after session is already completed.

Expected behavior:

- no second completion message;
- no second summary generation request from the same completion path;
- no second `ChatCompleted` dispatch from the same completion path.

## Stream Event Contract

When completion happens:

- `ChatAiStreamEventTypes.Completed.IsSessionCompleted == true`;
- `SessionState` represents `Completed`;
- `Message` contains configured completion message body when one was persisted and quota allowed;
- `IsServerAuthored` remains true for server-authored calendar branch events.

When completion does not happen:

- `IsSessionCompleted == false`;
- existing recoverable messages remain visible;
- session remains open for additional client messages unless blocked by quota/link/session limits.

## Observability Contract

Log or debug entry should include:

- session id;
- template id;
- structured enabled/complete flags;
- appointment enabled/complete flags;
- structured state status and `IsComplete`;
- appointment draft status;
- completion reason or blocked reason.

Do not include raw transcript, full business JSON, names, phone numbers, email addresses, notes, secrets or provider credentials.

## Test Contract

Backend tests cover:

- no enabled flow does not complete;
- structured-only complete;
- structured enabled but incomplete does not complete;
- appointment-only booked complete;
- appointment enabled but `Collecting`, `ReadyForValidation`, `AwaitingConfirmation`, `Blocked`, `Failed` does not complete;
- mixed only-structured-complete does not complete;
- mixed only-appointment-complete does not complete;
- mixed both complete completes;
- duplicate booking success through draft `Booked`;
- server-authored branch completion side effects;
- idempotency.

UI tests cover:

- mixed chat does not show `This chat is complete` after only booking or only structured completion;
- mixed chat shows completed state after both flows complete;
- browser launch uses `Portal.UiTests/UiBrowserLauncher.cs`.
