# Bugfix specification: FIX-035 Support chat disable page context

**Feature Branch**: `FIX-035-support-chat-disable-page-context`
**Created.**: 2026-06-14
**Status**: Complete
**Input description**: “RAG does not catch, try to temporarily disable the transfer of page content into context.”

## Purpose and boundaries

- **Purpose of the user script**: The debug user should check the RAG response path without the current-page HTML in the provider prompt/payload to see if the page context retrieval interferes with the `What is the secret phrase?` question.
- **Outside the region**: Do not change LiteLLM endpoint/model/API key/tools/vector store, support chat UI layout, history persistence, Debug Panel retention or RAG backend.
- **User roles affected**: an authorized debug user whose login/email is authorized by `ServiceDebugPanel__LoginPattern`.
- **BRD compliance**: `docs/Product.Name-BRD.md`, support/RAG troubleshooting for MVP assistance.
- **backlog correspondence**: associated with `FB-046` and `FB-038`; a separate bugfix `FIX-035`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-035`, status open, source report is owner-visible RAG refusal after history clear and prompt relaxation.
- **Git workflow**: Dedicated branch `FIX-035-support-chat-disable-page-context` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: diagnostic-only support/RAG troubleshooting; no new user-facing product workflow.

## Current defect

- **Observable behavior**: support chat still answers that it has no access to secret phrases after `Bot__ApiKey`, Debug Panel diagnostics, history clear and broad prompt-rule removal.
- **Expected behaviour**: for this diagnostic pass, support-chat provider request uses only support system prompt, chat history/current user message and RAG `file_search`; current page HTML is not sent in `messages` or top-level `current_page`.
- **Reproducibility**: reproducible by asking `What is the secret phrase?`.
- **Influence on the user/business**: owner cannot isolate whether RAG is failing because page context distracts or overrides retrieval behavior.
- **Probable area of failure**: `SupportChatStreamingService.BuildProviderRequest` currently injects current page as a system message and `current_page` payload field; `SupportChatPromptBuilder` references current_page context.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-035-support-chat-disable-page-context.cs`, filter `FullyQualifiedName~FIX_035_support_chat_disable_page_context`, should fail before production change because Debug Panel does not show disabled provider page context.

## UI, navigation and coordination

- **Pages affected**: existing `/Chats` support chat and footer Debug Panel.
- **Shapes affected**: existing support chat message form only.
- **Affected tables/lists**: existing Debug Panel runtime messages list.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Owner explicitly requested temporary diagnostic behavior.
- **Selected and agreed decision**: no new controls; existing Debug Panel diagnostics show provider page-context disabled state.
- **UILib reference examples**: not applicable; no new UI pattern.
- **Component style**: existing Debug Panel message rendering remains unchanged.
- **Portal UI Conventions**: not applicable; no new tabs/confirmation/notification.

## User scenarios and verification

### User history 1 - RAG without page context (Priority: P1)

Debug users send support-chat message and use Debug Panel to confirm that Portal did not send current HTML page to LiteLLM provider context.

**Why is this a priority?**: this isolates whether page HTML context is suppressing or distracting RAG retrieval.

**Independent verification**: UI test sends a support-chat message and verifies Debug Panel request-prepared details include `currentPageProviderContext=false`, `currentPageSystemBlock=false`, `currentPageTopLevel=false` while preserving tools/vector store metadata.

**Acceptance scenarios**:

1. **Dano.** browser sends current page HTML to Portal, ** when** support provider request is prepared, ** then** Debug Panel shows sanitized page length but `currentPageProviderContext=false`.
2. **Dano.** support provider request is serialized, ** when** payload is posted, **then** `messages` has no current-page system block and JSON omits `current_page`.

### Border cases

- Browser page snapshot can still be missing/degraded; provider request remains page-context-free.
- History is still included unless user clears it through FIX-034 action.
- Sanitizer must still strip sensitive DOM values before diagnostics/logging.
- Debug Panel must not expose raw page HTML or raw user prompt.

## Requirements

### Functional requirements

- **FR-001**: Support chat MUST temporarily omit current-page system message from provider `messages`.
- **FR-002**: Support chat MUST temporarily omit top-level `current_page` from serialized LiteLLM provider payload.
- **FR-003: Support chat system prompt MUST no longer instruct the model to use `current_page HTML context` while this diagnostic mode is active.
- **FR-004**: Debug Panel MUST show sanitized `currentPageSanitizedLength` plus explicit disabled provider-context flags.

### Authorization and security

- **AUTH-001**: Existing support chat auth and antiforgery remain unchanged.
- **AUTH-002**: Debug diagnostics remain visible only through existing `ServiceDebugPanel__LoginPattern`.
- **AUTH-003**: No API keys, tokens, raw prompt text or raw page HTML may be stored in Debug Panel.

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

- **Logated events**: existing support-chat events remain.
- **Runtime service debug panel**: used; request-prepared/completion/failure diagnostics include provider page-context flags and remain runtime-only.
- **User errors**: unchanged.
- **Developer/operational errors**: Debug Panel distinguishes browser snapshot length from actual provider context inclusion.

## Criteria for success

- **SC-001**: Pre-fix UI test fails because provider page context is still enabled or not explicitly disabled in Debug Panel.
- **SC-002**: Post-fix UI test passes and shows `currentPageProviderContext=false`, `currentPageSystemBlock=false`, `currentPageTopLevel=false`.
- **SC-003**: Backend tests prove provider request omits current-page system message and serialized JSON omits `current_page`.
- **SC-004**: No Database/EF schema changes and no new tracked secret values.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB046"|FullyQualifiedName~FIX035|FullyQualifiedName~FIX033|FullyQualifiedName~FIX034"`.
- **UI checks**: `Portal.UiTests/FIX-035-support-chat-disable-page-context.cs`, `/Chats` + Debug Panel request-prepared trace.
- **Pre-fix UI Verification for Bugfix**: run `FullyQualifiedName~FIX_035_support_chat_disable_page_context`; expected fail on current-page provider context still enabled/absent disabled flags.
- **Post-fix UI Verification for Bugfix**: rerun same test; expected pass.
- **Git branch/commit for bugfix**: final commit on `FIX-035-support-chat-disable-page-context`, message `fix(FIX-035): support-chat-disable-page-context`.
- **Launching UI tests**: standard `/Chats` readiness and compose fallback flow.
- **Testing `.env.example`**: no new env variables; no changes expected.
- **Database checks**: schema/data changes not applicable.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- This is a temporary diagnostic behavior requested by owner; page context can be restored or controlled by config in a later fix/feature after RAG behavior is understood.
