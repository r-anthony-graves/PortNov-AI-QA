# UI Contract: Send Link Modal

## Entry Point

Location: existing `Chats/Edit/{id}?tab=links` Links tab.

Each chat link row gains `Send` action in the action group. The action is available only for owned, non-deleted links. If a link is inactive or limit-reached, modal may open only with a clear blocked state and disabled primary submit.

## Routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/Chats/{templateId:guid}/Links/{linkId:guid}/Send` | Return modal content or JSON/partial model for selected link |
| POST | `/Chats/{templateId:guid}/Links/{linkId:guid}/Send` | Validate, render, quota-check, deliver and record one send attempt |
| GET | `/Chats/{templateId:guid}/Links/{linkId:guid}/SendPreview` | Optional preview update for selected transport/template/recipient |

All routes require authenticated owner access to template and link. POST requires antiforgery.

## Modal Fields

- Link context: display name/identifier and full public URL, read-only.
- Transport selector: `Email` or `SMS`.
- Recipient:
  - Email: email input.
  - SMS: phone input normalized to US-compatible/E.164-like value server-side.
- Template dropdown:
  - Filtered by selected transport.
  - Auto-selects user default for transport.
  - If user default missing, auto-selects system fallback default.
- Preview:
  - Shows rendered subject/body for email.
  - Shows rendered text for SMS.
  - Uses sanitized email HTML and escaped preview container.
- Primary action: `Send`.
- Secondary action: close/cancel.

## Placeholder Contract

Required supported placeholders:

- `{{link_url}}`: full public URL of selected chat link.
- `{{chat_title}}`: current chat template title.
- `{{recipient}}`: normalized recipient or safe display value where appropriate.

Template save requires `{{link_url}}`; rendering must fail safely if a required runtime value is missing.

## POST Behavior

1. Validate owner owns template and link.
2. Validate link is active and not limit-reached.
3. Validate transport is enabled and allowed by plan/provider settings.
4. Validate recipient.
5. Resolve selected template and ensure transport match.
6. Render template and verify rendered message contains link URL.
7. `IQuotaService.CheckAsync(ownerUserId, QuotaKeys.MonthlyMessages, 1)`.
8. If allowed, call delivery provider.
9. If provider accepted, `IQuotaService.ConsumeAsync(..., sourceType: "LinkSend", sourceId: attempt id)`.
10. Save `LinkSendAttempt` with final status and safe metadata.
11. Return redirect/JSON result that produces standard Portal notification.

## Status Outcomes

| Status | User-facing behavior |
|---|---|
| `ProviderAccepted` | Success notification; optional last send status on link row |
| `ValidationFailed` | Inline modal errors, no provider call |
| `TransportDisabled` | Disabled transport/warning, no provider call |
| `QuotaBlocked` | Error/warning notification, no provider call |
| `ProviderFailed` | Recoverable error notification; no successful-send quota consumption |

## PII and Logging

- UI history may show masked recipient.
- Serilog events must not include raw recipient or full message body.
- Send attempt stores full normalized recipient and masked value per spec clarification.
