# Research: FB-050 Parallel StructuredData collection in calendar chats

## Decision: use one active-bot pre-coordinator extraction phase

**Decision**: For active bot turns, run `AppointmentDraft` update first, then `StructuredData` collection, then call `CalendarAppointmentCoordinator` once.

**Rationale**: Current `ChatOrchestrationService` attempts coordinator before structured collection. That allows server-authored calendar responses to bypass the normal provider path before `Collected fields` are updated. FB-050 needs both projections available before coordinator validation while preserving FB-048 booking source-of-truth.

**Alternatives considered**:
- Keep pre-collection coordinator attempt and add a second structured update afterward. Rejected: server-authored bypass would still return before clean business JSON is visible.
- Run structured collection before appointment draft. Rejected: coordinator must see latest typed draft and booking-critical extraction first; structured data is owner-facing projection.
- Run coordinator twice. Rejected: duplicate deterministic decisions and booking side effects become harder to reason about.

## Decision: paused bot skips both extraction flows and coordinator

**Decision**: When `BotControlState.Paused`, persist the client message, notify operator attention as today, and do not run `StructuredData`, `AppointmentDraft` or calendar coordinator.

**Rationale**: Clarification selected the strict operator boundary. It avoids hidden AI/provider work and hidden appointment state mutation while a human operator is handling the conversation.

**Alternatives considered**:
- Run structured data only while paused. Rejected by owner clarification.
- Run both extraction flows while paused but skip coordinator. Rejected by owner clarification and risk of draft mutation during manual handling.
- Keep current behavior where structured collection may run before paused exit. Rejected because it contradicts FB-050 clarification.

## Decision: keep appointment draft as sole booking input

**Decision**: The coordinator continues to read `ChatSessionAppointmentDraft` and calendar rules only; it must not read `StructuredDataState.BusinessDataJson` or `StructuredDataState.IsComplete` for booking readiness.

**Rationale**: FB-048 intentionally separated typed appointment state from clean business JSON to prevent stale/generic scan booking errors. FB-050 adds parallel clean extraction, not a second booking source.

**Alternatives considered**:
- Use structured data as fallback if draft is missing. Rejected: reintroduces stale/generic scan behavior.
- Synchronize common fields between draft and structured state. Rejected: owner explicitly accepts divergence and no conflict resolution.
- Treat `StructuredDataState.IsComplete` as booking readiness. Rejected: business data completion and deterministic appointment readiness are different concepts.

## Decision: structured extraction failure does not block usable draft booking

**Decision**: If draft update succeeds and structured extraction fails, coordinator may still validate/book from draft. The structured failure is logged and, when FB-049 debug logging is enabled, appears in session debug details.

**Rationale**: `StructuredData` is a business visibility projection. Blocking booking because clean data extraction failed would harm the client booking flow and contradict the spec.

**Alternatives considered**:
- Abort the whole turn on structured failure. Rejected: reduces booking reliability.
- Retry structured extraction synchronously before coordinator. Rejected: adds latency and may still fail; no requirement for retry.
- Hide failure completely. Rejected: observability requirement says failure must remain diagnostic/debug trace.

## Decision: existing collected-fields realtime contract is sufficient

**Decision**: Reuse `IChatSessionRealtimeNotifier.NotifyCollectedFieldsChangedAsync` and existing SignalR event `collectedFieldsChanged` after successful structured update, including server-authored coordinator bypass turns.

**Rationale**: Portal already has a collected-fields realtime path. FB-050 only changes when it must fire; adding a new event or UI path would be needless UI/API surface.

**Alternatives considered**:
- Add a new calendar-specific collected-fields event. Rejected: duplicates existing contract.
- Depend on page refresh only. Rejected: spec requires existing Portal block to update through realtime when observing active session.
- Push appointment draft as part of collected fields. Rejected: draft remains internal appointment state.

## Decision: no Database project or environment changes

**Decision**: Do not modify `Database`, EF models, `.env.example` files or bootstrap configuration.

**Rationale**: Required entities and debug persistence already exist from FB-047/FB-048/FB-049. FB-050 is behavioral sequencing and notification.

**Alternatives considered**:
- Add a toggle to disable second extraction flow. Rejected by backlog scope; additional latency/cost is accepted.
- Add a new audit table for parallel extraction state. Rejected: FB-049 debug log already provides session-scoped diagnostics.
- Add schema columns to mark projections synchronized/divergent. Rejected: divergence is accepted and no conflict resolution is required.

## Decision: test at orchestration boundary first, UI only for realtime behavior

**Decision**: Backend tests should verify order, paused behavior, failure isolation, no-calendar behavior and booking source. UI tests should only verify existing `Collected fields` realtime update after server-authored response.

**Rationale**: Most risk is orchestration sequencing, not visual layout. Backend tests are faster and precise; UI test confirms the owner-observable realtime outcome.

**Alternatives considered**:
- UI-only coverage. Rejected: too slow and imprecise for call ordering and failure isolation.
- Backend-only coverage. Rejected: would miss Portal owner visibility requirement.
- Full browser booking flow with real provider. Rejected: local tests should use deterministic seeded data/fakes where possible.
