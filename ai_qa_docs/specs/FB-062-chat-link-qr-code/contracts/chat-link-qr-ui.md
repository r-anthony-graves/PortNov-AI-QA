# UI Contract: Chat Link QR Code

## Location

Page: `Chat Templates -> Edit -> Links`

Existing tab, table and navigation remain unchanged.

## Actions column

For each eligible active link:

- render a compact `btn btn-white btn-xs` or visually compatible action button in the existing `Actions` cell;
- use Font Awesome QR-like icon if available in the installed set, otherwise a stable icon such as `fa-qrcode`/`fa-barcode` depending on local Font Awesome support;
- provide accessible text via `aria-label="QR code"` and/or tooltip/title;
- set a data attribute with modal URL, for example `data-qr-url`.

For inactive or limit-reached links:

- render disabled QR action or omit the clickable action consistently with existing disabled `Send link` behavior;
- do not allow modal/image route calls from normal UI.

## Modal preview

The modal follows the existing `Send link` modal pattern:

- loaded into a host element inside `_LinksTab.cshtml`;
- opened by feature JS after successful GET;
- uses Bootstrap modal markup and Portal/INSPINIA visual conventions;
- contains QR preview image with fixed/responsive dimensions so text and buttons do not shift layout;
- contains a read-only input with the exact public URL;
- provides `Copy link` action;
- provides `Download PNG` action;
- provides `Close` action.

## Copy/download behavior

- `Copy link` copies the public URL from the read-only input to the clipboard.
- On copy success, show Portal notification `info`.
- On copy failure, show Portal notification `error` and leave modal open.
- `Download PNG` uses the authorized image endpoint with download semantics.

## Error behavior

- If modal HTML cannot be loaded, show Portal notification `error` such as `QR code could not be opened.`
- If image preview fails to load, keep modal visible and show an inline recoverable error.
- No native `alert`/`confirm` should be used.

## Responsive and accessibility expectations

- Desktop viewport: actions remain aligned in the existing table.
- Mobile/tablet viewport: modal must not create horizontal document overflow.
- Modal close button, Esc and backdrop behavior follow Bootstrap modal defaults.
- Primary actions are keyboard reachable.
- QR preview must include alt text describing that it represents the chat link URL.
