# Contract: ChatWebApp Streaming UI

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Purpose

Define public chat UI states for FB-008. The existing public link route remains the entry point.

## States

### Ready

The session is active and the composer is enabled.

Expected UI:

- Transcript is visible.
- Composer is enabled.
- No provider details are shown.

### Sending

The client message submit request is in flight.

Expected UI:

- Composer prevents duplicate submit.
- Client text is preserved until accepted.
- Recoverable failure returns the text to editable state.

### Streaming

Backend accepted the message and is relaying AI tokens.

Expected UI:

- A single assistant bubble appears before full response completion.
- Tokens/chunks append to that bubble in received order.
- Composer remains disabled unless implementation explicitly supports queued messages later.
- Scroll behavior keeps latest streamed text visible on mobile.

### Finalized

Backend sent final completion event.

Expected UI:

- Assistant bubble becomes final.
- Composer is re-enabled if session is still awaiting client.
- If session is completed, composer is disabled and completion message is visible.

### Validation Guidance

AI/backend asks the client to correct or provide a required value.

Expected UI:

- Guidance appears as normal assistant text.
- The client can reply in the same composer.

### Completed

All applicable required fields have been processed.

Expected UI:

- Completion message appears.
- Composer is disabled or replaced by final state.
- Refresh keeps final transcript.

### Provider Error

LiteLLM or backend provider path failed before useful stream completion.

Expected UI:

- Safe recoverable error text.
- Retry action or re-enable composer according to implementation.
- No stack trace/provider URL/key.

### Interrupted Stream

Backend stream breaks after some tokens but before final completion.

Expected UI:

- Partial assistant bubble is marked interrupted or discarded according to implementation.
- It must not look like a finalized assistant answer.
- Retry action is available.

## Accessibility/Layout Expectations

- Mobile viewport around 390x844 keeps composer visible and latest text readable.
- Streaming text must not resize layout in a way that hides controls.
- Buttons and retry actions are keyboard reachable where applicable.
- Text does not overlap prior/subsequent transcript items.
