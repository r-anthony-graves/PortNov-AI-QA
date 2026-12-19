# Research: FB-051 Composite completion gate

## Decision: structured flow enablement uses explicit extraction rules marker

**Decision**: structured flow is enabled only when the chat template has a valid, explicit and non-empty `### Extraction rules ###` section.

Rationale: current `ChatPromptSectionParser` can fall back to the whole prompt when markers are missing. That fallback is usefuldialogue/extraction resilience, but completion must not close arbitrary chats just because a prompt was parsed best-effort.FB-051 backlog explicitly says "explicit `### Extraction rules ###`."

**Alternatives considered**:
- Use existing `StructuredDataState` existence only. Rejected: old/stale state could complete chats after rules are removed or absent.
- Use parser fallback extraction rules. Rejected: it may treat the whole prompt as extraction rules and enable completion unexpectedly.

## Decision: appointment flow enablement uses active calendar assignment

**Decision**: appointment flow is enabled only when `ChatTemplateCalendarSettings` has an active calendar for the session owner/template.

**Rationale**: appointment intent without a server-owned calendar cannot create or confirm a booking. It must not block structured-only completion.

**Alternatives considered**:
- Use appointment intent in latest message. Rejected: natural language intent is not a server-owned flow.
- Use presence of `ChatSessionAppointmentDraft`. Rejected: stale draft data should not block completion when calendar assignment was removed or archived.

## Decision: completion success signals stay persisted and narrow

**Decision**:
- structured success: `ChatSessionStructuredDataState.Status == Completed && IsComplete == true`;
- appointment success: `ChatSessionAppointmentDraft.Status == Booked`;
- at least one flow must be enabled.

**Rationale**: both signals are persisted, testable and already produced by existing flows. Coordinator outcomes such as `Booked` or `DuplicateBooking` may be transient return values; the stable completion signal should be draft state.

**Alternatives considered**:
- Treat `AppointmentBookingStatus.DuplicateBooking` as direct completion success. Rejected unless draft is also `Booked`; the backlog states duplicate should be success because coordinator moves draft to `Booked`.
- Treat `ReadyForValidation` as success when calendar confirmation is disabled. Rejected: event may still fail availability, horizon or capacity.

## Decision: one composite gate result for all branches

**Decision**: extend or replace `CompletionDetectionService` with a result that includes: `CanComplete`, enabled flow flags, per-flow readiness, `CompletionReason`, and a safe diagnostic reason when blocked.

**Rationale**: `ChatOrchestrationService` needs both a bool and a reason for stream events, session state and debug/analytics. A richer result avoids duplicating logic between normal provider and server-authored calendar branch.

**Alternatives considered**:
- Keep `bool CanComplete(ChatSession)`. Rejected: cannot express appointment-only or combined reasons and makes diagnostics weak.
- Put rules directly in `ChatOrchestrationService`. Rejected: orchestration is already large; rules need focused unit tests.

## Decision: share completion side effects after message persistence

**Decision**: normal provider and server-authored branches should call a shared helper after assistant/server-authored reply persistence to apply completion state, optional completion message, summary generation and `ChatCompleted` dispatch.

**Rationale**: existing normal branch already implements these side effects; server-authored branch currently returns `IsSessionCompleted = false`. Sharing avoids divergence.

**Alternatives considered**:
- Let `CalendarAppointmentCoordinator` complete sessions. Rejected: coordinator owns booking, not chat lifecycle side effects, quotas or stream events.
- Complete before server-authored booking reply persistence. Rejected: user should receive the deterministic booking/confirmation response first, then completed state can be returned in the same stream.

## Decision: no Database schema change

**Decision**: use existing `ChatSessions.CompletionReason` with new reason string values and existing state tables.

**Rationale**: the `CompletionReason` column already exists and is wide enough for stable reason keys. No new entity or schema relationship is needed.

**Alternatives considered**:
- Add a completion-flow audit table. Rejected for this feature; FB-049 debug log already provides session diagnostics.
- Add columns for enabled flow flags. Rejected: flags are derived from template/calendar state and persisted runtime states.

## Decision: ChatWebApp UI regression only

**Decision**: add feature-specific Playwright coverage for existing ChatWebApp completion state. No Portal visual/UI changes.

**Rationale**: the user-visible risk is premature or missing `This chat is complete`, not layout. Existing UI conventions and `UILib` do not need a new pattern decision.

**Alternatives considered**:
- Add a Portal status widget. Rejected as outside scope and a new UI/navigation decision.
- Rely only on backend tests. Rejected because backlog explicitly asks for Portal.UiTests to verify ChatWebApp completed-state behavior.
