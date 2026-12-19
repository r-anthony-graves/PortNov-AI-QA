# Contract: ChatWebApp Abandoned Entry

## Entry Resolution

When ChatWebApp resolves an existing session by link and session token:

```text
session.Status == AbandonedPlaceholder
```

Return:

```text
State:        abandoned
Page title: Failed to enter the chat room
ErrorMessage: safe explanation that chat is no longer available
Messages:     empty
Transcript:   empty
```

The existing session must not be reactivated and a new session must not be automatically created.

## UI Rendering

For `ChatPageViewModel.State == "abandoned"`:

- `IsUnavailable` returns true.
- Browser `<title>` is 'Unable to enter the chat'.
- Main heading is "I failed to enter the chat".
- A safe explanatory message is rendered in the existing unavailable-state panel.
- The page does not render:
  - transcript
  - message composer
  - upload/attachment controls
  - message stream form
  - initial question stream trigger

The page may reuse existing ChatWebApp unavailable-state layout/CSS and must not introduce a new frontend framework or external dependency.

## Message POST

Handler:

```text
POST /{identifier}?handler=Message
```

If the resolved session is abandoned:

- response renders the abandoned unavailable page/state;
- no client message is inserted;
- `LastActivityUtc` is not updated;
- session remains `AbandonedPlaceholder`;
- orchestration/assistant streaming is not invoked.

## Attachment POST

Handler:

```text
POST /{identifier}?handler=Attachment
```

If the resolved session is abandoned:

- response renders abandoned state or JSON failure depending on request type;
- no attachment is inserted;
- no realtime attachment notification is sent;
- session remains `AbandonedPlaceholder`.

JSON failure must use a safe message and must not expose owner/template internals.

## Message Stream POST

Handler:

```text
POST /{identifier}?handler=MessageStream
```

If the resolved session is abandoned:

- return an SSE error event with a safe message;
- do not call chat orchestration streaming;
- do not create messages;
- do not update `LastActivityUtc`.

## Initial Question Stream POST

Handler:

```text
POST /{identifier}?handler=InitialQuestionStream
```

If the resolved session is abandoned:

- return an SSE error event with a safe message;
- do not call initial question streaming;
- do not update `LastActivityUtc`.

## Security

- Existing session token/hash validation remains mandatory.
- No owner data, transcript body, attachment names/content, hidden prompt details or structured data are exposed on the abandoned page.
- Logs use safe session/link ids and reason code `abandoned`.

## Test Contract

Feature-specific UI tests must verify:

- old link for abandoned session shows 'Unable to log in to chat'
- transcript/composer/upload controls are absent;
- direct message and attachment attempts are rejected safely;
- no layout overlap on desktop and mobile viewports;
- tests use `Portal.UiTests/UiBrowserLauncher.cs`.
