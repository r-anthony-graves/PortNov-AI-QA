# Research: FB-066 Email Ticket for Technical Support

## Decision 1: Server-owned orchestration

**Decision**: The server owns ticket draft, validation, rate-limit check and send decision. LLM may assist only with intent detection, user-facing copy and extraction suggestions.

**Rationale**: support-ticket delivery is a state-changing action with PII and external email side effects. Existing `SupportChatStreamingService` already owns validation and stream events, and `SupportChatController` is an authenticated antiforgery-protected POST endpoint. Keeping authority server-side prevents prompt-injection paths where the model could claim delivery or bypass required fields.

**Alternatives considered**:
- LLM-authoritative tool/use/send decision: rejected because it can hallucinate completion or send without deterministic server validation.
- Browser-side draft and email call: rejected because email gateway and secrets must remain server-side and duplicate suppression/rate-limit would be weaker.

## Decision 2: Persistent `SupportTicket` table

**Decision**: create a full persistent `dbo.SupportTickets` table with owner, field values, status, delivery metadata and timestamps.

**Rationale**: clarification requires persistent storage with statuses and details. It also gives a reliable rolling 24-hour rate-limit source, audit trail and future transport routing path without adding an operator inbox now.

**Alternatives considered**:
- In-memory/session-only tickets: rejected because reload/navigation loses required rate-limit history and audit.
- Delivery-only email without local record: rejected because user-facing success/failure would not be auditable and future transport would have no stable payload.

## Decision 3: Email delivery via support-ticket adapter over current gateway

**Decision**: add a support-ticket-specific delivery interface/adapter that composes a plain-text support-ticket message and delegates MVP email sending to the existing Portal email gateway/provider infrastructure (`ILinkDeliveryProvider` with `SmtpEmail` or LocalTest mode).

**Rationale**: `ILinkDeliveryProvider` already encapsulates LocalTest vs External mode, provider keys and safe result categories. A support-ticket adapter prevents support-chat orchestration from depending on link-message concepts and gives a stable boundary for a future non-email transport.

**Alternatives considered**:
- Direct SMTP client inside support-chat service: rejected because it duplicates current gateway configuration and secret handling.
- Reuse `EventEmailDeliveryAdapter` directly from support ticket service: possible, but coupling ticket delivery to event-notification request fields makes future transport semantics less explicit. Prefer a dedicated adapter that may reuse the same provider selection internally.

## Decision 4: DB-backed recipient setting

**Decision**: seed an active `ProviderSettings` row with `ProviderKey = 'SupportTicket'`, `SettingKey = 'RecipientEmail'`, `ValueType = 'String'`, `Value = 'artem.oganesyan@gmail.com'`.

**Rationale**: the recipient is a business/runtime setting and should not be hardcoded in source or stored in static JSON. Existing `SettingsReader.GetProviderSettingAsync` and `ProviderSettings` table provide the local pattern.

**Alternatives considered**:
- Hardcoded constant: rejected because the user explicitly asked to allow future transport changes and runtime configuration.
- New environment variable: rejected for MVP because recipient is non-secret business data and the project already uses DB-backed settings for provider/runtime behavior.

## Decision 5: Rolling 24-hour rate limit from persisted tickets

**Decision**: count persisted tickets for the authenticated owner with statuses `PendingDelivery`, `Sent` or `DeliveryFailed` and `SubmittedUtc`/created timestamp within the last rolling 24 hours. Limit is 3 submitted tickets.

**Rationale**: counting submitted delivery attempts, including failed delivery, protects the support mailbox/gateway from repeated retries and matches the clarification. `RateLimitedRejected` may be stored as diagnostic/audit, but does not increment the submitted-ticket count.

**Alternatives considered**:
- Browser/localStorage counter: rejected because it can be cleared or bypassed and does not work across devices.
- Count only `Sent`: rejected because provider failures could be spammed until one succeeds.

## Decision 6: Existing support-widget UI

**Decision**: keep the flow inside existing `_SupportChatWidget`/`script.js` and the `/SupportChat/Message` stream. The bot asks one missing-field question per turn and emits success/error text as normal support messages or recoverable inline errors.

**Rationale**: the owner requested Help & Technical support chat specifically, and existing FB-045/FB-046 widget already handles history, current page context and streaming. `UILib/chat_view.html` supports the compact chat pattern; `UILib/notifications.html` informs success/error styling, but global notification stack is not the primary UX for a conversational result.

**Alternatives considered**:
- New support page, modal, tab or sidebar item: rejected as outside explicit scope and extra navigation.
- Dedicated form fields inside the widget: rejected for MVP because the required data can be collected conversationally and must not introduce a new form contract.

## Decision 7: PII-safe observability

**Decision**: logs/metrics/debug panel may include correlation id, status category, owner id/login hash or masked login, criticality, contact method and lengths, but not raw problem description, full contact value, raw email body, provider payload or raw current page HTML.

**Rationale**: support-ticket payload can contain PII/business-sensitive information, and existing support-chat debug diagnostics are visible through a runtime panel. Sanitized categories keep troubleshooting useful without leaking ticket content.

**Alternatives considered**:
- Log full email body for troubleshooting: rejected because it would duplicate PII outside the ticket table and increase exposure.

## Decision 8: Database project workflow

**Decision**: add SQL object(s) under `Database/dbo/Tables`, include them in `Database.sqlproj`, seed recipient in `SeedSettings.sql`, and validate with Visual Studio MSBuild + SSDT. Do not add EF migrations and do not add SQL security principals.

**Rationale**: AGENTS/project constitution define `Database` as source of truth and prohibit environment-specific SQL users/logins/roles in DACPAC/schema sync.

**Alternatives considered**:
- EF migration: rejected because this repo uses Database project as schema source.
- `dotnet build Portal.sln` as full validation: rejected because `.sqlproj` requires SSDT/MSBuild.
