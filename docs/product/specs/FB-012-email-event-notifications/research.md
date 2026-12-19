# Research: Email notifications for chat template events

## Decision: General DB-backed event catalog

**Decision**: create a common `NotificationEventTypes` catalog for ZZXPH7ZZ/ZZXPH8ZZ with keys `ChatStarted`, `ChatCompleted`, `ChatAbandoned`, `AttachmentUploaded`, `OperatorAttentionNeeded`,`ChatFailed`. FB-012 implements email delivery for all catalog events; FB-013 will add webhook channel on top of the same onesevent keys and payload dictionary.

**Rationale**: A single catalog prevents the divergence of email/webhook terminology and allows you to store included events, UIslabels, runtime trigger metadata and availability in MS SQL. It meets the requirement to store business-managedsettings in the database.

**Alternatives considered**:
- Hardcoded enum only: simpler, but violates DB-backed business settings expectations and complicates FB-013 alignment.
- Separate email/webhook catalogs: fast for FB-012, but almost guarantees incompatible event names.

## Decision: Recipients at the chat template level

**Decision**: `EventNotificationRecipients` belong to `ChatTemplate`, not to an individual event. Confirmed recipients receive all enabled email events for that template.

**Rationale**: Owner usually wants one list of responsible recipients for chat template; per-event recipientswould add UI complexity and duplicate confirmation flows. Clarification answer selected template-level recipients.

**Alternatives considered**:
- Per-event recipients: finer control, but more forms, more duplicate addresses and more tests.
- Hybrid default/override: powerful, but too broad for MVP and harder to explain.

## Decision: Dynamic placeholders from collected data

**Decision**: support fixed placeholders plus top-level dynamic placeholders `{{data.fieldName}}` extracted from `ChatSessionStructuredDataState.BusinessDataJson`. Missing values render as empty or configured fallback; they do not fail runtime delivery.

**Rationale**: users need readable emails without pasting the entire business JSON, while FB-013 needs the same dictionary for webhook POST body. Top-level values keep the MVP renderer predictable.

**Alternatives considered**:
- Only raw `{{session.collectedDataJson}}`: safe and simple, but produces low-value email bodies.
- Arbitrary nested JSONPath: flexible, but significantly more validation and escaping complexity for MVP.

## Decision: Confirmation codes are hashed and single-use

**Decision**: confirmation codes are stored as non-reversible hashes with expiration, attempt count, consumed timestamp and resend invalidation of older active codes for the recipient.

**Rationale**: recipient email can receive PII/business data, so address control must be verified without storing reusable raw codes. Resend must not leave multiple active codes.

**Alternatives considered**:
- Raw code storage: easy to implement, unacceptable for security posture.
- Link-only confirmation: convenient, but owner explicitly requested one-time code; a later implementation may include both link and code only if spec changes.

## Decision: Separate event notification entities, reuse email provider where safe

**Decision**: create event-specific settings/templates/attempts and optionally reuse FB-014 SMTP/local-test delivery provider through an adapter. Do not repurpose `LinkMessageTemplates` or `LinkSendAttempts`.

**Rationale**: link sending and event notifications differ in lifecycle, required placeholders, recipient model and idempotency identity. Reusing only provider-level delivery avoids duplicating SMTP config without corrupting domain boundaries.

**Alternatives considered**:
- Reuse `LinkMessageTemplates`: conflicts with required `{{link_url}}`, SMS transport shape and template semantics.
- Build a fully separate SMTP pipeline: duplicates provider config and testing.

## Decision: Idempotency by event occurrence, channel and recipient

**Decision**: each event trigger produces a stable event occurrence identity. Delivery uniqueness is enforced by `(EventType, EventOccurrenceKey, Channel, RecipientId)`.

**Rationale**: session completion, attachment notifications and abandoned scans can be retried or observed more than once. Idempotency must suppress duplicate provider sends while still allowing multiple attachments within one session.

**Alternatives considered**:
- Timestamp-only duplicate prevention: fragile and non-deterministic.
- No duplicate guard: unacceptable because retries could send duplicate notifications to customers/users.

## Decision: Abandoned timeout via RuntimeSettings

**Decision**: store `ChatEvents.AbandonedTimeoutHours` in `RuntimeSettings` with default value `1`. Use indexed session state to find active sessions with `LastActivityUtc` older than configured threshold and no completion.

**Rationale**: the timeout is a business-managed setting and was clarified as global DB-backed default 1 hour. A DB value avoids hardcoding and lets operations tune behavior without code changes.

**Alternatives considered**:
- Per-template timeout: more flexible but adds UI and support burden to FB-012.
- Hardcoded 1 hour: quick but violates DB-backed business setting rules.
- Only explicit `Abandoned` status: avoids scanner, but does not satisfy inactivity timeout requirement unless another feature sets the status.

## Decision: In-process Portal dispatcher/scanner only

**Decision**: implement event dispatch inside Portal services. For `Chat Abandoned / Inactivity Timeout`, use a bounded in-process Portal scanner if no existing runtime source can emit the event.

**Rationale**: this keeps the feature in the modular monolith and avoids queues, microservices or external schedulers. Delivery attempts are DB-backed and idempotent, so retry/restart behavior remains observable.

**Alternatives considered**:
- External worker/service: more operational complexity and violates current no-distributed-components default.
- Fire abandoned only on page load: unreliable and user-traffic dependent.

## Decision: Capability `EventEmailNotifications`

**Decision**: seed plan capability `EventEmailNotifications` with Free disabled, Basic enabled, Gold enabled.

**Rationale**: plan behavior must be DB-managed. The capability isolates event email notifications from existing `WebhookExport` and `SmsSending` semantics.

**Alternatives considered**:
- Reuse `WebhookExport`: semantically wrong because email notifications are not webhook/export.
- No plan check: simpler, but contradicts clarified entitlement behavior.
