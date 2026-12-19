# Bugfix specification: FIX-030 Support chat session history

**Feature Branch**: `FIX-030-support-chat-session-history`  
**Created.**: 2026-06-14  
**Status**: Draft  
**Input description**: “Now that you’ve moved to any other page, the chat history disappears from the chat window; you need to keep the story within the user’s current session.”

## Purpose and boundaries

- **Purpose of the user script**: The authorized user conducts a dialog in the floating technical support chat and, after transitioning between the pages of the Portal, sees the history of the current user session.
- **Outside the region**: Do not add DB persistence, separate support page, operator inbox, attachments, cross-device/cross-browser history or perpetual storage.
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP technical support/user assistance.
- **backlog correspondence**: associated with `ZFB-045: Technical Support Chat and FB-046: RAG Support Bot.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-030`, status open, owner bug report about lost support chat history after navigation.
- **Git workflow**: Dedicated branch `FIX-030-support-chat-session-history` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: The fix saves the agreed support widget UX without extending the backend storage scope.

## Current defect

- **Observable behavior**: After sending a message and moving to another authorized page, the Portal support chat panel opens empty.
- **Expected behaviour**: Message history of the current browser/user session is restored when the next authorized page loads; the next message sends the restored history to `HistoryJson`.
- **Reproducibility**: Always with full-page navigation, because messages are stored only in the DOM of the current page.
- **Influence on the user/business**: The user loses the support context and the bot gets an incomplete history after navigation.
- **Probable area of failure**: `Portal/wwwroot/js/script.js` support chat widget state; if necessary, `_SupportChatWidget.cshtml` for user-scoped storage key.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-030-support-chat-session-history.cs`, filter `FullyQualifiedName~FIX_030_support_chat_session_history`, expected fail before implementation because restored message count/history after navigation is empty.

## UI, navigation and coordination

- **Pages affected**: all authenticated Portal pages rendering `_SupportChatWidget`.
- **Shapes affected**: existing support chat form; no visual/form layout changes.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: preserve existing floating widget; add current-session client-side history restoration.
- **UILib reference examples**: `UILib/chat_view.html` remains the existing reference from FB-045; no new UI component choice.
- **Component style**: existing INSPINIA/Bootstrap/Font Awesome classes unchanged.
- **Portal UI Conventions**: notifications/tabs/confirmation dialog not applicable.

## User scenarios and verification

### Session history survives navigation (Priority: P1)

The user sends a message to support chat, receives a response, goes to another Portal page and opens support chat again. The widget shows previous reports of the current session.

**Why is this a priority?**: The support bot loses context after normal navigation.

**Independent verification**: Playwright UI test sends a message, navigates to another Portal page, reopens the widget, asserts the messages are restored, then sends a second message and checks `HistoryJson` includes the restored transcript.

**Acceptance scenarios**:

1. **Dano.** The user sent a message and received a support reply, ** when** he goes to another authorized page, ** then** support chat panel after opening shows both lines.
2. **Dano.** history recovered after navigation, ** when** the user sends the next message, **then** `HistoryJson` contains recovered user/support messages.
3. **Dano.** The user is in a new browser session or storage is not available, ** when ** support chat opens, ** then ** the widget remains error-free and without backend persistence requirement.

## Requirements

### Functional requirements

- **FR-001**: Support chat MUST save completed messages from the current browser/user session to client-side session storage.
- **FR-002**: Support chat MUST recover saved messages when downloading any authorized Portal page where the widget is rendered.
- **FR-003**: The restored history MUST participate in the existing `HistoryJson` for the next post.
- **FR-004**: History MUST be bound by number of messages and length of text so as not to inflate browser storage.
- **FR-005**: If session storage is unavailable or damaged, the widget MUST degrade safely: do not fall and continue to send new messages.
- **FR-006**: History MUST be scoped to the current authenticated user key, so that after logout/login another user does not show someone else’s story in the same browser session.

### Authorization and security

- **AUTH-001**: The widget remains available only to authenticated users via `_SupportChatWidget`.
- **AUTH-002**: Existing support chat POST/anti-forgery behavior unchanged.
- **AUTH-003**: Identity APIs unchanged; user id may be used only as non-secret storage scope, not logged.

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

- **Logated events**: no new server logs required; client-side storage failures remain silent to keep chat usable.
- **Runtime service debug panel**: Not used.
- **User errors**: existing support chat errors unchanged.
- **Developer/operational errors**: UI regression catches navigation/session history loss; no raw transcript logging.

## Criteria for success

- **SC-001**: Pre-fix UI test reproduces lost history after navigation.
- **SC-002**: Post-fix UI test passes and confirms restored history is included in `HistoryJson`.
- **SC-003**: Existing support chat streaming/current page tests remain green; no Database/schema/config changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: not required for storage-only frontend fix; run focused support chat backend tests if touched.
- **UI checks**: `Portal.UiTests/FIX-030-support-chat-session-history.cs`, filter `FullyQualifiedName~FIX_030_support_chat_session_history`; rerun relevant `FB-045`/`FB-046` UI filters if needed.
- **Pre-fix UI Verification for Bugfix**: expected fail before JS/Razor production change.
- **Post-fix UI Verification for Bugfix**: same filter must pass.
- **Git branch/commit for bugfix**: final commit on `FIX-030-support-chat-session-history`, message `fix(FIX-030): support-chat-session-history`.
- **Launching UI tests**: standard `/Chats` readiness and compose/local fallback flow.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: schema/data changes not applicable.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Means current browser tab/window session for the authenticated Portal user.
- Server-side transcript persistence remains out of scope for FB-045/FB-046.
- Session storage is acceptable because support chat history should clear when the browser session ends.
