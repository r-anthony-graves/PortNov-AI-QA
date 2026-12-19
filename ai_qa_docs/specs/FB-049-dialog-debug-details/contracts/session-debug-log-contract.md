# Contract: Chat Session Debug Log

## The Domain

The contract describes what data is stored in the persistent session debug log and how it is displayed in the read-only Debug Panel on `ChatSessions/Details`.

## Capture eligibility

Debug entry is allowed only if:

1. Chat session exists.
2. The session has owner login/email..
3. `IServiceDebugPanelAccess.IsEnabledForLogin(ownerLoginOrEmail)` returns `true` for the current `ServiceDebugPanel__LoginPattern`.

If the condition is not met, the component must not write debug entry and must not build a heavy debug payload.

## View eligibility

Debug Panel visible payload is only available if:

1. The current authenticated user is the owner of this Chat Session.
2. The current user's login/email also corresponds to `ServiceDebugPanel__LoginPattern`.

If the condition is not met, the session details page continues to work without debug payload. It is permissible not to showThe panel is completely or show an empty restricted state with no details, depending on the existing page conventions.

## Event categories

| Category | When you write. | Minimum payload |
|----------|---------------|-----------------|
| `ConversationMessage` | Persisted user/assistant/server-visible message | role, title, message text or summary, related message id |
| `LlmRequest` | Before the LiteLLM/provider call | provider, model, system prompt, user message, transcript/context summary, request metadata |
| `LlmResponse` | After completion of streaming or failure | status, full raw provider output, token usage if available |
| `StructuredExtraction` | In `SimplePromptStructuredDataCollector` | extraction prompt, raw output, parsed JSON, merge result, missing/invalid fields |
| `AppointmentDraft` | In `AppointmentDraftService` | appointment prompt, raw output, parsed candidate, validation/merge details |
| `CalendarDecision` | In `CalendarAppointmentCoordinator` | deterministic decision, validation blockers, duplicate/availability/confirmation result, booking outcome |
| `DeterministicDecision` | For other deterministic server-authored decisions | inputs summary, decision reason, resulting action |
| `Error` | Safe diagnostic error | component, stage, sanitized error, related ids |

## LLM payload contract

For each LLM call, including internal extraction calls:

- Save system prompt, user message and relevant transcript/context
- Save provider/model/request metadata without auth headers
- Save full raw provider output after redaction
- If JSON parsing is performed over raw output, save parse status and parsed details.
- If the provider call ended in an error, save sanitized error and available partial output if it is already received.

## Deterministic component contract

A component should write an entry when it makes a meaningful decision affecting the dialogue.

- skip/reason for structured extraction
- parsed values and merge diff for structured fields
- appointment draft parse/merge/validation status;
- calendar booking validation blocks: missing required data, service mismatch, duplicate, availability, confirmation required;
- server-authored reply reason;
- Successful booking id/status without secrets.

`DetailsJson` must be a valid JSON object, suitable for pretty-print in UI.

## Redaction contract

Before saving, remove or replace the placeholder:

- `Authorization`, `X-API-Key`, bearer/basic tokens;
- LiteLLM/OpenAI/provider API keys;
- connection strings/password-like fragments;
- cookie/session identifiers;
- stack traces if they carry paths/secrets over and above necessity.

Redaction should not become a preview truncation. Raw provider output is stored in its entirety, except for secret redaction.

## UI contract

Debug Panel:

- It is located on the Chat Session Details page.
- read-only;
- Does not use live SignalR/polling;
- shows entries ordered by `SequenceNumber`;
- visually distinguishes category/severity/component;
- long `ContentText`, `RawProviderOutput`, `DetailsJson` shows in bounded scrollable/collapsible code-like blocks;
- does not break the existing Transcript/Operator/Summary/Collected fields/Attachments layout;
- Displays the empty state for the authorized user if entries are not available.

## Failure contract

Debug logging failure:

- Do not interrupt user chat flow;
- Log in Serilog as sanitized warning/error;
- It does not repeat indefinitely and does not create noisy loops.
- It does not reveal secrets in user-visible UI.
