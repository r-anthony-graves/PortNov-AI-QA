# Contract: Opening Message Transcript

## Fresh bot-initiated session

Given an active `ChatLink` whose `ChatTemplate` has `DialogInitiator.Bot` and a non-empty `OpeningMessage`, when ChatWebApp resolves the public link without an existing session token, the returned `ChatSessionEntryResult` must:

- have `State = "chat"`;
- include `SessionId`;
- include one transcript item/message for the opening text;
- persist that message as sequence `1`;
- render the text in `.chat-transcript` on the first response.

## Existing session reload

Given the same browser session token, when ChatWebApp resolves the link again, the returned transcript must contain exactly one copy of the opening message.

## Client-initiated session

Given a template with `DialogInitiator.Client`, when ChatWebApp creates a fresh session, the transcript remains empty and the existing empty prompt is rendered.
