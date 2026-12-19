# Contract: Send Link permission acknowledgement

## Entry Point

Existing location: `Chat Templates -> Edit -> Links -> Actions -> Send`.

Existing partial: `Portal/Views/Chats/_SendLinkModal.cshtml`.

## UI Contract

- Modal contains checkbox label exactly: `I have permission to contact this recipient`.
- Checkbox renders unchecked every time modal HTML is loaded.
- `Send` button is disabled until checkbox is checked.
- There is no field-dependent reset logic when recipient, transport, or template changes inside the already-open modal.
- If submit fails and modal stays open, checkbox returns unchecked and retry requires a new manual check.
- Preview block uses max-height `250px` and vertical scroll when rendered content exceeds that height.
- Preview must not create horizontal page/modal overflow on desktop or mobile viewport.
- `Cancel` and `Send` remain bottom action buttons; checkbox is left-aligned in the lower modal action area.

## Routes

| Method | Route | Purpose | Permission behavior |
|---|---|---|---|
| GET | `/Chats/{id:guid}/Links/{linkId:guid}/Send` | Returns modal partial | Checkbox unchecked by default. |
| POST | `/Chats/{id:guid}/Links/{linkId:guid}/Send/Preview` | Existing rendered preview update | Does not require permission acknowledgement; preview is not delivery. |
| POST | `/Chats/{id:guid}/Links/{linkId:guid}/Send` | Sends one link invitation | Requires `ContactPermissionAcknowledged = true`. |

All POST routes keep antiforgery validation. Send route keeps authenticated owner access.

## POST Request

Existing fields:

- `ChatTemplateId`
- `ChatLinkId`
- `Transport`
- `TemplateId`
- `Recipient`

New client-posted field:

- `ContactPermissionAcknowledged`: checkbox boolean; required `true` for send.

Server-derived audit values:

- `ContactPermissionConfirmedUtc`
- `ContactPermissionText`
- `ContactPermissionVersion`
- `ContactPermissionUserEmail`
- `ContactPermissionIpAddress`
- `ContactPermissionUserAgent`

The client must not post text/version/IP/User-Agent/email as trusted values.

## Validation Order

1. Bind route ids into `SendLinkRequestViewModel`.
2. Validate authenticated owner/link/template using existing owner-scope checks.
3. Validate `ContactPermissionAcknowledged == true`.
4. If missing/false, return `400` JSON with safe user message and no attempt id.
5. Only after valid acknowledgement, continue existing recipient normalization, template render, link state, transport, quota and provider checks.
6. Persist audit fields on every send attempt created after valid acknowledgement.

## Failure Contract

Missing acknowledgement response:

```json
{
  "success": false,
  "message": "Confirm that you have permission to contact this recipient.",
  "status": "ValidationFailed",
  "attemptId": null,
  "failureReason": "ContactPermissionRequired"
}
```

Provider/quota/transport/template failures after acknowledgement keep existing response shape and include attempt id when an attempt is created.

## Logging Contract

Log:

- `SendPermissionMissing` or equivalent sanitized event with template/link ids and owner user id only.
- `SendPermissionAcknowledged` or equivalent sanitized event with attempt id after audit fields are persisted.

Do not log:

- raw recipient
- full rendered subject/body
- raw IP address
- raw User-Agent
- full Portal user email
- provider secrets
