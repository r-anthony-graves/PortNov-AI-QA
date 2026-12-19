# Contract: Support Ticket Email Flow

## Existing Endpoint

The feature continues to use the authenticated support-chat stream endpoint:

```http
POST /SupportChat/Message
Content-Type: application/x-www-form-urlencoded
Accept: text/event-stream
```

Existing request fields remain valid:
- `Message`: user text, required, max 1000 characters.
- `CurrentPage`: optional sanitized-by-server visible page context source.
- `HistoryJson`: optional current widget history.

No browser endpoint calls the email gateway directly. Antiforgery and authenticated Identity remain required.

## Stream Event Behavior

Existing stream event types remain supported: `accepted`, `token`, `completed`, `error`, `interrupted`.

For ticket flow:
- The server may return normal support `token`/`completed` events containing the next missing-field question.
- When all required fields are valid and delivery succeeds, the final visible support message must be meaning-equivalent to: `Your support ticket has been sent. We will contact you as soon as possible, no later than 24 hours from now.`
- When delivery fails, rate limit is exceeded, recipient setting is missing, or provider is disabled/unavailable, the final visible support message or inline recoverable error must be meaning-equivalent to: `We could not send your support ticket right now. Please try again later.`
- Success is never emitted unless the provider accepts the message.
- The stream must not expose raw provider responses, provider secrets, full email body or server-only delivery metadata.

The implementation may add a typed internal event/result for tests or client-side status, but it must not require a new visible UI surface.

## Ticket Draft Rules

Required business fields:
- `ProblemDescription`
- `IdentityLogin`
- `Criticality`
- `ContactMethod`
- `ContactValue`

Server rules:
- `IdentityLogin` comes from authenticated ASP.NET Core Identity.
- User-provided login is ignored as an authority source.
- LLM extraction output is accepted only as a candidate value and must pass deterministic server validation.
- The server asks at most one targeted follow-up question per turn for missing/invalid fields.
- The ticket is auto-submitted after the final required field becomes valid.
- MVP has no explicit cancel command.

## Rate Limit Contract

Limit:
- 3 submitted tickets per authenticated user per rolling 24 hours.

Counted records:
- `PendingDelivery`
- `Sent`
- `DeliveryFailed`

Not counted:
- `RateLimitedRejected`

When the limit is exceeded:
- No email is sent.
- A `RateLimitedRejected` diagnostic/audit record may be persisted.
- User sees the recoverable later-try message.

## Duplicate Suppression

For one completed ticket submit action/page-session:
- A stable server-generated `IdempotencyKey` is persisted with the ticket.
- Repeated requests with the same key for the same owner must not produce duplicate emails.
- Existing successful or pending record is reused for user-visible outcome where possible.

## Plain-text Email Contract

MVP recipient:
- Read from DB-backed `ProviderSettings` row `SupportTicket.RecipientEmail`.
- Baseline value: `artem.oganesyan@gmail.com`.

Subject:

```text
Product.Name support ticket - {Criticality} - {IdentityLogin}
```

Body:

```text
Support ticket created from Product.Name Portal

Submitted UTC: {SubmittedUtc:O}
Correlation ID: {CorrelationId}
User login: {IdentityLogin}
Criticality: {Criticality}
Preferred contact method: {ContactMethod}
Contact: {ContactValue}

Problem description:
{ProblemDescription}

Current Portal context:
Path: {CurrentPagePath or "Not provided"}
Summary: {CurrentPageSummary or "Not provided"}
```

No HTML template, branding, images or attachments are used in MVP.

## Persistent Status Contract

Status values:
- `PendingDelivery`: record created and delivery attempt is in progress.
- `Sent`: provider accepted the message.
- `DeliveryFailed`: provider/config/network failure prevented acceptance.
- `RateLimitedRejected`: ticket creation was rejected before delivery because rate limit was exceeded.

Metadata:
- Store provider key/message id only when safe.
- Store safe failure category on failures.
- Do not store provider secrets or raw provider response payloads.

## Future Transport Boundary

Support-chat orchestration calls a support-ticket delivery boundary, not SMTP directly. A future transport can replace or extend the MVP email adapter by implementing the same request/result contract:
- same ticket fields
- same status transitions
- same user-facing success/failure semantics
- no widget/navigation changes required

Transport-specific routing/configuration UI is out of scope for FB-066.

## Security And Observability

Allowed in logs/debug panel:
- correlation id
- owner user id or masked/hash login
- status/outcome category
- criticality
- contact method
- lengths of problem/contact/body
- provider key and safe failure category

Not allowed in logs/debug panel:
- full problem description
- full contact value
- raw email body
- raw current page HTML
- provider credentials/secrets
- raw provider request/response payloads
