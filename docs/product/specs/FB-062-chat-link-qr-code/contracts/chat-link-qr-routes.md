# Route Contracts: Chat Link QR Code

## GET `/Chats/{id:guid}/Links/{linkId:guid}/QrCode`

Returns modal HTML for QR preview.

### Request

- `id`: chat template id.
- `linkId`: chat link id.
- Authenticated Portal session required.

### Authorization

The route must only return data when:

- the template/link exists;
- `ChatLink.ChatTemplateId == id`;
- `ChatLink.OwnerUserId` matches the current user;
- `DeletedUtc == null`.

For missing or non-owned links, return `404` without revealing whether the link exists.

### Availability

If the link is inactive or limit reached, return a non-success response suitable for showing a recoverable notification, or return modal HTML with disabled state and `DisabledReason`. The UI action should normally be disabled before this route is called.

### Response 200

Content type: `text/html`

Partial view: `Portal/Views/Chats/_ChatLinkQrCodeModal.cshtml`

Expected content:

- modal id/class suitable for JS selection;
- modal title `QR code`;
- QR preview image bound to the image endpoint;
- read-only public URL field;
- copy-link button;
- download PNG link/button;
- close/cancel button;
- hidden or data attributes only for non-secret ids/URLs.

## GET `/Chats/{id:guid}/Links/{linkId:guid}/QrCode/Image`

Returns the QR image for preview and download.

### Request

- `id`: chat template id.
- `linkId`: chat link id.
- Optional `download=true`: may set attachment content disposition.
- Authenticated Portal session required.

### Authorization and availability

Same as modal route. Direct image requests must not bypass owner-scope, deleted, inactive or limit-reached checks.

### Response 200

- Content type: `image/png`.
- Body: PNG bytes for a QR code whose decoded payload is exactly `PublicUrl`.
- Cache: no shared public caching. Browser-private/no-store is acceptable because the URL can change after regenerate.
- Download response should use a sanitized filename such as `chat-link-qr-{identifier}.png`.

### Error responses

- `404`: missing/not owned/deleted.
- `409` or `400`: known unavailable link state such as inactive or limit reached.
- `500`: unexpected QR generation failure; log sanitized details and show recoverable UI message.

## Logging contract

Log technical failures and denied/missing lookups with ids and user context. Do not log:

- full public URL;
- password or password hash;
- recipient/contact PII;
- generated QR image bytes.
