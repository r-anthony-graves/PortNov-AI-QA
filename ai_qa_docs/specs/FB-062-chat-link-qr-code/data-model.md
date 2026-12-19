# Data Model: FB-062 QR code for chat

## Persistent entities

No new persistent entities are introduced.

Existing entities read by the feature:

### ChatTemplate

- `Id`: identifies the edited template.
- `OwnerUserId`: used for owner-scope authorization.
- Relationship: one template has many `ChatLink` records.

### ChatLink

- `Id`: identifies the selected link.
- `ChatTemplateId`: must match route template id.
- `OwnerUserId`: must match current authenticated user.
- `ChatLinkServerId` / `ChatLinkServer`: source for public URL base.
- `Identifier`: URL path segment for the public link.
- `DisplayName`: optional label used in modal heading/download filename.
- `IsActive`: QR action is available only when true.
- `OpenLimit`, `OpenCount`: if limit reached, QR action is unavailable.
- `PasswordProtected`: does not change QR payload; password is not exposed.
- `DeletedUtc`: deleted links are not eligible.

### ChatLinkServer

- `BaseUrl`: combined with `ChatLink.Identifier` to build `PublicUrl`.
- `IsActive`: existing link URL construction should continue to use the stored server base for the link.

## Transient view/service models

### ChatLinkQrCodeModalViewModel

- `ChatTemplateId: Guid`: route/template context.
- `ChatLinkId: Guid`: selected link context.
- `DisplayName: string?`: optional user label for heading and filename.
- `Identifier: string`: link identifier for fallback display.
- `PublicUrl: string`: exact URL encoded into QR.
- `QrImageUrl: string`: authorized image endpoint URL for preview.
- `DownloadFileName: string`: sanitized filename for PNG download.
- `CanGenerateQrCode: bool`: false for inactive, limit-reached, deleted or inaccessible links.
- `DisabledReason: string?`: user-facing reason when QR cannot be generated.

### ChatLinkQrCodePayload

- `PublicUrl: string`: exact QR payload.
- `PngBytes: byte[]`: generated image bytes for response.
- `ContentType: string`: `image/png`.
- `DownloadFileName: string`: filename for `Content-Disposition` when downloading.

## Validation rules

- Current user must be authenticated.
- `ChatTemplateId` and `ChatLinkId` must identify a link owned by the current user.
- Link must not be soft-deleted.
- Link must be active.
- Link must not have reached `OpenLimit`.
- Public URL must be constructed using the same rules as the Links table display.
- Passwords and password hashes must never be included in QR payload, modal data attributes, logs or test diagnostics.

## State transitions

None. QR generation is read-only.

The following values must remain unchanged after modal/image requests:

- `ChatLink.Identifier`
- `ChatLink.IsActive`
- `ChatLink.OpenCount`
- `ChatLink.OpenLimit`
- `ChatLink.PasswordProtected`
- `ChatLink.PasswordHash`
- `LinkSendAttempts`
- quota usage records

## Database impact

No Database project objects, EF entities, migrations, schema diff, backfill or remote DB sync are required.
