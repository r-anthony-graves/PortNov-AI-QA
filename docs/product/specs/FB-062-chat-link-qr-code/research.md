# Research: FB-062 QR code for chat

## Decision: Generate QR server-side via `QRCoder`

**Rationale**: QR generation is deterministic application behavior for an existing Portal link. Server-side generation keeps the payload under owner-scope authorization, avoids exposing extra public client script, supports a simple image endpoint for preview/download, and does not require an external QR service.

**Alternatives considered**:

- External QR generation service: rejected because it would leak link payload to a third party, add configuration/secrets/network failure modes, and require `.env.example`/operational handling.
- Client-side QR JavaScript library: rejected because the project has no current QR library, it would add frontend assets and complicate validation of owner-scope image access.
- Hand-rolled QR encoder: rejected because QR encoding is a mature domain with edge cases; a focused library is lower risk.

## Decision: Modal preview loaded through existing Chats controller pattern

**Rationale**: The owner selected option A. The existing `Send link` flow already loads modal HTML via AJAX from `ChatsController`, injects it into a modal host, and displays Bootstrap modal UI within the Links tab. Reusing that pattern preserves context and avoids a new page or navigation item.

**Alternatives considered**:

- Direct PNG download: rejected by owner in favor of preview.
- Inline expansion under table row: rejected by owner and has higher responsive table risk.
- New page/view: rejected because QR is a local action on a single link, not a separate workflow.

## Decision: QR payload is exact current `PublicUrl`

**Rationale**: The feature goal is to generate a QR code for the existing chat link. The same URL already displayed in the Links table is the user-visible source of truth; using it avoids extra tracking URLs, new link states, or hidden redirects.

**Alternatives considered**:

- Separate tracking URL: rejected as out of scope because it changes analytics/tracking and link semantics.
- Embed password or metadata in QR payload: rejected for security; password-protected links must still require the existing password gate.

## Decision: Treat QR generation as read-only and transient

**Rationale**: QR code generation must not change open count, send attempts, quotas, activation state or link settings. A transient image endpoint avoids storing image bytes and avoids Database schema changes.

**Alternatives considered**:

- Store generated QR images in DB or file storage: rejected because there is no persistence requirement and it adds lifecycle/cache invalidation after regenerate.
- Record QR generation attempts: rejected for MVP because spec excludes QR analytics/tracking.

## Decision: Disable QR action for inactive or limit-reached links

**Rationale**: QR is a distribution action. Matching the existing disabled behavior of `Send link` prevents users from spreading links that are not suitable for clients. Server-side checks still reject direct endpoint calls for those states.

**Alternatives considered**:

- Allow QR for any historical link: rejected because it would conflict with user expectation around inactive/limit-reached states.
- Hide instead of disable: acceptable if layout demands it, but disabled state is preferred for clarity and consistent action density.

## Decision: Copy action copies the public URL; download action downloads QR PNG

**Rationale**: Browser image clipboard support varies, while copying the read-only URL is reliable and useful next to QR preview. Downloading PNG provides the actual QR asset for print/offline use.

**Alternatives considered**:

- Copy QR image to clipboard: optional enhancement only if implementation can support `ClipboardItem` cleanly with fallback; not required for MVP.
- Download SVG instead of PNG: rejected for MVP because PNG is easier to test and consume in common office/print workflows.
