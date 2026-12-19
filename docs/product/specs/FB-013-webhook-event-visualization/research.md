# Research: Webhooks on Chat Template Events

## Decision: Reuse shared event catalog and add `Webhook = 2`

**Decision**: extend `EventNotificationChannel` with `Webhook = 2` and reuse `NotificationEventTypes` and `ChatTemplateEventNotificationSettings` for webhook event enablement and JSON body templates. `ChatTemplateEventNotificationSettings` keeps one row per `(ChatTemplateId, EventTypeId, Channel)`.

**Rationale**: FB-012 intentionally created a shared event catalog and placeholder dictionary for email and webhook channels. Reusing the catalog prevents duplicated event names and keeps all six runtime occurrence identities consistent.

**Alternatives considered**:
- Separate webhook event catalog: simpler local schema, but creates drift between email and webhook events.
- Separate per-event webhook settings table only: avoids altering FB-012 constraints, but duplicates channel semantics and complicates UI hydration.

## Decision: Endpoint list is template-level

**Decision**: `EventWebhookEndpoint` belongs to `ChatTemplate`. Every enabled webhook event sends to every active endpoint for that template.

**Rationale**: this is the owner-confirmed clarification and mirrors FB-012 template-level email recipients. It keeps the UI compact and makes status visualization readable.

**Alternatives considered**:
- Per-event endpoint routing: finer control, but more matrix UI, more constraints and more acceptance tests.
- One endpoint only: simpler, but does not satisfy the spec requirement for one or more endpoints.

## Decision: HMAC signature plus static custom headers

**Decision**: each active endpoint has a protected HMAC secret used to sign every outbound request, and may have protected static custom headers. Requests include signature/timestamp headers and configured custom headers.

**Rationale**: the owner selected both mechanisms. HMAC lets receivers verify source and payload integrity; static headers support simple API keys used by many CRM/automation receivers.

**Alternatives considered**:
- No auth: lowest friction, weak receiver trust.
- HMAC only: secure source verification, but does not cover systems that require a static API header.
- Static header only: common, but weaker payload integrity than HMAC.

## Decision: Protect outbound secrets in DB, do not one-way hash

**Decision**: store HMAC secrets and custom header values in protected reversible form suitable for outbound use, with masked previews and metadata. Do not show raw values again after save.

**Rationale**: the system must send the secret/header value on future outbound requests, so one-way hashing is not usable. Protected storage plus masking satisfies operational need without leaking secrets to UI/logs.

**Alternatives considered**:
- Store raw values: unacceptable for source/security posture.
- Store only secret references in environment variables: unmanageable for user-created per-template endpoints and violates DB-backed business setting rules.

## Decision: SSRF-aware URL validation

**Decision**: allow HTTPS webhook URLs and block unsafe schemes plus private, loopback, link-local, multicast, reserved and internal host targets for production delivery. Local/dev exceptions must be explicit and environment-scoped for tests.

**Rationale**: webhook delivery is an outbound HTTP integration configured by users, so SSRF is the highest-risk abuse path. Validation must happen on save and before send/test.

**Alternatives considered**:
- Only regex URL validation: misses DNS/IP-based SSRF cases.
- Allow HTTP and private URLs: convenient for local tests but unsafe as default production behavior.

## Decision: Extend shared delivery attempts with endpoint-aware conditional constraints

**Decision**: keep `EventNotificationDeliveryAttempts` as shared attempt history, add `WebhookEndpointId`, retry fields and webhook-safe preview/response metadata. Email attempts require `RecipientId`; webhook attempts require `WebhookEndpointId`. Duplicate guards become channel-specific filtered indexes.

**Rationale**: the table is already event/channel-oriented and user-facing visualization benefits from one history model. Conditional constraints protect email history while allowing webhook attempts.

**Alternatives considered**:
- Separate `EventWebhookDeliveryAttempts`: lower migration complexity, but duplicates status visualization and dispatcher query patterns.
- Reuse `RecipientId` for endpoint id: corrupts semantics and foreign keys.

## Decision: DB-backed retry policy and bounded in-process retry worker

**Decision**: store retry policy in `RuntimeSettings` (for example max attempts and delay profile) and process pending retryable attempts through a bounded in-process Portal service/job. No external queue or separate worker service is added.

**Rationale**: constitution discourages new distributed components. DB-backed attempt state plus idempotency makes retries observable and recoverable after restart.

**Alternatives considered**:
- External queue/worker: operationally stronger, but too large for current architecture.
- Immediate synchronous retries only: simpler but poor reliability and can block event handling.

## Decision: Test send creates a marked test attempt

**Decision**: test send uses a safe sample payload, signs/sends through the same adapter, and stores a delivery attempt marked as test/sample so it appears in visualization without pretending to be a real session event.

**Rationale**: users need to verify endpoint auth and reachability before a real client event. Storing a test attempt gives consistent diagnostics while keeping audit semantics clear.

**Alternatives considered**:
- Test without persisting attempt: less data, but no visual trace.
- Require real session event: too slow and awkward for endpoint setup.

## Decision: Capability `EventWebhooks`

**Decision**: seed plan capability `EventWebhooks` with Free disabled, Basic enabled, Gold enabled. Keep existing `WebhookExport` untouched unless a later product decision consolidates capability keys.

**Rationale**: the spec asks for canonical event webhook entitlement and BRD has paid webhook/export capability. A dedicated key avoids coupling future export UI to event webhooks.

**Alternatives considered**:
- Reuse `WebhookExport`: fewer seed changes, but ambiguous once FB-036 export is implemented.
- No entitlement: contradicts plan capability requirements and tariff expectations.
