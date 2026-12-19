# Research: ChatWebApp message scroll

## Decisions

- **Layout containment**: `.chat-shell` must have `height: 100dvh` and `overflow: hidden`; on desktop, height takes into account the external padding`calc(100dvh - 48px)`. `min-height` leaves the grid the right to grow on the content, which results in page-level scroll.
- **Transcript scroll**: `.chat-transcript` remains the only element with `overflow-y: auto`; `overscroll-behavior: contain` prevents the page from scrolling when it reaches the transcript edge.
- **Edge spacing**: Remove `body` padding on mobile, reduce header/composer/transcript padding; desktop frame retains moderate outer padding.
- **Bubbles**: Use WhatsApp-like palette: common background `#efeae2`, outgoing/client `#d9fdd3`, incoming/system `#ffffff`, operator `#fff3cd`; add asymmetric border radius and small CSS tail via pseudo-elements.
- **Test strategy**: Playwright opens a real ChatWebApp page, then adds a long transcript to the DOM. This checks CSS-regression without depending on LLM/provider and a large number of database seed messages.

## Alternatives

- JS-resize workaround rejected: CSS layout must be stable without runtime measurement.
- `position: sticky` for header/composer is rejected as the main mechanism: fixed-height grid is simpler and does not break the keyboard/viewport stream.
