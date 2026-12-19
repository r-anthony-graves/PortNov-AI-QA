# Data Model: ChatWebApp bot opening message

## Existing entities

- `ChatTemplate`
  - `DialogInitiator`: determines whether bot or client starts the conversation.
  - `OpeningMessage`: configured first bot message.
- `ChatSession`
  - Existing public session record; no new fields.
- `ChatMessage`
  - Existing transcript record used for ChatWebApp, Portal Sessions and AI prompt history.

## New persistence invariant

For a newly created session:

- If `ChatTemplate.DialogInitiator == DialogInitiator.Bot` and `OpeningMessage` is not blank:
  - create exactly one `ChatMessage`;
  - `SenderRole = ChatMessageSenderRole.Assistant`;
  - `SequenceNumber = 1`;
  - `Body = OpeningMessage.Trim()`;
  - `Status = ChatMessageStatus.SystemGenerated`;
  - `CreatedUtc = session.StartedUtc`.
- Otherwise:
  - no initial `ChatMessage` is created.

## Schema impact

- EF model changes: none.
- Database project changes: none.
- Backfill: not required; this fix applies to newly created sessions.
