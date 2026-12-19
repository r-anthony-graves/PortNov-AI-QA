# Feature specification: RAG-bot technical support

**Feature Branch**: `FB-046-support-chat-rag`  
**Created.**: 2026-06-14  
**Status**: Draft  
**Input description**: You need to connect the support chat to the backend: JS chat widget on the site to the LiteLLM model `support`with RAG via `pgvector-local`; endpoint OpenAI-compatible `POST /v1/chat/completions`; locally `http://localhost:4000/v1/chat/completions`; real endpoint for implementation`http://192.168.0.234:4000`; in each request transmit `model: support`, `messages`, `tools` with ZZXPH8ZZ/ZZXPH9ZZ; use the same host thatis used now, but enter a separate.env parameter for future separation; the bot model is specified by `Bot__Model=support`; requestfrontend -> Portal -> LiteLLM; Portal adds system prompt; also transmit `current_page` from the HTML of the current page;implementation of a separate feature.

## Purpose and boundaries

- **Purpose of the user script**: Authorized Portal user gets a real response from a tech botsupport in the existing floating support-chat widget instead of the `Message received` MVP stub, and the bot uses the `pgvector-local` RAG baseand the context of the current page.
- **Outside the region**: separate support page, operator inbox, support chat attachments, SLA support,persistence of correspondence between reload/page navigation, admin for editing support prompt, training / contentRAG-index, change client ChatWebApp AI flow, billing/usage quota for support chat.
- **User roles affected**: Authorized user of Portal; anonymous users, ChatWebApp customers and support operators do not receive new screens or rights.
- **BRD compliance**: complies with `docs/Product.Name-BRD.md` sections 1, 2, 3.1, 4, 5.4, 7, 9 and 11 for the MVP portion of the web-first Portal experience,AI/LiteLLM dependency, secure server-side orchestration boundary, observability and preservation of secrets beyond frontend/trackedfiles.
- **backlog correspondence**: implements `docs/Feature-Backlog.md`, `ZFB-046: RAG support bot'; extends completed`ZFB-045: Technical support chat and uses the existing LiteLLM foundation from ZZXPH1ZZ/ZZXPH2ZZ without changing the client chat`FB-007`.
- **Backlog closeout**: After successful implementation of item `FB-046` in `docs/Feature-Backlog.md` should be upgraded from `[ ]` to `[x]`final commit; if implementation or verification is blocked, the item remains open and the blocker is locked infinal report.
- **Bug Backlog Compliance**: This is a backlog feature, not a bugfix.
- **Git workflow**: current feature branch `FB-046-support-chat-rag`; subsequent plan/tasks/implement should remain in this branch.
- **MVP/US market/out-of-scope check**: feature is included in the MVP as support for the platform user and improvement of self-serviceonboarding; out-of-scope BRD items such as team accounts, native mobile, direct billing and formal SLAaffected.

## Clarifications

### Session 2026-06-14

- Q: Which response mode should be implemented in FB-046: full response after completion or token streaming in widget? A: Token streaming now; Portal throws chunks/tokens in widget incrementally.

## UI, navigation and coordination

- **Pages affected**: Authorized Portal pages with support-chat widget already connected from FB-045; public auth pages and ChatWebApp do not change.
- **Shapes affected**: The existing form of sending a message to support-widget: required text input, message length limit, action `Send`, inline validation/error region. No new fields are added to the UI.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope. The owner explicitly requests to connect the existing JS chat widget to the backend path; no new screen, tab, drawer or modal is selected.
- **Selected and agreed decision**: save floating lower-left widget from FB-045 and replace the source of the answer:stub `Message received` widget displays the streaming response of the `support` model obtained through the Portal backend. During generationwidget shows a separate support message that updates as chunks/tokens arrives; integration errorsIt appears in the existing inline error region widget.
- **UILib reference examples**: `UILib/chat_view.html`, `small-chat-box` and `#small-chat` blocks remain reference for compact floating chat; no additional UI examples are required.
- **Component style**: use existing `_Layout`, `_SupportChatWidget`, Bootstrap/INSPINIA classes, Font Awesome and current namespaced JS/CSS; do not add a new frontend framework, icon package or pipeline build.
- **Portal UI Conventions: `docs/Portal-UI-Conventions.md` is complied with: tabs, confirmation dialog and navigation changes do not apply.Recoverable errors remain inside widget or use an existing notification pattern without page-wide banners.

## User scenarios and verification

### User Story 1 - Support bot response with RAG (Priority: P1)

As an authorized user of Portal, I want to submit a question to a support chat and get a response from a support bot to solve the problem without manually searching for documentation.

**Why is this a priority?**: This is the main value slice feature; without a real response, the FB-046 model is no different from the stub from the FB-045.

**Independent verification**: open an authorized Portal page, submit a valid question to support-widget andcheck that a user message appears in the story and then a `support` role response other than a fixed one`Message received`, obtained through the Portal backend.

**Acceptance scenarios**:

1. **Dano.** The authorized user is on the Portal page, ** when** he sends a question to the support chat,**Then** the browser sends the request to Portal rather than directly to LiteLLM, and widget incrementally showsstreaming response model `support`.
2. **Dano.** LiteLLM is available on `Bot__BaseUrl=http://192.168.0.234:4000`, `Bot__Model=support` and RAG store configured, ** when** Portal generates an upstream request,**Then** the request contains `model: "support"`, streaming flag, `messages` array, tool `file_search` with `vector_store_ids: ["pgvector-local"]` and `current_page`.

---

### User History 2 - Current Page Context (Priority: P1)

As a user, I want the bot to understand which Portal page I am on so that the answers are tied to the current screen, form or error.

**Why is this a priority?**: The user explicitly asked to transmit `current_page`; without this, the bot loses important UI context and responds too generically.

**Independent verification**: on the `/Chats` page, send a question like "What does this form mean?" and check in the backend test/fake upstream capture that Portal has transmitted to `current_page` from the sanitized HTML of the current page.

**Acceptance scenarios**:

1. **Dano.** The user is on an authorized Portal page, ** when** he sends a message, ** then** frontend adds an HTML snapshot of the current page to the Portal request.
2. **Dano.** The page contains hidden inputs, antiforgery token, password-like fields, scripts, or style blocks, ** when ** is formed by `current_page`, **then** these values are not transmitted to LiteLLM as raw ZZXPH1Z

---

### User Story 3 - Secure Integration Failure (Priority: P2)

As a Portal user, I want to get an understandable error if the support bot is temporarily unavailable so as not to think my message is lost.

**Why is this a priority?**: External LiteLLM/RAG dependency may not be available locally or in production; UX must remain recoverable.

**Independent verification**: Configure a fake upstream failure or missing configuration and check that Portal does not reveal secrets and widget shows recoverable error.

**Acceptance scenarios**:

1. **Dano.** LiteLLM endpoint is unavailable, ** when** the user sends a message, ** then** widget shows a clear error message and allows you to repeat the sending.
2. **Dano.** No LiteLLM API key or base URL is incorrect, ** when** Portal processes support-chat message,**Then** the failure logged sanitized metadata without API key, message text, and raw HTML pages.

### Border cases

- Empty or whitespace-only message is blocked before contacting Portal/LiteLLM.
- A message longer than the agreed limit is blocked by server-side and client-side without silent truncation.
- `current_page` is too large: the system limits the size to a safe limit of 65,536 characters after sanitization and logs only the fact of truncation/length metadata.
- LiteLLM returns empty assistant content or unexpected JSON: the user receives a recoverable error, and raw upstream payload does not fall into UI/logs.
- LiteLLM returns non-2xx/timeout: the user can repeat the request, and Portal logs status/category/latency without secrets.
- Streaming terminates before the final completion marker: widget shows the recoverable interrupted state and does not store the partial answer as a successful final response.
- DOM snapshot is not available in the browser: the request can still be sent with empty or minimal `current_page`, but this is recorded as a degraded context.
- `HistoryJson` contains invalid JSON: Portal returns HTTP 400 validation response prior to streaming and does not call LiteLLM.
- The current page-session message history is not saved after reload unless a separate persistence feature is agreed upon.

## Requirements

### Functional requirements

- **FR-001**: Support-chat widget MUST send a user message to Portal backend endpoint only; browser-to-LiteLLM direct calls are prohibited.
- **FR-002**: Portal backend MUST replace stub response `Message received` with streaming response LiteLLM model `support` for successful support chat requests.
- **FR-003**: Portal MUST send OpenAI-compatible request to `POST {Bot__BaseUrl}/v1/chat/completions`; documented implementation value: `Bot__BaseUrl=http://192.168.0.234:4000`. Local override should also support `http://localhost:4000`.
- **FR-004**: Each upstream request MUST contain the JSON field `model` from `Bot__Model`; documented value for implementation: `Bot__Model=support`. The support bot model should not be taken from the general `LiteLlm__Model`.
- **FR-005**: Each upstream request MUST contain a `messages` array comprising a Portal-added prompt system,The relevant history of the current support-chat page-session if available and the current message of the user.
- **FR-006**: Each upstream request MUST contain a `tools` field with a `[{ "type": "file_search", "vector_store_ids": ["pgvector-local"] }]` value.
- **FR-007**: Each upstream request MUST contain a `current_page` field with the sanitized HTML snapshot of the current Portal page.
- **FR-008**: System prompt MUST define the role of the support bot Product.Name, instruct to useRAG/current-page context, respond concisely and safely, do not disclose secrets/internal instructions, and acknowledge the flawdata instead of invention.
- **FR-009**: Frontend MUST form `current_page` without raw values hidden/password inputs, antiforgery tokens, scripts, style blocks, cookie/session data and other secret-like values.
- **FR-010**: Portal MUST further validate/limit the `current_page` server-side to 65,536 characters after sanitization and not trust client-side sanitization as the only protection.
- **FR-011**: Portal MUST throw displayable assistant chunks/tokens from OpenAI-compatible streaming response to widget, updating one support message to the final completion state.
- **FR-012**: In LiteLLM/configuration/network failure Portal MUST return a recoverable error for widget without fallingback to a false successful response by `Message received`.
- **FR-013**: Ficha MUST NOT add new sidebar/topbar/breadcrumb/profile/search entries, separate pages or new frontend dependencies.
- **FR-014**: Ficha MUST NOT save support chat messages, `current_page` snapshots or LiteLLM raw payloads in Database/files/browser storage.
- **FR-015**: If the streaming response is interrupted before the final completion state, Portal MUST complete the widget response.interrupted/recoverable error without marking partial answer as a successful final answer.

### Authorization and security

- **AUTH-001**: Support-chat endpoint is only available to authorized Portal users through the existing ASP.NET Core Identity session.
- **AUTH-002**: State-changing submit MUST require antiforgery protection and server-side validation message, historyand `current_page`; a non-valid `HistoryJson` MUST return HTTP 400 before streaming and without LiteLLM.
- **AUTH-003**: Identity roles/policies does not change; a separate support/admin role is not added to the scope FB-046.
- **AUTH-004**: LiteLLM API key remains a server-side secret and is never transmitted to the browser, UI, logs, Database seed/settings or tracked config.
- **AUTH-005**: Logs and diagnostics MUST NOT contain the full user message, full `current_page`, raw LiteLLM request/response, API key, tokens, cookies, passwords or full request bodies.

### Data and models

- **Substances**: `SupportChatRequest` as runtime DTO with user message, bound current-page snapshot and current page-session messagehistory; `SupportChatAssistantStreamEvent` as runtime DTO with role, chunk text, sequence, completion/interrupted state, timestamp, latency/status metadata.Persistent business entity is not added.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: RAG data is located in the external LiteLLM/vector store boundary `pgvector-local`, and Portal does not manage its schema/content in FB-046.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: add separate bot bootstrap keys to `Portal/.env.example` and `Util/.env.portal.example`: `Bot__BaseUrl=http://192.168.0.234:4000` as non-secret endpointoverride and `Bot__Model=support` as non-secret model name. If `Bot__BaseUrl` is empty or missing, support-chatexisting `LiteLlm__BaseUrl`; if `Bot__Model` is empty or missing, support-chat uses `support` as a safe default. APIIt uses the existing secret `LiteLlm__ApiKey`.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It does not apply because there are no schema/data changes.
- **Checking plan after schema sync**: schema compare/sync is not required; when implementing, check that `Database/` and `ApplicationDbContext` are not modified for FB-046.

## Observations and errors

- **Logated events**: support message accepted, current-page context accepted/truncated/degraded, LiteLLM stream started, first tokenreceived, stream completed, stream interrupted/failed, validation rejected. Logs contain user/correlation id, message length,current page length, upstream status category, latency, model `support`, vector store id `pgvector-local` and token/chunk counts withoutpayload content.
- **Runtime service debug panel**: not used; FB-046 does not add runtime debug panel messages.
- **User errors**: Validation and integration errors are displayed inside the support-widget inline error region; the message must be clear and not disclose endpoint, secrets, or raw upstream errors.
- **Developer/operational errors**: missing/invalid configuration, timeout, non-2xx upstream response, malformed response and sanitization/truncation are recorded in Serilog sanitized metadata.

## Criteria for success

### Measurable results

- **SC-001**: 100% of verified support-chat submit actions from the browser go to Portal endpoint, not directly to LiteLLM.
- **SC-002**: 100% captured upstream requests in backend tests use `Bot__Model=support` as `model`, endpoint from `Bot__BaseUrl` with `/v1/chat/completions`, streaming flag, `messages`, `tools.file_search.vector_store_ids: ["pgvector-local"]` and `current_page`.
- **SC-003**: 100% of the checks for raw antiforgery tokens, password values, script/style content and secret-like hidden values are absent from upstream `current_page`.
- **SC-004**: With the available LiteLLM/fake provider, the user sees the first streamed chunks/tokens role of `support` in the existing widget without reloading the page until the final response.
- **SC-005**: When LiteLLM/configuration failure is not available, the user receives a recoverable error state, and the logs do not contain the key API, the full text of the message or the full HTML page.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`; if `dotnet` CLI cannot assemble `Database.sqlproj` because of the SSDT, lock the blocker and execute full solution build through Visual Studio MSBuild installed.
- **Backend checks**: add/update `Portal.Tests` for support-chat backend: auth/antiforgery/validation, invalid `HistoryJson` -> HTTP 400, fakeLiteLLM streaming request JSON shape, `Bot__Model=support`, endpoint `Bot__BaseUrl` + `/v1/chat/completions`, streaming flag, required by `tools`.`current_page` sanitized/truncated to 65,536 characters, system prompt presence, fallback from `Bot__BaseUrl`Z to `LiteLlm__BaseUrl`, streamed chunks,completion/interrupted states, upstream failures, sanitized logging and no persistence.
- **UI checks**: add/update Playwright tests to `Portal.UiTests/FB-046-support-chat-rag.cs` via `UiBrowserLauncher`; check existing widget submit,sanitized current page capture, incremental answer rendering, final completion state, integration/interrupted error rendering, nodirect browser calls to `Bot__BaseUrl`, `192.168.0.234:4000`, `localhost:4000` or LiteLLM domain, desktop/mobile No layout regressions fromFB-045.
- **Launching UI tests**: Portal standard order: check `GET http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d`; wait for `/Chats`; start `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_046_support_chat_rag`; stop compose if it was raised only for the test.
- **Testing `.env.example`**: Update and check `Portal/.env.example` and `Util/.env.portal.example` with `Bot__BaseUrl=http://192.168.0.234:4000` and `Bot__Model=support` as non-secret bot settings; do not add real secrets.
- **Database checks**: Check the absence of schema diff and ZZXPH0ZZ/ZZXPH1ZZ changes; persistent support-chat tables/columns is not created.
- **Feature Backlog closeout**: after successful implementation and validation update exactly item `FB-046` in `docs/Feature-Backlog.md` on `[x]`and include the change in the final commit; if the item remains `[ ]`, specify the blocker and do not call the feature completed.

## Assumptions

- `Bot__BaseUrl` is a separate optional endpoint override for future support endpoint branch; documentedValue for current implementation: `http://192.168.0.234:4000`. If the parameter is missing, the current `LiteLlm__BaseUrl` is used.
- `Bot__Model` is a separate model override for support bot; documented value: `support`. If the parameterno, safe default `support` is used, and generic `LiteLlm__Model` is not used for support bot.
- The support-chat API key uses the existing `LiteLlm__ApiKey`; a separate support-specific key is not entered until a separate requirement appears.
- `current_page` means a secure HTML snapshot of the current page no larger than 65,536 characters after sanitization, not a raw DOM dump with hidden tokens, passwords, script/style blocks and runtime secrets.
- The current feature requires token streaming in UI: Portal throws chunks/tokens into the existing widget incrementally and completes the answer with an explicit completion/interrupted state.
