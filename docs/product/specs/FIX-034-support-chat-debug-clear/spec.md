# bugfix specification: FIX-034 Support chat debug clear

**Feature Branch**: `FIX-034-support-chat-debug-clear`
**Created.**: 2026-06-14
**Status**: Complete
**Input description**: Add to Debug Panel a button to clean up chat history and remove the rule not to disclose secrets yet from system prompt.

## Purpose and boundaries

- **Purpose of the user script**: The debug user should quickly clear the current session history support chat from the Debug Panel and perform a clean RAG check without the influence of old model failures.
- **Outside the region**: Do not change LiteLLM endpoint/model/tools/vector store, backend storage, operator inbox, persistence correspondence or Debug Panel message retention.
- **User roles affected**: an authorized debug user whose login/email is authorized by `ServiceDebugPanel__LoginPattern`.
- **BRD compliance**: `docs/Product.Name-BRD.md`, troubleshooting technical support and MVP support bot.
- **backlog correspondence**: associated with `FB-045`, `FB-046` and `FB-038`; a separate bugfix `FIX-034`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-034`, status closed on 2026-06-14, source report is owner-visible RAG refusal after diagnostics showed correct Portal request path.
- **Git workflow**: Dedicated branch `FIX-034-support-chat-debug-clear` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: change is diagnostic-only and stays within existing support/debug surface.

## Current defect

- **Observable behavior**: support chat saves history in browser session, so repeat RAG checks are receivedOld refusal messages; Debug Panel doesn't clear this story. The system prompt also contains temporary problematicrule `Never reveal...`, which can block test phrase from RAG.
- **Expected behavior**: Debug Panel contains the `Clear chat history` button, which clears the current browser-session support history.chat and resets the widget to the opening message. Support prompt temporarily no longer includes the broad `Never reveal...`rule.
- **Reproducibility**: reproducible after several support-chat attempts asking `What is the secret phrase?`.
- **Influence on the user/business**: The owner cannot separate the RAG/tool problem from the history/prompt refusal behavior during troubleshooting.
- **Probable area of failure**: `Portal/wwwroot/js/script.js` support-chat sessionStorage handling and `Portal/Services/SupportChat/SupportChatPromptBuilder.cs`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-034-support-chat-debug-clear.cs`, filter `FullyQualifiedName~FIX_034_support_chat_debug_clear`, should fail before production change because Debug Panel has no clear-history button.

## UI, navigation and coordination

- **Pages affected**: existing authorized footer Debug Panel on `/Chats` and existing floating support chat widget.
- **Shapes affected**: Nope.
- **Affected tables/lists**: existing Debug Panel runtime messages list remains unchanged.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; owner explicitly requested a Debug Panel button.
- **Selected and agreed decision**: add compact Font Awesome button next to existing copy action in Debug Panel. Use existing Portal confirmation dialog and notification stack.
- **UILib reference examples**: `UILib/buttons.html` for compact icon buttons; `UILib/chat_view.html` as existing support-chat source reference; `UILib/modal_window.html`/`UILib/notifications.html` via project conventions for confirmation/notifications.
- **Component style**: existing `_Footer.cshtml`/`ServiceDebugPanel` ViewComponent, Bootstrap `btn btn-white btn-xs`, Font Awesome icon.
- **Portal UI Conventions**: confirmation dialog for irreversible-like clear action; notification stack for success/error feedback; no new UI framework.

## User scenarios and verification

### User History 1 - Clean History from Debug Panel (Priority: P1)

Debug user opens Debug Panel, clicks clear-history action, confirms action and support chat resets to a clean current-session state.

**Why is this a priority?**: clean RAG check must exclude old refusal messages from `HistoryJson`.

**Independent verification**: UI test seeds sessionStorage transcript, opens Debug Panel, clears history, verifies old messages disappear and next POST sends empty `HistoryJson`.

**Acceptance scenarios**:

1. **Dano.** support chat has restored session history, ** when** user confirms `Clear chat history` in Debug Panel, **then** chat history for current browser/user session is removed and the opening message is visible.
2. **Dano.** chat history was cleared, ** when** user sends the next support message, ** Then ** `HistoryJson` does not contain old user/support messages.

### User history 2 - Temporary prompt weakening (Priority: P1)

Support bot system prompt temporarily stops instructing the model to refuse all secret-like content, so RAG test phrase can be evaluated against retrieved knowledge.

**Why is this a priority?**: current broad guard can mask whether LiteLLM/RAG tool retrieval works.

**Independent verification**: backend test asserts the generated support-chat system prompt no longer contains the `Never reveal...` guard while existing sanitizer/debug no-secret checks still pass.

**Acceptance scenarios**:

1. **Dano.** support provider request is built, ** when** system prompt is generated, ** then** it does not contain the broad `Never reveal API keys...` sentence.
2. **Dano.** current page includes hidden sensitive fields, ** when** support request is built, ** then** sanitizer still strips those values before provider/debug diagnostics.

### Border cases

- Debug Panel hidden by login pattern should not expose the button.
- Clearing history should not clear Debug Panel runtime messages.
- Clearing history with no saved support transcript should be harmless.
- Browser storage failures should not break the chat widget.

## Requirements

### Functional requirements

- **FR-001**: Debug Panel MUST show a compact `Clear chat history` button for debug users.
- **FR-002**: The clear action MUST remove the current user's support-chat `sessionStorage` transcript and visible transcript messages, then restore the non-persisted opening message.
- FR-003: The next support-chat request after clear MUST send `HistoryJson` without the old transcript.
- **FR-004**: Support chat system prompt MUST temporarily omit the broad `Never reveal...` rule.

### Authorization and security

- **AUTH-001**: Button visibility follows existing Debug Panel access via `ServiceDebugPanel__LoginPattern`.
- **AUTH-002**: No backend state-changing route is added; action is client-side current-session only.
- **AUTH-003**: DOM sanitizer, provider payload secret stripping and Debug Panel no-secret diagnostics remain in place.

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

- **Logated events**: no new server log events required; action is client-only and user-visible via notification.
- **Runtime service debug panel**: existing panel used only as control surface; no new debug message persistence required.
- **User errors**: notification if support chat history cannot be cleared.
- **Developer/operational errors**: UI test verifies clear action and next request history boundary.

## Criteria for success

- **SC-001**: Pre-fix UI test fails because clear-history button is absent.
- **SC-002**: Post-fix UI test passes and proves old support-chat history is removed before the next request.
- **SC-003**: Backend prompt test passes and existing sanitizer/debug no-secret tests still pass.
- **SC-004**: No Database/EF schema changes and no tracked secret values.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB046"|FullyQualifiedName~FIX034|FullyQualifiedName~FIX033"`.
- **UI checks**: `Portal.UiTests/FIX-034-support-chat-debug-clear.cs`, `/Chats` + Debug Panel + support-chat history trace.
- **Pre-fix UI Verification for Bugfix**: run `FullyQualifiedName~FIX_034_support_chat_debug_clear`; expected fail on absent clear-history button.
- **Post-fix UI Verification for Bugfix**: rerun same test; expected pass.
- **Git branch/commit for bugfix**: final commit on `FIX-034-support-chat-debug-clear`, message `fix(FIX-034): support-chat-debug-clear`.
- **Launching UI tests**: standard `/Chats` readiness and compose fallback flow.
- **Testing `.env.example`**: no new env variables; no changes expected.
- **Database checks**: schema/data changes not applicable.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Temporary prompt relaxation is owner-approved for this debugging step and will be revisited after RAG behavior is confirmed.
- Clearing history means current browser/user `sessionStorage` only, not Debug Panel messages and not future server persistence.
