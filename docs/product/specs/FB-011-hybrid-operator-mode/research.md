# Research: Hybrid operator mode

## SignalR for online updates

**Decision**: Use the ASP.NET Core SignalR within the existing `Portal` application for online updates of the `Sessions` list, session detail transcript and operator state.

**Rationale**: The "no reload page" requirement applies to two open surfaces and push scripts: a new session in the owner's list, new client/AI/operator messages in detail, pause/resume state changes. SignalR is already included in ASP.NET Core stack, does not require a separate backend service, retains modular monolith boundary and supports owner-scoped groups. This is more constitutional than a new line or a separate realtime service.

**Alternatives considered**:
- Short polling via `setInterval`: easier but worse latency/load, harder to guarantee UX reconnect state and "near real-time" without frequent requests.
- Server-Sent Events: Suitable for one-way updates, but operator flow needs bidirectional connection lifecycle and group management; SignalR is simpler for ASP.NET Core.
- Separate realtime service/queue: redundant and violates the prohibition of random distributed components for MVPs.

## Cross-process notification from ChatWebApp to Portal

**Decision**: For events that occur in a separate `ChatWebApp` process (new session, accepted client message), `ChatWebApp` invokes a secure internal HTTP endpoint in `Portal`. `Portal` validates shared secret/signature, accepts only minimal identifiers/event type, rereads session/message snapshot from MS SQL with owner filter, and then publishes SignalR update to owner/session groups.

**Rationale**: SignalR hub lives in the `Portal` process, and `ChatWebApp` creates sessions/client messages in a separate process. In-memory calling notifier from `ChatWebApp` is not possible. Internal endpoint saves the selected push UX without queues/backplane/microservice, leaves SignalR possession in `Portal` and allows you to distrust data sent by `ChatWebApp`, except for identifiers of the event.

**Alternatives considered**:
- Portal polling endpoint: simpler and safer, but the owner chose push-like option B for the current implementation.
- Shared SignalR/backplane/queue: More powerful, but adds infrastructure and breaks the MVP restriction on distributed components.
- Transfer the entire write path to the Portal API: Consistently, but too large a refactor of the current ChatWebApp flow for FB-011.

## Portal-to-ChatWebApp operator-message delivery

**Decision: For operator messages that are created in the `Portal` process, `Portal`, after successfully recording a message, calls a secure internal HTTP endpoint in `ChatWebApp`. `ChatWebApp` validates a separate shared secret/signature, accepts only minimal identifiers/event type, rereads message/transcript snapshot from MS SQL and publishes the SignalR event in the client-session-scoped group of the already open client page.

**Rationale**: The C1 requirement does not apply to the owner of the UI in Portal, but to the `ChatWebApp` client page, which is already open in a different process and browser. A simple label/mapping is not enough: it will only work after reading transcript or reload. A separate `ChatWebApp` hub leaves a public-client auth/session boundary inside `ChatWebApp`, does not force an anonymous client to connect to the Portal Identity hub, and saves push UX without queues/backplane.

**Alternatives considered**:
- ChatWebApp polling transcript endpoint: easier, but the user chose push-like variant B for the current implementation.
- Browser in ChatWebApp connects directly to Portal SignalR: rejected because public client page would cross into Portal owner-oriented realtime boundary and require a separate non-Identity authorization model in Portal.
- No live delivery, update only on reload/next client action: rejected because it contradicts FR-007 and SC-001.

## Owner-scoped groups and authorization

**Decision**: SignalR connection joins owner-level group for current Identity user and session-level groups only after server-side ownership check. Payloads are snapshots already filtered/mapped by Portal services.

**Rationale**: Online updates must not leak foreign sessions. Group names must be derived server-side from authenticated user id/session id; clients never choose owner ids. Session detail subscription validates that `ChatSession.OwnerUserId == current user id` before joining a session group.

**Alternatives considered**:
- Broadcast all updates and filter client-side: rejected because it risks data leakage.
- Per-browser polling endpoint with owner filter only: safer than broadcast but less responsive and more request-heavy.

## Bot pause state

**Decision**: Add explicit bot control state to `ChatSessions`: active/paused plus audit metadata for paused/resumed timestamps and actor user ids. Existing `Status` remains business session lifecycle; existing `AiState` remains AI runtime state.

**Rationale**: Pause is not the same as blocked/completed/failed and should not overload `ChatSessionStatus` or `AiState`. Separating bot control state avoids confusing dashboard status mapping and allows future parallel AI/operator slice to evolve cleanly.

**Alternatives considered**:
- Reuse `ChatSessionStatus.Blocked`: rejected because pause is reversible and should not imply abuse/limit block.
- Reuse `ChatSessionAiState.Blocked`: rejected because it mixes operator control with AI engine failure/lifecycle state.
- MetadataJson only: rejected because state needs queryability, constraints, tests and schema sync visibility.

## Operator messages

**Decision**: Extend `ChatMessageSenderRole` and `Database/dbo/Tables/ChatMessages.sql` sender role check constraint with `Operator`. Operator messages are normal transcript messages, immutable after send, and visible in Portal and ChatWebApp.

**Rationale**: Operator messages must participate in one ordered transcript and be visible to the client. A separate notes table would not meet the user-facing requirement and would complicate ordering. Extending sender role is additive and consistent with existing transcript model.

**Alternatives considered**:
- Use `System` sender role for operator messages: rejected because UI must distinguish Operator from System.
- Store operator messages in a separate table: rejected for MVP because it complicates transcript ordering and client rendering.

## Sequence ordering and concurrency

**Decision**: Operator/client/AI message appends must allocate sequence numbers inside a single server-side critical section/transaction per session. Direct POST without paused state is rejected server-side.

**Rationale**: Existing `UX_ChatMessages_SessionSequence` enforces unique per-session order. Two browser tabs or near-simultaneous client/operator sends can race; the service must reload latest messages and retry/return conflict-safe current state rather than corrupting sequence.

**Alternatives considered**:
- Client-generated sequence: rejected because multiple clients cannot coordinate safely.
- Sort only by CreatedUtc: rejected because timestamps are not a stable uniqueness/order contract.

## Pause behavior during active streaming

**Decision**: `Pause bot` does not interrupt an AI response that already started streaming. It applies to future client messages; after pause, new client messages are accepted into transcript but do not trigger new AI replies until `Resume bot`.

**Rationale**: This is the clarified MVP behavior. It avoids partial-message cancellation complexity and preserves a predictable transcript.

**Alternatives considered**:
- Interrupt in-flight stream: deferred because it adds partial message status and provider cancellation edge cases.
- Ask user at pause time: rejected for MVP UI simplicity.

## ChatWebApp behavior while paused

**Decision**: ChatWebApp continues accepting client messages while the session is active, even when bot is paused. The client sees their messages and operator messages in transcript; no AI reply is generated while paused.

**Rationale**: Pause means operator takes over the conversation, not that the client is blocked. The operator can respond manually after pause.

**Alternatives considered**:
- Disable client input while paused: rejected because it prevents a live manual conversation.
- Hide pause state from client but reject sends: rejected because it is confusing and loses operator value.

## UI placement

**Decision**: Embed operator controls in existing `ChatSessions/Details` page. `Sessions` list gets compact online row updates/state indicators only, no row-level pause/resume actions.

**Rationale**: Clarified owner decision. It keeps the user in one context with transcript, fields and attachments, avoids tabs and avoids separate navigation.

**Alternatives considered**:
- Separate operator page: rejected for MVP navigation scope.
- Tab inside details: rejected by clarified decision; tabs are unnecessary for the first slice.

## Database project workflow

**Decision**: Additive schema changes must be made in `Database` and mirrored in EF Core models/ApplicationDbContext. No EF migrations. Schema compare/sync plan must be reviewed against development/test target.

**Rationale**: Required by Portal constitution. Changes touch `ChatSessions` and `ChatMessages` constraints, so C# and SQL must stay aligned.

**Alternatives considered**:
- EF migrations: forbidden.
- Runtime-only fallback fields/JSON: rejected because operational state must be queryable/testable and schema-managed.
