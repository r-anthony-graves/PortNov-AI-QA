# Feature specification: Webhooks on chat template events

**Feature Branch**: `FB-013-webhook-event-visualization`  
**Created.**: 2026-05-18  
**Status**: Draft  
**Input description**: "fb-013 with visualization on a separate tab Edit chat template"

## Purpose and boundaries

- **Purpose of the user script**: Authorized Portal user configures webhook delivery for specific eventschat template, sees the state of endpoints and delivery attempts on a separate tab in `Edit chat template` to integrateCompleted and important chat events with external CRM/automation systems without manual export.
- **Outside the region**: email delivery remains in `FB-012`; dialog export refers to `FB-036`; SMS notifications,inbound webhooks, custom integration marketplace, visual workflow builder, per-tenant team sharing, provider adminUI, billing UI and changing the general event directory are not included in FB-013.
- **User roles affected**: Authorized Portal user as chat template owner and webhook customizerendpoints; ChatWebApp end client does not receive new UI; administrator only for operational diagnosticsExisting logs/data without a new admin UI.
- **BRD compliance**: `docs/Product.Name-BRD.md` Sections 4 Solution Review as regards post-chat actions, 4.1 Technologicalstack" and general MS SQL database, 5.0 "General architectural requirements: configuration in a database", 5.6/6.2 US-007 "Actionson completion", 5.9 "Metrics" in the part of webhook delivery success/errors/retries, 8 "Tariff plans (MVP)" in the part "Webhoek / export".
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-013: Webhooks on Chat Template Events`; feature uses a common event catalog and payload placeholders created for ZZXPH1ZZ/ZZXPH2ZZ.
- **Bug Backlog Compliance**: This is a backlog feature, not a bugfix.
- **Git workflow**: current branch `FB-013-webhook-event-visualization`.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP for the US market because BRD explicitly includes webhook action after chatcompletion and tariff option "Webhoek / export" for paid plans. UI copy, default payload examples andValidation messages remain English/business-facing for the US SMB audience. Regulated verticals, formal SLA and direct billingThey're out of scope.

## Clarifications

### Session 2026-05-18

- Q: How do endpoints connect to webhook delivery events? A: Endpoints are stored at the chat template level; each enabled webhook event is sent to all active endpoint templates.
- Q: How to authenticate outbound webhook requests in MVP? A: Use both HMAC signature per endpoint and static custom headers per endpoint.
- Q: What are the end-to-end events in FB-013? A: All six ZZXPH1ZZ/ZZXPH2ZZ common directory events are end-to-end for webhook delivery.
- Q: How to behave in the `Webhooks` tab on `Chats/Create`? A: Show the tab visible but disabled/read-only without editable controls; active setting is available only after saving template.
- Q: How is retry policy fixed by default? A: 3 retry attempts after initial send with delays of 60, 300 and 900 seconds.
- Q: How to handle redirect targets with outbound delivery? Unsafe redirects must be blocked or revalidated by the same SSRF guard before following.
- Q: How to change HMAC secrets/custom header values? A: Allow replace/rotation without redisplaying previous raw values.
- Q: What to do in Webhooks tab help? A: Stable receiver-facing signature header names and static custom header behavior; public client links/passwords are not injected by default.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: An existing `Chats/Edit/{id}` page gets a separate `Webhooks` tab inside the chat template editor.`Chats/Create` shows the same tab in the disabled/read-only state without editable webhook controls because endpoints and deliveryhistory requires the saved `ChatTemplateId`.
- **Shapes affected**: add/edit webhook endpoint form (`Name`, `Endpoint URL`, `Enabled`, HMAC secret)settings, static custom headsers; webhook delivery configuration form for events (`Event`, `Enabled`, `JSON POST body template`);Test sending safe sample payload; actions disable/remove endpoint; visual block recent delivery attempts/status.
- **Affected tables/lists**: template-level list of webhook endpoints with masked URL/host, enabled state, events count, lastdelivery status, last attempt time and retry count; event delivery matrix for general event catalogue; recent deliveryattempts list with status badges, event, endpoint, attempt count, next retry/final failure state and safe truncated response/errorcategory.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: sidebar, topbar, profile menu and global search remain unchanged; breadcrumbs remain in the context of `Chat Templates` -> current template -> `Webhooks`.
- **UI alternatives that require harmonization**: No; the owner explicitly chose the visualization in a separate `Edit chat template` tab, so FB-013 does not add a new sidebar item or mix webhook visualization with email forms.
- **Selected and agreed decision**: `Webhooks` tab is a separate tab for chat template editor: visible but disabled/read-onlyon `Chats/Create`, editable only in edit-context of the stored chat template. Endpoints are stored at the chat template level:Each included webhook event is sent to all active endpoints of this template. Tab uses a common eventcatalog ZZXPH3ZZ/ZZXPH4ZZ, but shows webhook-specific configuration, endpoint list and delivery visualization. Email channelremains visible/managed through existing `Events` behavior from FB-012.
- **Component style**: use existing `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap grid/forms/buttons/table,current chat template tabs partial `_EditorTabs.cshtml`, shared tab behavior `_EditorScripts.cshtml`, Font Awesome icons for actions and no newfrontend framework/build pipeline.
- **Portal UI Conventions**: tab implementation follows `docs/Portal-UI-Conventions.md`: headers and `.tab-content` aligned, active/inactive states readable,feature-specific tab styling next to shared/local tab partial. Disable/remove endpoint and retry/test actions that can callexternal URLs use shared confirmation dialog where riskful; save/test/validation/delivery results use standard notification stack; nativeZZXPH2ZZ/ZZXPH3ZZ is not used.

## User scripts and check *(required)*

### User History 1 - Set up webhook endpoint and payload (Priority: P1)

The user opens the saved chat template, goes to the `Webhooks` tab, adds one or moreEndpoints include `Chat Completed` or any other general directory event and specify the JSON POST body through placeholders.

**Why is this a priority?**: This is the main user result of FB-013: the configured template must automatically send these events to the external system.

**Independent verification**: open your template in `Chats/Edit/{id}`, add endpoint, enable each eventdirectory, save valid JSON body with supported placeholders, call test/sample delivery or appropriate runtimeMake sure delivery attempt is created for active endpoint.

**Acceptance scenarios**:

1. **Dano.** The user owns the stored chat template, ** when** he opens the `Webhooks` tab, ** then** he sees the list of endpoints, the general event catalog and the placeholder help for webhook payload.
2. **Dano.** The user enters a valid HTTPS endpoint URL and name, ** when** it saves endpoint, ** then** endpoint appears in the list with enabled state and masked/safe display.
3. **Dano.** The user has enabled any shared directory event and entered a valid JSON body with `{{session.collectedDataJson}}` or `{{data.fieldName}}`,**When ** it saves settings, ** then ** Portal saves webhook configuration and shows success notification.
4. **Dano.** JSON body contains unsupported placeholder or non-valid JSON after template validation, ** when**The user saves settings, **then** the Portal shows inline validation error and does not save the invalid body.

---

### User Story 2 - Send webhook events and perform retries (Priority: P1)

When a shared directory event occurs for template with webhook delivery enabled, the system sends the JSON POST toEach active endpoint captures the result and performs limited retries for a temporary error.

**Why is this a priority?**: Without reliable delivery, status and retry mechanics, webhook endpoint is only a saved setting, not a work integration.

**Independent verification**: Configure endpoint on controlled test receiver, initiate each shared directory event, check JSON POST, status ZZXPH0ZZ/ZZXPH1ZZ, duplicate suppression and retry schedule for retryable failures.

**Acceptance scenarios**:

1. **Dano.** Any shared directory event occurred for template with enabled webhook delivery, ** when** dispatcher**The system generates a JSON payload through a common placeholder dictionary and sendsPOST for every active endpoint.
2. **Dano.** Endpoint returns a successful 2xx status, ** when** the delivery attempt is completed, **then** the attempt gets a successful final status and is displayed in the `Webhooks` tab.
3. **Dano.** Endpoint is temporarily unavailable or returns retryable 5xx/timeout, ** when** delivery attempt is completed,**The system maintains the failure category, plans retry according to DB-backed policy, and does not block the client'schat flow.
4. **Dano.** The same event occurrence is reprocessed ** when ** a successful attempt already exists for ZZXPH0ZThe system suppresses duplicate provider call and records duplicate-safe status.

---

### User Story 3 - See webhook status visualization in editor (Priority: P2)

The user in the `Webhooks` tab sees which endpoints are active, which events are enabled, when the last delivery was, how many retries were, and which failures require attention.

**Why is this a priority?**: Visualization makes webhook delivery supportable for the template owner without reference to developer logs.

**Independent verification**: Create successful and failed delivery attempts, open `Chats/Edit/{id}` -> `Webhooks`, check endpoint rows, event matrix and recent attempts list with correct status badges, timestamps and retry indicators.

**Acceptance scenarios**:

1. **Dano.** template has multiple endpoints, ** when** the user opens `Webhooks`, **then** each endpointIt shows enabled state, number of enabled events, last status, last attempt time and retry count.
2. **Dano.** When you see recent attempts, you see safe failure category and retry/final state without raw secrets or full payload leakage.
3. **Dano.** No endpoints or delivery history, ** when** the user opens tab, **then** Portal shows empty state with primary action to add endpoint and no broken/overlapping layout.

---

### User Story 4 - Securely disable endpoint or check delivery (Priority: P2)

The user can temporarily disable the endpoint, remove it from future deliveries, and perform sample payload testing without affecting the history of delivery attempts.

**Why is this a priority?**: The owner must quickly stop the incorrect integration and check the endpoint before the actual customer event.

**Independent verification**: disable confirmed/active endpoint via confirmation dialog, make sure new events do notTest send for active endpoint and verify safe test attempt appears in visualization.

**Acceptance scenarios**:

1. **Dano.** endpoint active, ** when the user selects disable/remove and confirms the action, ** then ** endpoint ceases to receive future webhook deliveries, and historical attempts are saved.
2. **Dano.** endpoint active and the URL is validation, ** when** the user runs the test send, **then** the systemSending safe sample JSON POST, showing result notification and stores a test delivery attempt marked as test/sample.
3. **Dano.** endpoint disabled, ** when** the corresponding runtime event occurs, ** then** the system does not call that URL and displays skipped/disabled state where useful.

### Border cases

- The user tries to open or change the webhook settings of someone else's template through a direct URL.
- Template is deleted/archived or does not have persisted id.
- Endpoint URL is empty, incorrect format, too long, not HTTPS, differs from the existing only by register/slash or indicates a blocked private/reserved/internal network target.
- The JSON body is empty, exceeds the maximum size, contains unsupported placeholders, invalid escape sequences or unsafe control characters.
- `{{data.fieldName}}`: placeholder renders as empty/safe fallback without delivery crash.
- Endpoint returns 4xx, 5xx, timeout, DNS/TLS error, oversized response or invalid redirect.
- Retryable delivery reaches max attempts; final failure is saved and visual status stops showing pending retry.
- Event enabled, but no active endpoints: provider call not executed; UI shows actionable disabled/empty state.
- Payload, response body, secrets, custom header values and raw customer PII are not included in Serilog or visualization; UI shows safe previews only.
- Runtime event occurrence repeats after application restart; duplicate guard prevents repeated successful calls to the same endpoint.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST add a separate `Webhooks` tab to the existing `Chats/Edit/{id}` chat template editor.
- **FR-002**: The `Webhooks` tab MUST use the common event catalog ZZXPH7ZZ/ZZXPH8ZZ: `Chat Completed`, `Chat Started`, `Chat Abandoned / Inactivity Timeout`, `Attachment Uploaded`, `Operator Attention Needed`, `Chat Failed`.
- **FR-003**: FB-013 MUST implement end-to-end webhook delivery for all general catalog events: `Chat Completed`, `Chat Started`, `Chat Abandoned / Inactivity Timeout`, `Attachment Uploaded`, `Operator Attention Needed`, `Chat Failed`.
- **FR-004**: The User MUST be able to add, edit, enable/disable and delete one or more webhook endpoints for owned chat template.
- **FR-004a**: Webhook endpoints MUST be stored at the chat template level; separate per-event endpoint bindings are not included in FB-013.
- **FR-005**: The system MUST allow webhook delivery per event for owned chat template.
- **FR-006**: The system MUST allow you to configure JSON POST body template per event/channel with placeholders from the general event payload dictionary.
- **FR-007**: Webhook payload placeholders MUST support a minimum of `{{event.name}}`, `{{event.key}}`, `{{event.occurredUtc}}`, `{{chat.title}}`, `{{session.id}}`,`{{session.status}}`, `{{session.startedUtc}}`, `{{session.completedUtc}}`, `{{session.ownerPortalUrl}}`, `{{session.collectedDataJson}}` and dynamic `{{data.fieldName}}` for top-level collected business JSON.
- **FR-008**: Placeholder dictionary for webhook body MUST be compatible with FB-012 email placeholder dictionary; FB-013 does not rename existing event keys/placeholders.
- **FR-009: The system MUST validate endpoint URLs, required fields, duplicate endpoints, JSON body shape, unsupported placeholders and max lengths before save.
- **FR-009a**: The system MUST support HMAC signature per endpoint and include signature/timestamp headers in each outbound webhook request.
- **FR-009b: The system MUST support static custom headers per endpoint; header names and values must be validated, stored securely, masked in UI and never logged raw.
- **FR-010**: Webhook POST MUST be sent as JSON with appropriate content type, rendered body, HMAC signature headers and configured static custom headers for each event occurrence/active endpoint.
- **FR-011: The system MUST store delivery attempt status, timestamps, attempt count, retry/final state, failure category and safe provider response category for each webhook POST.
- **FR-012**: The system MUST perform retries for retryable failures according to DB-backed retry policy and stop after configured max attempts.
- **FR-013: The system MUST prevent duplicate successful webhook POST for the same event occurrence, channel and endpoint.
- **FR-014**: The `Webhooks` tab MUST visualize endpoint states, enabled event states, latest delivery status, retry count and recent delivery attempts with safe status badges.
- **FR-015**: The system MUST support test send/sample payload action for an active endpoint without requiring a real client chat event.
- **FR-016: The system MUST show save/test/disable/remove/delivery validation results through standard Portal notification stack and inline field validation.
- **FR-017**: FB-013 MUST NOT add email settings, export UI, SMS notifications, inbound webhook receiver, campaign notifications, per-event endpoint routing or a new sidebar item.
- **FR-018**: Webhook feature entitlement MUST use DB-backed plan capability `EventWebhooks` or canonical equivalent; baseline seed: Free disabled, Basic enabled, Gold enabled.

### Authorization and security

- **AUTH-001**: Access to `Webhooks` tab and webhook settings are only authenticated Portal users via ASP.NET Core Identity.
- **AUTH-002**: The user can read and modify webhook endpoints, event settings and delivery visualization only for chat templates belonging to his Identity user id.
- **AUTH-003: All POST/state-changing actions, including save endpoint, save event settings, test send, disable/remove endpoint and retry/test actions, require antiforgery validation and server-side ownership checks.
- **AUTH-004**: Endpoint URL validation must block unsafe schemes and production delivery to private/reserved/internal network targets to reduce SSRF risk; local/dev exceptions require explicit environment-scoped safeguards.
- **AUTH-005**: Webhook payload may include business/PII data only because owner configures the outbound integration; UI and logs must not expose raw full payload, response body, endpoint secrets, custom auth values or customer PII beyond safe/truncated previews.
- **AUTH-006**: Owner-facing session links in webhook payload must require authenticated Portal access and owner authorization; public client chat links/passwords must not be injected by default.
- **AUTH-007**: HMAC secrets and static custom header values must be stored in protected form suitable for outbound use, rotated or replaced without exposing previous raw values, and excluded from Serilog, delivery previews and test diagnostics.

### Data and models

- **Substances**: existing `NotificationEventType`/catalog entry, existing/shared `ChatTemplateEventNotificationSetting` for channel `Webhook`, template-level `EventWebhookEndpoint` (owner, chat template, display name, normalized URL/host, enabled/deleted state, HMAC secret metadata, timestamps), `EventWebhookEndpointHeader` or equivalent protected custom-header storage (endpoint, header name, protected value, enabled/deleted state), webhook delivery attempt entity or extension of shared delivery attempts (event occurrence, endpoint, status, attempts, retry/final state, safe response category), existing `ChatTemplate`, `ChatSession`, `ChatSessionStructuredDataState`, `ChatSessionAttachment`.
- **Changes to ApplicationDbContext/EF Core models**: required runtime EF Core models/DbSets/configuration for webhook endpoints, webhook event settings and webhook delivery attempts/statuses; EF Core is used only as runtime access to the `Database` scheme, without EF migrations.
- **Source of business data**: Common MS SQL database via EF Core runtime access in `Portal`; ChatWebApp and Portal event sources reuse the shared event occurrence contract introduced with FB-012.
- **Business settings/tariffs/limits**: webhook endpoint settings, HMAC signature settings, static custom headsers, event settings,delivery attempts, retry policy, endpoint limits and plan capability ZZXPH0ZZ/canonical equivalent are stored in the database; static attempts, retry policy, endpoint limits and plan capability are stored in the database.YAML/JSON config for business settings is not allowed.
- **File configuration**: No new mandatory env variables are planned. If implementation adds an outbound webhook HTTP client/proxy/egress setting, `Portal/.env.example` and `Util/.env.portal.example` must be updated with safe placeholders and no real secrets.

### Database and Database Project

- **Affected Database Project Objects**: tables/columns/Zindexes/constraints for webhook endpoints, protected HMAC secret/custom headerstorage, webhook channel settings, webhook delivery attempts or shared delivery attempt extension, retry policy/runtimesettings and `EventWebhooks` plan capability seed; foreign keys on `AspNetUsers`, `ChatTemplates`, `NotificationEventTypes`, `ChatSessions` and optionalattachment/source where applicable.
- **Expected schema diff**: add endpoint storage with uniqueness per template/normalized URL, protected per-endpoint HMACsecret metadata and custom header records, channel `Webhook` settings tied to event catalog, delivery attempt recordswith endpoint reference and idempotency constraint `(EventTypeId, EventOccurrenceKey, Channel, EndpointId)`, retry metadata fields, capability seed/update for Free/Basic/Goldand optional DB-backed defaults for max endpoints/body size/retry attempts.
- **Transfer/backfill/cleanup of data**: existing templates start with no webhook endpoints and no enabled webhook events; historical sessions are not backfilled into webhook deliveries; existing FB-012 email settings and delivery history must remain untouched.
- **Risks of deleting/changing existing data**: destructive changes are not allowed. Main risks - accidental reuse of emailrecipient records for webhook endpoints, breaking shared event catalog, or incorrect idempotency constraints blockingvalid webhook attempts.
- **Remote target database for sync**: development/test MS SQL target used by the current Portal/compose environment; production sync outside the current task and require separate owner confirmation/backup.
- **Checking plan after schema sync**: check endpoint tables/columns, FK/index/unique constraints, channel seed, retry settings, plan capability baseline, insert/select/update for endpoint/settings/attempt, delivery idempotency constraint and absence of EF migrations.

## Observations and errors

- **Logated events**: webhook endpoint created/updated/disabled/removed, webhook auth settings changed, webhook settings saved, test send requested/completed/failed, event received, delivery attempted, delivery succeeded, retry scheduled, retry exhausted, duplicate suppressed, endpoint skipped disabled/no entitlement, unsafe URL rejected, forbidden owner access.
- **User errors**: inline validation for URL/name/body/placeholders; notification stack for save/test/disable/remove; understandable states for disabledentitlement, no endpoints, disabled endpoint, invalid payload, retry pending, final failure and provider unavailable.
- **Developer/operational errors**: database save failures, HTTP client failures, timeout/TLS/DNS failures, retry scheduler failures, payload rendering failures and idempotency conflicts log through Serilog with correlation context, IDs and failure categories without secrets/PII/raw payload.

## Success criteria * (required)*

### Measurable results

- **SC-001**: The user can add an active webhook endpoint, enable `Chat Completed` or any other shared directory event, configure valid JSON payload and save configuration within 5 minutes.
- **SC-002**: 100% webhook deliveries for configured events from the shared catalog create visible delivery attempts with final `Delivered`, retry-pending or final-failed status.
- **SC-003**: Invalid endpoint URLs, unsupported placeholders and invalid JSON payloads are blocked before save with clear inline errors and without losing entered data.
- **SC-004**: Repeat processing of the same event occurrence does not create more than one successful POST to the same endpoint.
- **SC-005**: Retryable temporary failures are retried according to configured policy and stop after max attempts, with final state visible in the `Webhooks` tab.
- **SC-006**: `Webhooks` tab passes desktop and mobile checks without overlapping text/controls across empty, configured, success, retry-pending and failed states.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: add/update `Portal.Tests` with filter `FB013` for owner authorization, endpoint URL validation/SSRFguard including unsafe redirects, endpoint duplicate validation, webhook settings validation, HMAC signature generation/verificationfixture, protected custom header storage/masking/replacement, placeholder rendering, JSON payload validation, ownerPortalUrl/public-link passwordboundaries, plan capability enforcement, delivery attempt persistence, retry policy, duplicate guard, test send andprovider failure categories.
- **UI checks**: add feature-specific Playwright tests in `Portal.UiTests/FB-013-webhook-event-visualization.cs`: `Webhooks` tab visible but disabled/read-only on Create andeditable on Edit, endpoint empty state, add/edit/disable/remove endpoint, HMAC/custom header fields masking and validationpayload validation, test send result, recent delivery visualization status badges, entitlement disabled state, desktop/mobilelayout. Tests should run the browser only through `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB013`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: unless implementation adds outbound webhook egress/proxy configuration; if added, update `Portal/.env.example` and `Util/.env.portal.example` with canonical safe placeholders and verify no real secrets.
- **Database checks**: schema text tests for new/changed Database project objects, controlled schema compare/sync to development/test MS SQL target, post-sync smoke insert/select/update for endpoint, event setting, delivery attempt and retry metadata, plus verification that FB-012 email data remains intact.

## Assumptions

- FB-012 shared event catalog and placeholder dictionary are available and remain the source of truth for event keys and payload names.
- Template-level endpoint list mirrors FB-012 template-level recipient approach: enabled webhook events send to each active endpoint for the template. Per-event endpoint selection is out of scope for FB-013.
- All six shared catalog events must work end-to-end for FB-013 webhook delivery using the same shared dispatcher contract and runtime occurrence identities from FB-012.
- Default retry limits, max endpoints per template and max payload body size are DB-backed operational settings finalized during planning without changing the user-facing scope.
- Test send uses safe sample payload and must be clearly marked as test/sample in delivery visualization.
- Each active endpoint signs outbound requests with a per-endpoint HMAC secret and may send configured static custom headers; UI never redisplays raw secret/header values after save.
