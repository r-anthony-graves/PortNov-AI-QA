# Contract: ChatWebApp Attachment Message UI

## Purpose

The end client sees attachment upload as an element of the ChatWebApp message list, not as legacy text under the composer.

## Existing Page

`GET /{identifier}` renders `ChatWebApp/Pages/Link.cshtml`.

## Persisted Transcript Contract

When a public chat session has successful attachments:

- session entry resolution returns enough data to render attachment items in `data-chat-transcript`;
- each successful attachment item displays sanitized filename;
- each successful attachment item displays attached-file icon and green success status;
- reload of `/{identifier}` keeps successful attachment items visible;
- failed local upload attempts do not need to survive reload.

## Upload Interaction Contract

Route shape remains:

```text
POST /{identifier}?handler=Attachment
multipart/form-data field: AttachmentInput.File
session token cookie: existing ChatWebApp session flow
antiforgery: existing Razor form token
```

Progressive-enhanced browser behavior:

1. User selects a file through the existing `Attach file` control.
2. ChatWebApp appends an attachment item to `data-chat-transcript` immediately.
3. Item displays filename, attached-file icon and pending status.
4. Message input and Send button remain enabled if the chat is active.
5. Browser sends upload using `fetch` when available.
6. Accepted response updates the same item to green success status.
7. Rejected/failed response updates the same item to red failed status and safe message.
8. Legacy `Uploaded [filename]` under the composer is not rendered.

Non-JS fallback:

- normal form POST may reload the page;
- legacy success status under composer must still be absent;
- successful upload appears in the transcript after reload.

## Response Shape for Enhanced Upload

Implementation may return JSON for enhanced requests, using a safe shape equivalent to:

```json
{
  "accepted": true,
  "attachmentId": "00000000-0000-0000-0000-000000000000",
  "displayFileName": "resume.pdf",
  "safeMessage": null
}
```

Rejected response:

```json
{
  "accepted": false,
  "attachmentId": null,
  "displayFileName": "resume.pdf",
  "safeMessage": "This file type is not supported."
}
```

The response must not include storage paths, object keys, stack traces, provider details or secrets.

## UI Semantics

- Pending status: circular status indicator, accessible label equivalent to `Uploading`.
- Success status: circular green check indicator, accessible label equivalent to `Uploaded`.
- Failed status: circular red exclamation indicator, accessible label equivalent to `Upload failed`.
- Safe error message appears within the failed attachment item, not as a composer-wide legacy status.
- Long filenames must not cause horizontal scroll on 390px viewport.

## Playwright Assertions

Feature-specific UI tests in `Portal.UiTests/FB-025-chat-attachment-messages.cs` should verify:

- successful upload creates inline attachment item and no `Uploaded [filename]` composer text;
- reload keeps the successful item visible;
- failed upload shows red status and safe server message;
- pending upload does not disable text input/send;
- three sequential uploads keep separate items and statuses;
- mobile viewport 390px has no horizontal overflow.
