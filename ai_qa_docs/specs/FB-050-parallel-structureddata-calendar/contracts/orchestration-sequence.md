# Contract: FB-050 Chat Turn Orchestration Sequence

This contract is internal to Portal/ChatWebApp runtime. No public HTTP endpoint, route, request DTO or database schema contract changes are introduced.

## Active Calendar Turn Sequence

For an accepted client message when `ChatSession.BotControlState != Paused`:

1. Persist client `ChatMessage`.
2. Append existing debug entry for accepted client message when FB-049 capture is enabled.
3. If the chat template has an active calendar assignment, run `IAppointmentDraftService.UpdateAsync`.
4. Run `IStructuredDataCollectionService.UpdateAsync`.
5. Capture returned `FieldStates` and `Succeeded` as `acceptedFieldStates` and `collectedFieldsChanged`.
6. Call `ICalendarAppointmentCoordinator.TryHandleAsync`.
7. If coordinator returns `ShouldBypassProvider == true` and has a user-safe message:
   - notify message appended for the client message;
   - if `collectedFieldsChanged`, call `IChatSessionRealtimeNotifier.NotifyCollectedFieldsChangedAsync`;
   - persist server-authored assistant reply;
   - return server-authored stream events without a normal LiteLLM assistant call.
8. If coordinator does not handle the turn, continue existing normal provider chat flow and include `FieldStates` in accepted stream event.

Expected call order for covered active calendar turn:

```text
client message persisted
AppointmentDraft update
StructuredData update
Calendar coordinator
server-authored reply OR normal provider chat
```

## No-Calendar Turn Sequence

For an accepted client message when there is no active calendar assignment:

1. Persist client `ChatMessage`.
2. Do not call `IAppointmentDraftService.UpdateAsync`.
3. Run ordinary `IStructuredDataCollectionService.UpdateAsync`.
4. Continue existing provider chat flow unless other existing non-calendar rules apply.

## Paused Bot Sequence

For an accepted client message when `ChatSession.BotControlState == Paused`:

1. Persist client `ChatMessage`.
2. Do not call `IAppointmentDraftService.UpdateAsync`.
3. Do not call `IStructuredDataCollectionService.UpdateAsync`.
4. Do not call `ICalendarAppointmentCoordinator.TryHandleAsync`.
5. Notify message appended and operator attention through existing best-effort behavior.
6. Return accepted/completed stream events with paused state.

## Failure Isolation

### Appointment Draft Failure

If appointment draft update fails or produces unusable draft state:

- failure is logged safely by existing draft service/orchestration behavior;
- coordinator must not book from invalid/new missing draft data;
- if coordinator has no deterministic safe response, normal provider chat may continue.

### StructuredData Failure

If structured collection fails after a successful draft update:

- coordinator may still validate/book from draft;
- `collectedFieldsChanged` is false;
- failure is logged safely and may appear in FB-049 session debug details when enabled;
- no retry or user-visible blocker is required by FB-050.

### Realtime Notification Failure

If `NotifyCollectedFieldsChangedAsync` fails:

- existing best-effort logging applies;
- server-authored reply and chat turn should continue;
- owner may see updated fields after manual refresh.

## Booking Source Contract

Calendar coordinator must base booking decisions on:

- `ChatSessionAppointmentDraft`;
- active `AppointmentDraftFieldDefinition` catalog;
- prompt-derived calendar constraints;
- `Calendar` and `CalendarEvent` rules.

Calendar coordinator must not base booking decisions on:

- `ChatSessionStructuredDataState.BusinessDataJson`;
- `ChatSessionStructuredDataState.IsComplete`;
- owner-visible `Collected fields` rendering state.

## Realtime Contract

When `StructuredData` update succeeds and the turn is later handled by server-authored calendar coordinator response:

- publish existing `collectedFieldsChanged` SignalR event through `IChatSessionRealtimeNotifier`;
- do not introduce a new event name;
- do not include appointment draft values in collected fields unless they came from explicit owner `Extraction rules`.

## Test Contract

Backend tests should cover:

- `draft -> structured -> coordinator` order;
- no-calendar skips draft and preserves structured path;
- paused bot skips both extraction flows and coordinator;
- structured failure does not block usable draft booking;
- divergent `BusinessDataJson`/draft values do not affect booking;
- `StructuredDataState.IsComplete` ignored by coordinator;
- server-authored bypass still publishes collected-fields notification when structured changed.

UI tests should cover:

- existing Portal session details/online view updates `Collected fields` after server-authored calendar reply;
- browser launch uses `Portal.UiTests/UiBrowserLauncher.cs`.
