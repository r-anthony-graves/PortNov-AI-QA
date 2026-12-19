# Research: RAG support bot

## Decision: Dedicated support-chat streaming service, not `ChatOrchestrationService`

**Rationale**: `ChatOrchestrationService` is intentionally coupled to public chat sessions, persisted transcript, quota usage, AI runs, structured data and completion state. Support chat in FB-046 is runtime-only, authenticated Portal-only and must not create chat-session records. A dedicated `Portal/Services/SupportChat` boundary keeps this feature small while reusing proven LiteLLM streaming/SSE patterns.

**Alternatives considered**:

- Reuse `ChatOrchestrationService` directly - rejected because it would introduce unwanted DB persistence/quota/session behavior.
- Browser calls LiteLLM directly - rejected because API key, system prompt, RAG controls and current_page sanitization must be server-owned.

## Decision: Portal streams support events to the widget via POST + `text/event-stream`

**Rationale**: Clarification selected token streaming now. Existing `ChatOrchestrationController` already uses `text/event-stream`; using the same pattern avoids SignalR or new infrastructure. POST is required because support-chat must submit message, bounded history, `current_page` and antiforgery token.

**Alternatives considered**:

- Wait for full completion and return JSON - rejected by clarification.
- SignalR - rejected as unnecessary for one request/response stream and because no cross-client realtime state is needed.
- `EventSource` GET - rejected because the request body is too large and contains POST-only antiforgery-protected data.

## Decision: `Bot__BaseUrl` and `Bot__Model` are support-specific bootstrap settings

**Rationale**: The owner specified real endpoint `http://192.168.0.234:4000` and model `Bot__Model=support`. `Bot__BaseUrl` allows future separation while falling back to existing `LiteLlm__BaseUrl` when unset. `LiteLlm__ApiKey` remains the server-side secret boundary.

**Alternatives considered**:

- Use only `LiteLlm__BaseUrl`/`LiteLlm__Model` - rejected because support bot needs a separate future override and model must be `support`.
- Add `Bot__ApiKey` now - rejected because no separate secret was requested and it would increase configuration burden.

## Decision: OpenAI-compatible request includes `stream=true`, `model`, `messages`, `tools` and `current_page`

**Rationale**: User requirements mandate model `support`, RAG via `file_search`/`pgvector-local`, and `current_page`. Streaming requires `stream=true` and incremental parsing of `data:` lines until `[DONE]`.

**Alternatives considered**:

- Put `current_page` only inside system prompt - rejected because the requirement names a separate `current_page` parameter.
- Use a generic retrieval abstraction - rejected as overbuilt for this feature; LiteLLM-compatible endpoint is already the chosen integration.

## Decision: Client and server both sanitize and bound `current_page`

**Rationale**: The browser can cheaply clone DOM and strip obvious sensitive elements before POST, but server must not trust client-side sanitization. Client and server both enforce a max 65,536-character `current_page` after sanitization/truncation, remove or mask secret-like inputs, and log only lengths/truncation metadata.

**Alternatives considered**:

- Send raw `document.documentElement.outerHTML` - rejected because it may include antiforgery tokens, hidden values, scripts/styles and PII-heavy content.
- Send only URL/title - rejected because the owner asked for HTML current page context and RAG answers benefit from visible labels/forms.

## Decision: No persistence for messages, current_page or provider payloads

**Rationale**: FB-045 explicitly scoped support-chat history to current page-session; FB-046 extends response source but does not add transcript retention. Avoiding persistence reduces privacy risk from HTML snapshots and support questions.

**Alternatives considered**:

- Persist support transcript for later operator handoff - rejected as out of scope.
- Browser localStorage/sessionStorage - rejected because current page-session only is the existing contract.

## Decision: Integration tests against real endpoint are optional and environment-gated

**Rationale**: `http://192.168.0.234:4000` may be reachable only in a local/private network and may require `LiteLlm__ApiKey`. Default tests should use fake handlers/providers; optional smoke can be gated by `RUN_SUPPORT_BOT_INTEGRATION=true`.

**Alternatives considered**:

- Require real endpoint in all tests - rejected because CI/local development would become brittle.
- Skip integration smoke entirely - rejected because the feature depends on an external OpenAI-compatible contract and needs an opt-in verification path.
