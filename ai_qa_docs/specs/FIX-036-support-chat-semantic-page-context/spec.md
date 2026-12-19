# Bugfix specification: FIX-036 Support chat semantic page context

**Feature Branch**: `FIX-036-support-chat-semantic-page-context`
**Created.**: 2026-06-14
**Status**: Complete
**Input description**: “Let’s implement option 3, follow the fix process, and add the ability to view outgoing/incoming messages in the debug panel.”

## Purpose and boundaries

- **Purpose of the user script**: The debug user should return the current-page context to the support-chat RAG path without raw HTML noise and see which provider messages left LiteLLM and what came back.
- **Outside the region**: Do not change LiteLLM endpoint/model/API key/tools/vector store, do not add a separate support page, do not enter operator inbox or DB persistence for Debug Panel.
- **User roles affected**: an authorized debug user whose login/email is authorized by `ServiceDebugPanel__LoginPattern`.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP support/RAG troubleshooting.
- **backlog correspondence**: associated with `FB-046` and `FB-038`; a separate bugfix `FIX-036`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-036`, status closed, source - owner request after FIX-035 confirmed raw page context noise.
- **Git workflow**: Dedicated branch `FIX-036-support-chat-semantic-page-context` created before changing the spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: diagnostic refinement for existing MVP support bot; no new product surface.

## Current defect

- **Observable behavior**: After FIX-035 support-chat RAG works, but the model no longer gets a useful current-page context; Debug Panel shows metadata, but does not let you see outgoing/incoming provider messages.
- **Expected behaviour**: support-chat transmits bounded semantic snapshot to the current page as a low-noise provider system block, and Debug Panel shows sanitized outgoing provider messages and incoming assistant message/preview.
- **Reproducibility**: Replayed when sending a message from floating support chat to `/Chats`.
- **Influence on the user/business**: without page context, the bot is worse at answering questions about the current screen; without payload trace owner can not diagnose prompt/RAG behavior.
- **Probable area of failure**: `Portal/wwwroot/js/script.js` current page capture, `SupportChatStreamingService.BuildProviderRequest`, Debug Panel detail limits/rendering.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-036-support-chat-semantic-page-context.cs`, filter `FullyQualifiedName~FIX_036_support_chat_semantic_page_context`, should drop to production change without `outgoingMessages`, `incomingMessage` and semantic context flags/details.

## UI, navigation and coordination

- **Pages affected**: existing `/Chats` floating support chat and footer Debug Panel.
- **Shapes affected**: existing support chat message form.
- **Affected tables/lists**: existing Debug Panel runtime messages list.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the owner chose option 3.
- **Selected and agreed decision**: Debug Panel details area receives readable multiline values for provider payload snippets; no new modal/page/control.
- **UILib reference examples**: not required; the existing Portal Debug Panel pattern is used, no new navigation/UI pattern is added.
- **Component style**: existing INSPINIA/Bootstrap footer Debug Panel, Font Awesome action buttons unchanged.
- **Portal UI Conventions: notifications/confirmation/tabs does not apply; Debug Panel remains runtime-only footer component.

## User scenarios and verification

### User Story 1 - Semantic current page context (Priority: P1)

The Debug user sends the question to support chat, and the provider request contains a compact semantic snapshot of the current page instead of raw HTML.

**Why is this a priority?**: This brings back a useful screen context without the noise that RAG retrieval broke.

**Independent verification**: backend request-shape test verifies page semantic system block contains headings/buttons/table text and excludes raw HTML/scripts/hidden secrets.

**Acceptance scenarios**:

1. **Dano.** The current page contains visible heading/button/table row and hidden/script/style secrets, ** when ** support-chat request is being built,Provider `messages` include one semantic current-page system block with visible UI facts and without rawHTML/secrets.ZZ
2. **Dano.** no useful page context is available, ** when** support-chat request is built, ** then** provider request still works with RAG tools and no raw HTML fallback.

### User history 2 - Provider payload trace in Debug Panel (Priority: P1)

Debug users open the Debug Panel and see bounded outgoing provider messages and incoming assistant response for the support-chat call.

**Why is this a priority?**: owner can diagnose prompt/RAG behavior without accessing LiteLLM server traces.

**Independent verification**: UI test sends a support-chat message and verifies Debug Panel includes `outgoingMessages`, `incomingMessage`, semantic page context flags and no secrets/API keys.

**Acceptance scenarios**:

1. **Dano.** support-chat message accepted, ** when** provider request prepared diagnostic appears, **then** Debug Panel displays outgoing provider messages with semantic page context and tools metadata.
2. **Dano.** provider response completes, ** when** completion diagnostic appears, **then** Debug Panel displays incoming assistant message/preview without API keys.

### Border cases

- Hidden/password/token fields, scripts, styles, Debug Panel and support-chat UI must not become page context.
- Long pages/messages are truncated with explicit bounded diagnostics.
- Raw full HTML must not be sent to LiteLLM provider messages or top-level `current_page`.
- Debug Panel remains available only to configured debug login pattern and remains runtime-only.

## Requirements

### Functional requirements

- **FR-001**: Browser-side current-page capture MUST build semantic snapshot from visible headings, breadcrumbs/nav labels, buttons/links, form labels, visible validation text and table headings/rows.
- **FR-002**: Support-chat provider request MUST include semantic current-page context as a bounded system message and continue omitting top-level `current_page`.
- **FR-003**: Semantic page context MUST exclude raw HTML tags, scripts, styles, hidden/password/token fields, support chat widget and Debug Panel content.
- **FR-004**: Debug Panel MUST show bounded sanitized `outgoingMessages` for provider request and `incomingMessage` for provider response completion/failure paths where available.
- **FR-005**: Debug Panel MUST preserve endpoint/model/tools/vector store/api-key-source metadata without exposing API key values.

### Authorization and security

- **AUTH-001**: Existing support chat auth and antiforgery remain unchanged.
- **AUTH-002**: Debug diagnostics remain visible only through existing `ServiceDebugPanel__LoginPattern`.
- **AUTH-003**: No API keys, tokens, raw hidden inputs, raw scripts/styles or raw full page HTML may be stored in Debug Panel.

### Data and models

- **Substances**: no persisted business entities.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: not applicable.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: no new variables.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: existing support-chat events remain; no raw prompt/page payloads in Serilog.
- **Runtime service debug panel**: used; request-prepared/completion/failure diagnostics include sanitized bounded outgoing/incoming message snippets, provider page-context flags, semantic snapshot lengths and remain runtime-only.
- **User errors**: unchanged.
- **Developer/operational errors**: Debug Panel differentiates browser semantic snapshot length, provider context inclusion and outgoing/incoming provider message snippets.

## Criteria for success

- **SC-001**: Pre-fix UI test fails because Debug Panel does not show outgoing/incoming provider messages and semantic page context is not sent.
- **SC-002**: Post-fix UI test passes and shows semantic current-page context in outgoing messages plus incoming assistant response.
- **SC-003**: Backend tests prove provider request includes semantic page system message, excludes raw HTML/secrets and still omits top-level `current_page`.
- **SC-004**: No Database/EF schema changes and no tracked secret values.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB046"|FullyQualifiedName~FIX036|FullyQualifiedName~FIX035|FullyQualifiedName~FIX033|FullyQualifiedName~FB038"`.
- **UI checks**: `Portal.UiTests/FIX-036-support-chat-semantic-page-context.cs`, `/Chats` + Debug Panel request-prepared/completed trace.
- **Pre-fix UI Verification for Bugfix**: run `FullyQualifiedName~FIX_036_support_chat_semantic_page_context`; expected fail on absent semantic context/outgoing/incoming message diagnostics.
- **Post-fix UI Verification for Bugfix**: rerun same test; expected pass.
- **Git branch/commit for bugfix**: final commit on `FIX-036-support-chat-semantic-page-context`, message `fix(FIX-036): support-chat-semantic-page-context`.
- **Launching UI tests**: standard `/Chats` readiness and compose fallback flow.
- **Testing `.env.example`**: no new env variables; no changes expected.
- **Database checks**: schema/data changes not applicable.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Semantic snapshot is allowed to include visible text from the current Portal page, because it is already user-visible to the authenticated owner and remains bounded/debug-visible only in configured Debug Panel.
- Raw full HTML remains out of provider prompt unless a future owner-approved debug mode is added.
