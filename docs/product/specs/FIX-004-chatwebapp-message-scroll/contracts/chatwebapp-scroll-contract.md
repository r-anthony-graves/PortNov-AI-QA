# Contract: ChatWebApp scroll and bubbles

## Layout invariants

- The document root must not become vertically scrollable in mobile chat state when transcript content exceeds viewport height.
- `.chat-transcript` must be vertically scrollable when messages exceed its visible height.
- `.chat-header` and `.chat-composer` must remain visible inside the viewport.
- Horizontal overflow must not appear at 390px width.

## Visual invariants

- Client messages are right-aligned and use a WhatsApp-like light green background.
- System/assistant messages are left-aligned and use a white incoming bubble.
- Bubbles use asymmetric rounded corners and a small tail.
- Attachments inherit bubble layout without breaking status icons or filename wrapping.
