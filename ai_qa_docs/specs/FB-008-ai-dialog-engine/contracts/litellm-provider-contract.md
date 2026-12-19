# Contract: LiteLLM Provider Boundary

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Purpose

Define how the backend module talks to LiteLLM for FB-008 implementation and integration testing.

## Runtime Settings

| Setting | Source | Dev/Test Value |
|---------|--------|----------------|
| Provider base URL | DB-backed provider/runtime setting | `litellm.corp.ltaresearch.com` |
| Model | DB-backed provider/runtime setting | `llama3` |
| Streaming required | DB-backed runtime setting | `true` |
| API key | Local secret/environment only | Provided outside tracked files |

## Secret Boundary

- The API key is never stored in tracked markdown, source code, appsettings, Database seed/settings or UI.
- The API key is never logged.
- Missing/invalid API key is a safe provider configuration error.
- Test documentation may name the environment variable/user-secret key, but not the raw secret value.

## Provider Request Requirements

Backend sends:

- system prompt from template;
- bounded transcript context;
- required field and branch-rule context needed for the next answer;
- model `llama3`;
- streaming enabled.

Backend must not send:

- link password/password hash;
- provider secrets;
- owner private details not needed for conversation;
- raw internal exception/debug details.

## Provider Response Requirements

Backend consumes streamed chunks/tokens and relays safe display text to `ChatWebApp`.

Final response processing:

- Assemble final assistant text.
- Persist finalized assistant `ChatMessage`.
- Extract candidate field values.
- Validate values server-side.
- Update field state, branch state and completion state.

Interrupted response processing:

- Record AI run as interrupted.
- Do not persist partial text as finalized answer unless stored with an explicit interrupted/partial state.
- Return recoverable interrupted state to `ChatWebApp`.

## Integration Test Expectations

- Test runs only when local secret/environment API key is present.
- It verifies streamed token/chunk delivery, final completion event and no raw key in logs/tracked files.
- If network/provider is unavailable, record integration test as skipped or failed according to test category, while unit tests with fake provider still cover orchestration behavior.
