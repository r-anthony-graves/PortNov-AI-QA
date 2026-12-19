# bugfix specification: FIX-033 Support chat debug panel diagnostics

**Feature Branch**: `FIX-033-support-chat-debug-panel`
**Created.**: 2026-06-14
**Status**: Complete
**Input description**: "It didn't help, still `What is the secret phrase?` -> `I don't have access to the necessary tools...`, add diagnostics to the Debug Panel so you can check."

## Purpose and boundaries

- **Purpose of the user script**: The owner of the Portal must see in the existing footer Debug Panel sanitized diagnostics for support chat request/response path to test endpoint/model/key-source/tools/current-page without revealing secrets.
- **Outside the region**: Do not change the RAG payload semantics, system prompt, vector store, LiteLLM route, chat UI layout or business logic of the model's response.
- **User roles affected**: an authorized debug user whose login/email is authorized by `ServiceDebugPanel__LoginPattern`.
- **BRD compliance**: `docs/Product.Name-BRD.md`, support/RAG troubleshooting for MVP assistance.
- **backlog correspondence**: associated with 'ZFB-046: RAG support bot'; a separate bugfix `FIX-033`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-033`, status closed on 2026-06-14, source report is owner-visible support chat answer that still says tools are unavailable after `Bot__ApiKey`.
- **Git workflow**: Dedicated branch `FIX-033-support-chat-debug-panel` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: runtime diagnostics fit FB-038 observability scope and do not add new persistent data.

## Current defect

- **Observable behavior**: support chat answer says the bot lacks access to necessary tools, while Debug Panel does not show enough support-chat runtime metadata to tell which endpoint/model/key-source/tools/current-page path was used.
- **Expected behaviour**: after a support chat message, Debug Panel shows sanitized support-chat diagnostics for request preparation and provider completion/failure.
- **Reproducibility**: reproducible when asking `What is the secret phrase?` in support chat with current runtime configuration.
- **Influence on the user/business**: RAG issue cannot be diagnosed from Portal without external LiteLLM logs or exposing secrets.
- **Probable area of failure**: `Portal/Services/SupportChat/SupportChatStreamingService.cs` currently logs structured server events but does not emit FB-038 runtime debug messages.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-033-support-chat-debug-panel.cs`, filter `FullyQualifiedName~FIX_033_support_chat_debug_panel`, should fail before production change because Debug Panel lacks `Support chat provider request prepared`.

## UI, navigation and coordination

- **Pages affected**: existing `/Chats` support chat and existing footer Debug Panel.
- **Shapes affected**: existing support chat message form only.
- **Affected tables/lists**: existing Debug Panel runtime messages list.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Owner explicitly requested Debug Panel diagnostics.
- **Selected and agreed decision**: reuse existing FB-038 footer Debug Panel and live in-memory message sink.
- **UILib reference examples**: not applicable; no new UI pattern, existing Debug Panel component remains unchanged.
- **Component style**: existing `_Footer.cshtml` view component, Bootstrap labels/buttons and Font Awesome terminal/copy icons remain unchanged.
- **Portal UI Conventions**: existing notification/tabs/confirmation patterns not changed.

## User scenarios and verification

### User Story 1 - Runtime diagnostics for support chat (Priority: P1)

A Debug user sends a message to support chat and opens Debug Panel. The panel shows request preparation details and final provider result/failure details.

**Why is this a priority?**: this is the fastest way to diagnose whether Portal is using `Bot__ApiKey`, correct LiteLLM endpoint, model `support`, `file_search`, `pgvector-local`, and current page context.

**Independent verification**: UI test sends a support chat message on `/Chats`, opens Debug Panel, and waits for `Support chat provider request prepared` with key/source/tool/vector-store metadata.

**Acceptance scenarios**:

1. **Dano.** Debug Panel is enabled for current user, ** when** user sends a support chat message, **then** Debug Panel shows `Support chat request accepted` and `Support chat provider request prepared`.
2. **Dano.** provider returns a normal answer, ** when** stream completes, **then** Debug Panel shows `Support chat provider response completed` with token/assistant length and safe preview.
3. **Dano.** provider fails or configuration is missing, ** when** support chat handles the error, ** Then** Debug Panel shows sanitized warning details with code/status and no secrets.

### Border cases

- Debug Panel disabled by login pattern should still suppress messages.
- Missing or blank API key should show `hasApiKey=false` and safe key-source metadata, not the key value.
- Debug messages must not include raw user prompt, raw current page HTML, bearer token, or full provider payload.
- Provider stream can be pending or fail; request-prepared diagnostic must still appear before waiting for provider response.

## Requirements

### Functional requirements

- **FR-001: Support chat MUST emit runtime Debug Panel message when a valid support message is accepted.
- **FR-002**: Support chat MUST emit request-prepared diagnostic before calling LiteLLM with endpoint, model, API-key source, `hasApiKey`, messages count, tool type and vector store ids.
- **FR-003: Support chat MUST emit completion diagnostic with token count, assistant length and capped assistant preview.
- **FR-004**: Support chat MUST emit warning diagnostic for invalid/missing provider configuration, provider failures, stream interruptions and empty provider responses.
- **FR-005**: Diagnostics MUST use existing FB-038 in-memory `IServiceDebugMessageSink` and SignalR live updates.

### Authorization and security

- **AUTH-001**: Debug messages visible only through existing `ServiceDebugPanel__LoginPattern` access.
- **AUTH-002**: Existing support chat POST antiforgery and authorization remain unchanged.
- **AUTH-003**: No API key, bearer token, raw user prompt, raw current page HTML or raw provider payload may be stored in debug messages.

### Data and models

- **Substances**: no persisted business entities.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: not applicable.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: no new variables; uses existing `ServiceDebugPanel__LoginPattern`, `Bot__BaseUrl`, `Bot__Model`, `Bot__ApiKey`.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: existing Serilog support-chat events remain; Debug Panel receives sanitized runtime messages under source `SupportChat`.
- **Runtime service debug panel**: used; source `SupportChat`, levels Info/Warning, runtime-only in-memory storage, live SignalR updates via existing FB-038 hub, no DB persistence.
- **User errors**: existing support chat user-facing errors unchanged.
- **Developer/operational errors**: Debug Panel shows enough sanitized metadata to distinguish missing key, wrong key source, wrong endpoint/model, missing tools/vector store and provider stream failure.

## Criteria for success

- **SC-001**: Pre-fix UI test fails because support-chat diagnostics are absent from Debug Panel.
- **SC-002**: Post-fix UI test passes and shows `Support chat provider request prepared` with `apiKeySource`, `file_search`, `pgvector-local`, `currentPageSanitizedLength`.
- **SC-003**: Backend tests prove debug messages are emitted and do not contain API key, raw user prompt or raw current-page secret.
- **SC-004**: No Database/EF schema changes and no new tracked secret values.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB046"|FullyQualifiedName~FIX033|FullyQualifiedName~LiteLlmConfigurationTests"`.
- **UI checks**: `Portal.UiTests/FIX-033-support-chat-debug-panel.cs`, nearest `/Chats` + Debug Panel trace.
- **Pre-fix UI Verification for Bugfix**: run `FullyQualifiedName~FIX_033_support_chat_debug_panel`; expected fail on absent support-chat Debug Panel message.
- **Post-fix UI Verification for Bugfix**: rerun same test; expected pass.
- **Git branch/commit for bugfix**: final commit on `FIX-033-support-chat-debug-panel`, message `fix(FIX-033): support-chat-debug-panel`.
- **Launching UI tests**: standard `/Chats` readiness and compose fallback flow.
- **Testing `.env.example`**: no new env variables; no changes expected.
- **Database checks**: schema/data changes not applicable.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- `BotOptions.ApiKeySource` is safe to expose as a variable name such as `Bot__ApiKey` or `LiteLlm__ApiKey`.
- Assistant preview is capped and reflects text already visible to the current user in support chat.
