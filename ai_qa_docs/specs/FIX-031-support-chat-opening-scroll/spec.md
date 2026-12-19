# FIX-031 Support chat opening message and scroll

**Feature Branch**: `FIX-031-support-chat-opening-scroll`
**Created.**: 2026-06-14
**Status**: Draft
**Input description**: "Add the initial message to chat: Need help? Ask your question or leave feedback. I can alsoCreate a support ticket and escalate it to our helpdesk team. Make automatic scrolling at the end of the chat, if there is alreadyThere are many messages and as messages are added.

## Purpose and boundaries

- **Purpose of the user script**: The authorized user, when opening the floating technical support chat, immediately sees a clear hint and always gets to the latest messages.
- **Outside the region**: Do not implement the creation of a helpdesk ticket on the backend, operator inbox, new backend endpoints, DB persistence or changes to the LiteLLM/RAG contract.
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP technical support/user assistance.
- **backlog correspondence**: associated with `ZFB-045: Technical Support Chat and FB-046: RAG Support Bot; a separate bugfix `FIX-031`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-031`, status open, source of report - owner request for opening message and bottom autoscroll.
- **Git workflow**: Dedicated branch `FIX-031-support-chat-opening-scroll` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: The fix improves consistent support widget UX without extending the backend scope.

## Current defect

- **Observable behavior**: Empty support chat opens without an initial prompt; with a large restored history or new messages, the user may not find himself at the last message.
- **Expected behaviour**: A blank support chat shows the initial support bubble with exact consistent text; after opening, restoring history and adding messages, the message container is scrolled to the end.
- **Reproducibility**: Always for empty chat; potentially for a long story when recovering in a hidden panel and for dynamically adding messages.
- **Influence on the user/business**: The user does not receive an explicit prompt to action and may miss the last lines in the current correspondence.
- **Probable area of failure**: `Portal/wwwroot/js/script.js` support chat widget initialization, session history restore and message append scrolling.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-031-support-chat-opening-scroll.cs`, filter `FullyQualifiedName~FIX_031_support_chat_opening_scroll`, expected fail before implementation because opening support message is absent.

## UI, navigation and coordination

- **Pages affected**: all authenticated Portal pages rendering `_SupportChatWidget`.
- **Shapes affected**: existing support chat form; no form layout change.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: preserve existing floating lower-left widget; add a non-persisted opening support message for empty chat and reliable bottom scroll on open/restore/append.
- **UILib reference examples**: `UILib/chat_view.html` small-chat remains the reference; no new UI component or framework.
- **Component style**: existing INSPINIA/Bootstrap/Font Awesome support chat markup/classes unchanged.
- **Portal UI Conventions**: notifications/tabs/confirmation dialog not applicable.

## User scenarios and verification

### User Story 1 - Opening guidance is visible (Priority: P1)

The user opens support chat without previous correspondence and immediately sees the initial message with a suggestion to ask a question, leave feedback or escalate the appeal to helpdesk.

**Why is this a priority?**: Without the initial text, the empty widget appears silent and does not guide the user.

**Independent verification**: Playwright UI test clears `sessionStorage`, opens widget and asserts exact opening text is visible as a support message.

**Acceptance scenarios**:

1. **Dano.** Authorized user without support chat history, ** when** he opens widget, ** then** sees exact text `Need help? Ask your question or leave feedback. I can also create a support ticket and escalate it to our helpdesk team.`
2. **Dano.** The user sends the first message ** when ** `HistoryJson` is built ** then ** opening guidance ** does not contaminate the model transcript as a user/bot replica.

### User Story 2 - Chat stays at the latest message (Priority: P1)

The user opens a chat with a long story or receives a new message and sees the end of the correspondence without manual scrolling.

**Why is this a priority?**: Support chat should show the latest line, especially after the story is restored.

**Independent verification**: Playwright UI test seeds many `sessionStorage` messages, reloads `/Chats`, opens widget and asserts the messages container is at bottom; then sends a new message and asserts the container remains at bottom.

**Acceptance scenarios**:

1. **Dano.** In the current user session there is a long story ** when** the user opens support chat, **then** the last recovered message is visible and the container is scrolled down.
2. **Dano.** support chat is open, ** when ** user/support messages or streaming tokens are added, ** then** the message container remains at the end of the correspondence.

### Border cases

- Opening message should appear only when there are no restored/stored messages in the DOM.
- Opening message should not be saved into `sessionStorage` and should not be included in `HistoryJson`.
- Storage failures remain non-blocking as in FIX-030.

## Requirements

### Functional requirements

- **FR-001**: Empty support chat MUST show exact opening message: `Need help? Ask your question or leave feedback. I can also create a support ticket and escalate it to our helpdesk team.`
- **FR-002**: Opening message MUST be rendered as support-side chat bubble, but excluded from persisted session history and model `HistoryJson`.
- **FR-003**: Support chat MUST scroll messages container to bottom when the panel opens.
- **FR-004**: Support chat MUST scroll to bottom after restoring a bounded session transcript.
- **FR-005: Support chat MUST keep bottom scroll as user/support messages and streaming tokens are appended.
- **FR-006**: Existing validation, submit, SSE streaming, current page capture and session history restore behavior MUST remain intact.

### Authorization and security

- **AUTH-001**: The widget remains available only to authenticated users through `_SupportChatWidget`.
- **AUTH-002**: Existing support chat POST/anti-forgery behavior unchanged.
- **AUTH-003**: No new Identity roles, policies or server-side transcript storage.

### Data and models

- **Substances**: no persisted business entities.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: not applicable.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: No new variables/secrets.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: no new server logs required.
- **Runtime service debug panel**: Not used.
- **User errors**: existing support chat validation/network errors unchanged.
- **Developer/operational errors**: UI regression captures missing opening message and bottom-scroll diagnostics; no raw transcript logging.

## Criteria for success

- **SC-001**: Pre-fix UI test fails because the agreed opening message is not rendered.
- **SC-002**: Post-fix UI test passes and confirms opening message plus bottom-scroll after restored history and newly appended messages.
- **SC-003**: Adjacent `FB-045`/`FB-046` support chat UI checks remain green with updated opening-message expectations.
- **SC-004**: `dotnet build Portal/Portal.csproj --no-restore` passes; no Database/schema/config changes are required.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: not required; no server-side code or contracts changed.
- **UI checks**: add `Portal.UiTests/FIX-031-support-chat-opening-scroll.cs`, filter `FullyQualifiedName~FIX_031_support_chat_opening_scroll`; update/rerun relevant `FB-045`/`FB-046` UI checks because shared widget expectations change.
- **Pre-fix UI Verification for Bugfix**: run new FIX-031 UI test before production change; expected fail at opening-message assertion.
- **Post-fix UI Verification for Bugfix**: same filter must pass after JS change; adjacent support chat filters should pass.
- **Git branch/commit for bugfix**: final commit on `FIX-031-support-chat-opening-scroll`, message `fix(FIX-031): support-chat-opening-scroll`.
- **Launching UI tests**: standard `/Chats` readiness and compose/local fallback flow.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: schema/data changes not applicable.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- “Initial message” is a local widget guidance bubble, not a model response and not a persistent transcript item.
- The agreed helpdesk-ticket wording is acceptable as user-facing copy even though backend ticket creation is out of scope for this fix.
- Reliable bottom scroll can be implemented client-side without replacing the existing small-chat layout.
