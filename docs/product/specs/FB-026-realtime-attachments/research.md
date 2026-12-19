# Research: Realtime investments in Portal Sessions

## Expand existing internal realtime notification

**Decision**: `ChatWebApp` sends a new event type `ClientAttachmentUploaded` through the existing `PortalRealtimeNotificationClient` and the existing protected endpoint `POST /internal/chat-session-events`.

**Rationale**: FB-011 has already created direction `ChatWebApp -> Portal` for `SessionStarted` and `ClientMessageAccepted`, shared secret configuration `PortalRealtime__*`,logging and failure behavior. The new endpoint would increase surface area, configuration, and test overhead without a business benefit.

**Alternatives considered**:

- New endpoint `/internal/client-attachment-events`: Rejected because it duplicates authentication, logging and routing.
- Database polling from Portal UI: Rejected because FB-011 already uses SignalR and internal notifications for online session activity.
- Direct SignalR publish from ChatWebApp to Portal: Rejected because applications remain separate processes; Portal must re-read trusted DB state.

## Decision: event payload carries identifiers only

**Decision**: notification payload contains `EventType`, `SessionId`, `AttachmentId`, `OccurredUtc`; filename/content type/size/download URL is not accepted from ChatWebApp as a source of truth.

**Rationale**: Attachment metadata and owner relation are already stored in MS SQL. Portal can load the trusted row, enforce owner scope, filter by available status, and build a safe download URL. This avoids trusting cross-process UI data and prevents leaking storage paths or unsanitized filenames.

**Alternatives considered**:

- Send full attachment DTO from ChatWebApp: rejected because it duplicates mapping and risks stale/unsafe values.
- Send only session id and query latest attachment: rejected because concurrent uploads could publish the wrong attachment.

## Decision: publish only to the session detail/operator surface

**Decision**: Portal publishes `attachmentAppended` to existing owner/session SignalR groups, but the JS handler updates only the current session detail/operator page attachments block. The general `Sessions` list receives no new FB-026 realtime count behavior.

**Rationale**: Owner clarification explicitly narrowed scope. Detail page is where the operator works and where the attachment is actionable. Updating the general list would require filter/page semantics and acceptance tests that the owner does not want in this slice.

**Alternatives considered**:

- Update visible list row count: rejected by owner clarification.
- Insert out-of-filter rows into list: rejected because it changes existing list semantics and can surprise users.
- Show notification for invisible list rows: rejected for this slice; it adds non-requested monitoring behavior.

## Decision: use DB-backed attachment DTO and browser-side idempotency

**Decision**: add an owner-scoped attachment query method returning a detail-page DTO, and make the browser skip append when `[data-attachment-id="<id>"]` already exists.

**Rationale**: Internal notifications may be retried or duplicated. The persistent record is unique by `AttachmentId`, so server re-read plus client de-dupe keeps replay safe without adding new tables or event IDs.

**Alternatives considered**:

- Store processed event IDs: rejected because it requires schema/data changes for a replay-safe UI append.
- Increment count locally: rejected because detail-only scope has no count target and DB snapshot is the source for reload.

## Decision: no Database schema change

**Decision**: use existing `ChatSessionAttachments` table and EF Core model from FB-009; no `Database` diff or EF migrations planned.

**Rationale**: The existing table includes `Id`, `ChatSessionId`, sanitized filename, content type, byte size, status and uploaded timestamp, which cover the Portal detail attachment item. FB-026 is a notification/view update, not a storage feature.

**Alternatives considered**:

- Add a realtime event/audit table: rejected because Serilog is sufficient for operational observability in this slice.
- Add attachment sequence/order column: rejected because `UploadedUtc` and `AttachmentId` are enough for display/idempotency.

## Decision: use existing Portal notification stack only for recoverable realtime failures

**Decision**: happy path silently appends the attachment; temporary connection failures may use `window.Portal.notify` consistently with existing realtime JS.

**Rationale**: Attachment append itself is the feedback. Extra success notifications would add noise to an operator view. Existing FB-011 JS already has reconnect notifications, so reuse that pattern only for failure/reconnect states.

**Alternatives considered**:

- Always show success toast: rejected as noisy and redundant.
- Native alert on failure: rejected by Portal UI conventions.
