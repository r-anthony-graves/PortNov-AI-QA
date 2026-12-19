# Contract: Quick Setup agent inference

## Configuration

`QuickSetupAgentSettingsResolver` resolves:

| Setting | Source | Required |
|---------|--------|----------|
| Base URL | existing `LiteLlm:BaseUrl` / `LiteLlm__BaseUrl` | Yes when inference is used |
| API key | existing `LiteLlm:ApiKey` / `LiteLlm__ApiKey` | Yes when inference is used |
| Model | `QuickSetupAgent:Model` / `QuickSetupAgent__Model`; fallback existing `LiteLlm:Model` / `LiteLlm__Model` | Yes |

Test/local env examples set:

```text
QuickSetupAgent__Model=gpt-oss:120b-cloud
```

No Quick Setup-specific base URL or API key is introduced.

## Request shape

Quick Setup sends a non-streaming LiteLLM-compatible chat completion request:

```json
{
  "model": "gpt-oss:120b-cloud",
  "stream": false,
  "messages": [
    {
      "role": "system",
      "content": "Quick Setup system prompt"
    },
    {
      "role": "user",
      "content": "serialized Quick Setup state and raw dialog"
    }
  ],
  "response_format": { "type": "json_object" }
}
```

If `response_format` is unsupported by the configured LiteLLM backend, parser still requires the assistant content to be a single JSON object and returns safe failure if it is not valid JSON.

## Prompt constraints

System prompt must instruct the model to:

- generate English user-facing assistant copy;
- ask concise follow-up questions only when custom-description information is insufficient;
- use active System Templates as examples of output quality/structure/style;
- never include owner-scoped User Templates;
- never expose internal prompt-engineering instructions, secrets, API keys or diagnostics;
- return only JSON matching the response schema;
- produce `SystemPrompt` compatible with the current simple prompt flow:

```text
### Dialog instructions ###
...

### Extraction rules ###
...
```

System Template examples are bounded by count/length to keep one request predictable. If catalog is empty/unavailable, the prompt uses built-in simple prompt constraints and records the catalog state in conversation metadata.

## Agent response schema

```json
{
  "phase": "ask_followup | request_calendar_name | ready_for_confirmation | failed",
  "assistantMessage": "English user-facing message",
  "followupQuestion": "optional concise question",
  "calendarIntentDetected": false,
  "calendarReason": "safe brief reason or null",
  "draftTemplate": {
    "title": "string <=160",
    "systemPrompt": "string with required markers",
    "dialogInitiator": "Bot | Client",
    "openingMessage": "string or null",
    "completionMessage": "string or null"
  },
  "setupSummary": {
    "sourceType": "CustomDescription",
    "title": "string",
    "willCreateCalendar": false,
    "calendarName": null,
    "defaultLink": {
      "identifierType": "Random",
      "usageMode": "Reusable",
      "openLimit": null,
      "passwordProtected": false
    },
    "confirmationText": "English summary shown before artifact creation"
  },
  "safeErrorCode": null
}
```

Validation rules:

- `assistantMessage` is required for every successful response.
- `draftTemplate` is required for `ready_for_confirmation`.
- `draftTemplate.title` is trimmed and max 160 chars.
- `draftTemplate.systemPrompt` must contain `### Dialog instructions ###` before `### Extraction rules ###`.
- `dialogInitiator` maps to existing `DialogInitiator` enum.
- `calendarIntentDetected=true` requires clear scheduling/booking/event language, not generic follow-up wording alone.
- `setupSummary` is required before `Confirm`.
- Parser never trusts artifact ids or owner ids from model output.

Failure behavior:

- Invalid JSON, missing required fields or invalid prompt markers produce a safe assistant error and mark/keep conversation recoverable.
- Raw invalid model content may be stored as assistant/raw body in the transcript for analysis, but logs must not duplicate the full body.
- Selected System Template flow does not require inference and therefore bypasses this contract except calendar intent detection may use deterministic logic.
