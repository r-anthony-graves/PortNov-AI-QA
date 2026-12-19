# UI Contract: ChatWebApp Public Link

## Scope

Public `ChatWebApp` experience for `FB-007`: open link, password gate, mobile chat UI, message submit and transcript refresh. Portal authenticated UI is not changed.

## Routes

| Route | Method | Auth | Purpose |
|-------|--------|------|---------|
| `/{identifier}` | GET | Public | Resolve public link and render unavailable, password gate or chat state |
| `/{identifier}` | POST `Password` handler | Public + antiforgery | Verify password for protected link |
| `/{identifier}` | POST `Message` handler | Public + antiforgery | Append client message and static acknowledgement |

Razor Pages may implement handler names as `?handler=Password` and `?handler=Message` or equivalent route-safe handlers.

## Page states

| State | Trigger | UI |
|-------|---------|----|
| `notFound` | Unknown server/identifier or safe not-found | Public unavailable message |
| `inactive` | Link inactive before session start | Public unavailable message |
| `limitReached` | Link exhausted before session start | Public unavailable message |
| `error` | Recoverable resolver/session failure | Retry-friendly public error |
| `passwordGate` | Protected link without passed gate | Password input, Submit, inline error area |
| `chat` | Active session | Header/title, transcript, single-line composer, Send button |
| `blocked` | Existing session blocked after link deactivation or limit | Transcript readable, composer disabled, safe unavailable message |

## Password gate form

Fields:

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `Password` | password input | Yes | Non-empty; server-side verification |

Actions:

- Primary: Submit password.
- Secondary: none in MVP.

Errors:

- Invalid password: inline message, no details about expected password.
- Unavailable link after submit: show safe unavailable state.
- Technical failure: retry-friendly generic error.

## Chat composer

Fields:

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `Message` | single-line text input | Yes | Trimmed non-empty, max length from DB setting |

Actions:

- Primary: Send button.
- Keyboard: Enter submits.
- Client-side UI should disable duplicate submit while request is pending; server remains authoritative.

Post-submit behavior:

- Accepted message appears in transcript.
- Static system acknowledgement appears after accepted client message.
- Input clears after success.
- Empty/too-long message shows recoverable inline error and keeps session active.

## Mobile layout requirements

- First target viewport: mobile portrait around 390x844.
- Composer remains visible and does not overlap transcript.
- Last message scrolls into view after send/refresh.
- Text wraps inside message bubbles; no viewport-width font scaling.
- No new frontend framework or build pipeline.

## Privacy

The public UI must not display owner id, internal template prompt, required field definitions, password metadata, raw session token or exception details.
