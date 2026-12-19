# Specification of the feature: Technical support chat

**Feature Branch**: `FB-045-support-chat-widget`  
**Created.**: 2026-06-06  
**Status**: Draft  
**Input description**: “A technical support chat component should be added. An example of a component is in UILib.small-chat. You need to build a component and implement a plug so that in response to the user message always output.Message received. In the future, a technical support bot with support for token streaming will be connected. Supplement:The component should be placed float in the lower left corner.

## Purpose and boundaries

- **Purpose of the user script**: an authorized Portal user can open a compact floating chatsupport from the Portal interface, send a question and immediately receive confirmation `Message received` to understand that the channelSupport is available.
- **Outside the region**: real integration with support bot, token streaming, storage of correspondence in the database, operatorinbox, SLA support, attachments, email/SMS/webhook notifications, communication with ChatWebApp client chat sessions, changes to the AI engineChatBy.Link.
- **User roles affected**: An authorized user of Portal; a future bot/support operator is referred to only as a post-MVP extension. Anonymous users and ChatWebApp end customers are not affected.
- **BRD compliance**: complies with `docs/Product.Name-BRD.md` sections 1, 2, 3.1, 4 and 7 for the convenience of an administrative web applicationPortal supports MVP users without installing applications and maintaining current security/observability boundaries.There is no direct separate BRD support section, so the feature is designed as UX-support enhancement for MVP.
- **backlog correspondence**: implements `docs/Feature-Backlog.md`, `ZFB-045: Technical Support Chat; adjacent to FB-001: Basis of Solution, but does not change the `FB-007` client chat and the `FB-011` hybrid mode.
- **Backlog closeout**: After successful implementation of item `FB-045` in `docs/Feature-Backlog.md` should be upgraded from `[ ]` to `[x]`final commit; if implementation or verification is blocked, the item remains open and the blocker is locked infinal report.
- **Bug Backlog Compliance**: This is a backlog feature, not a bugfix.
- **Git workflow**: current feature branch `FB-045-support-chat-widget`; subsequent plan/tasks/implement should remain in this branch.
- **ZMVP/US market/out-of-scope check**: the feature is included in the MVP for the US market as a built-in channel of assistance to the user of the platform;Out-of-scope BRD items such as team accounts, native mobile, direct billing and formal SLA are not affected.

## Clarifications

### Session 2026-06-06

- Q: Where should the support chat MVP stub be formed? A: Server-side authenticated endpoint returns ZZXPH0Z; no DB persistence, with ZZXPH1Z validation and sanitized logs.

## UI, navigation and coordination

- **Pages affected**: Authorized Portal pages using a common layout; public ChatWebApp, login/register/forgot-password pages and email templates do not change.
- **Shapes affected**: Support-widget form: one text field required after trimmaximum length of 1000 characters, primary action `Send`, inline validation for empty or too long text.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: No; no separate menu item or new support page is added.
- **UI alternatives that require harmonization**: Nope. The owner explicitly chose the floating placement in the lower left corner; the UILib default right-corner placement from the example adapts to the lower-left.
- **Selected and agreed decision**: small-chat launcher and open chat window are displayed on top of the page in the bottom leftcorner. In the collapsed state, you can see the button with the message icon; in the expanded state, you can see the technical support header.The history of the current page-session, the input field and the send button.
- **UILib reference examples**: `UILib/chat_view.html`, `small-chat-box` and `#small-chat` blocks as reference for compact floating chat; no other UI examples are required.
- **Component style**: use existing `_Layout`, `_Navigation`, `_TopNavbar`, `_Footer`, INSPINIA/Bootstrap classes and Font Awesome iconography; do not add a new UI framework, icon package or frontend pipeline.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` complied with: tabs and confirmation dialog do not apply; standard sending and responseare displayed inside the chat component, and unrecoverable UI/runtime errors can use existing notification stackwithout page-width banners.

## User scenarios and verification

### User History 1 - Sending a Support Message (Priority: P1)

As an authorized Portal user, I want to open a technical support chat and send a message to quickly receive confirmation that my request has been accepted.

**Why is this a priority?**: This is the main value slice feature; without sending a message, the component is only a decorative button.

**Independent verification**: open any authorized Portal page, open support-widget, send non-empty text, and check the display of the user's message and response to `Message received`.

**Acceptance scenarios**:

1. **Dano.** Authorized user is on the Portal page, ** when** he opens floating support chat,enters `Need help` and presses `Send`, **then ***** his message appears in the chat history and then the support response withthe exact text of `Message received`.
2. **Dano.** The user has entered a message with spaces around the text, ** when** he sends a message, ** then** the system sends trimmed content and does not create empty messages.

---

### User Story 2 - Unobtrusive floating component (Priority: P1)

As a Portal user, I want to see support access in the lower left corner without losing access to the main navigation and content of the page.

**Why is this a priority?**: support-widget is located on top of all pages and should not degrade the main working scenarios of the Portal.

**Independent verification**: Check collapsed and expanded states on desktop and mobile viewport: the launcher remains in the lower left corner, the text does not go beyond the boundaries, the component does not cover the critical navigation/actions.

**Acceptance scenarios**:

1. **Dano.** The user opened the Portal page with side navigation and main content, ** when** support-widget collapsed, **then** launcher is visible in the lower left corner of viewport and does not shift the layout of the page.
2. **Dano.** narrow mobile viewport, ** when** the user opens support-widget, ** then** the chat window stays inside the viewport, controls are available, and the text and send button are not superimposed on each other.

---

### User Story 3 - Ready for future support bot streaming (Priority: P2)

As a product owner, I want the MVP stub to use UI behavior compatible with a future tech bot.support and token streaming so that further integration does not require re-inventing the user component.

**Why is this a priority?**: The future replacement of the stub response to the streaming bot has already been announced by the owner, but should not expand the scope of the current MVP stub.

**Independent verification**: After sending a message, the user sees a separate support message with the final response state; the current stub does not mix user and support text in one block.

**Acceptance scenarios**:

1. **Dano.** The user has sent a message ** when** the system generates a response **then** the support response is displayeda separate message in the correct chronology and can be replaced by a future, gradually updated response without changeuser script.

### Border cases

- An empty or whitespace-only message is not sent and shows inline validation.
- A message longer than 1000 characters is blocked with an understandable error, without cropping silently.
- Fast resending does not create duplicate stub responses for one submit action.
- When you close and reopen widget within the current page-session, the visible history is not lost; after reload persistence is not promised.
- On desktop and mobile, widget does not cover sidebar/topbar controls, notification stack and primary page actions in a critical way.
- If the runtime/client error interferes with the sending of a stub response, the user sees the recoverable error state and can repeat the sending.

## Requirements

### Functional requirements

- **FR-001**: Portal MUST show a support chat launcher in the lower left corner of authorized pages using a common layout.
- **FR-002**: The user must be able to open and fold support-widget without going to another page and without changing the current navigation.
- **FR-003**: The open widget MUST contain the technical support header, the current page-session message history, the required text input and action `Send`.
- **FR-004**: The system MUST block the sending of an empty or whitespace-only message and show inline validation inside the widget.
- **FR-005**: The system MUST block messages longer than 1000 characters and display a clear limit message.
- **FR-006**: After each successful user message, the system MUST add a support response with the exact `Message received` text.
- **FR-007**: For each submit action, the system must create exactly one user message item and exactly one stub response item in chronological order.
- **FR-008**: Message history MUST be saved when folding/disclosing widget within the current page-session; saving after reload or between devices is not included in the current scope.
- **FR-009**: Widget MUST be usable on desktop and mobile viewport: controls remain within viewport, text is not overlaid on adjacent elements, sending is available with mouse and keyboard.
- **FR-010**: The current stub MUST leave a separate assistant/support message state compatible with a future token streaming bot replacement; the streaming integration itself is not implemented in FB-045.
- **FR-011**: Ficha MUST NOT add new sidebar/topbar/breadcrumb/profile/search entries, new pages or new frontend dependencies.
- **FR-012**: Sending a message MUST go through an authenticated server-side endpoint/handler, which returns a stub response to `Message received` without Database persistence.

### Authorization and security

- **AUTH-001: Support-widget is only available to authorized Portal users as part of the existing ASP.NET Core Identity session.
- **AUTH-002**: Server-side endpoint/handler sending a message MUST require authenticated user, antiforgery protection and server-side validation of length/empty text.
- **AUTH-003**: Identity roles/policies does not change; a separate admin/support-operator role is not added to the scope FB-045.
- **AUTH-004**: Runtime logs and diagnostics MUST NOT store full text support messages, secrets, tokens or extra personal data; only sanitized event metadata is allowed.

### Data and models

- **Substances**: `Support chat message` as runtime/UI concept with author, display text, timestamp/order and delivery/status state; persistent business entity is not added.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: The current MVP stub generates a response via server-side endpoint/handler and does not store messages in MS SQL.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: No new env variables, secrets or provider settings are added.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It does not apply because there are no schema/data changes.
- **Checking plan after schema sync**: schema compare/sync is not required; when implementing, check that the Database project is unchanged and there are no new persistent support chat objects.

## Observations and errors

- **Logated events**: support-widget opened, support message accepted, stub response generated, validation rejected, runtime error. Logs must contain user/session correlation and event outcome without the full text of the message.
- **Runtime service debug panel**: not used; feature does not add service debug messages.
- **User errors**: An empty/too long message shows inline validation; runtime/client error shows the recoverable state inside widget or through an existing notification stack.
- **Developer/operational errors**: submit/response path failures are diagnosed in Serilog or client diagnostics without secrets and without PII-heavy payloads.

## Criteria for success

### Measurable results

- **SC-001**: On 100% verified authorized Portal pages with common layout launcher support chat is visible in the lower left corner of viewport and does not shift the layout of the page.
- **SC-002**: In 95% of local checks, the user sees a `Message received` stub response no later than 1 second after sending a valid message.
- **SC-003**: 100% of attempts to send an empty or whitespace-only message are blocked until user/support message items appear.
- **SC-004**: Desktop and mobile UI checks confirm the absence of text overlay, send button, launcher and critical page controls.
- **SC-005**: The current support-chat flow does not create entries in the database and does not change the client ChatWebApp chat sessions.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: add/update targeted `Portal.Tests` for authenticated server-side endpoint/handler: antiforgery/auth requirement,empty/too-long validation, stub response `Message received`, no Database persistence and sanitized logging contract.
- **UI checks**: add `Portal.UiTests/FB-045-support-chat-widget.cs` via `Portal.UiTests/UiBrowserLauncher.cs`; check collapsed/expanded lower-left placement, send valid message, exact response `Message received`, empty/too-longZ validation, desktop/mobile no overlays.
- **Launching UI tests**: Portal standard order: check `GET http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d`; wait for `/Chats`; start `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_045_support_chat_widget`; stop compose if it was raised only for the test.
- **Testing `.env.example`**: No new connections, provider settings and env variables are added.
- **Database checks**: Check the absence of schema diff and changes to the Database project; persistent support chat tables/columns is not created.
- **Feature Backlog closeout**: after successful implementation and validation update exactly item `FB-045` in `docs/Feature-Backlog.md` on `[x]`and include the change in the final commit; if the item remains `[ ]`, specify the blocker and do not call the feature completed.

## Assumptions

- Support-widget is a global element of the authorized portion of Portal because the user requested a built-in floating small-chat rather than a separate support page.
- The exact message of the stub remains in English: `Message received`.
- Support messages are not saved between reload/page navigation in FB-045; persistent conversation history will be a separate feature along with the actual support bot.
- Future token streaming integration should replace the stub response source, but does not extend the current scope beyond the UI-compatible response state.
