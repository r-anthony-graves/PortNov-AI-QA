# Feature specification: Basic ChatWebApp client

**Feature Branch**: `FB-007-basic-chatwebapp`
**Created.**: 2026-05-01
**Status**: Ready for Planning
**Input description**: "ZFB-007: Basic ChatWebApp client. The client opens the link without registration, passes the password gate, sees the mobile chat UI, sends messages, transcript is saved.

## Purpose and boundaries

- **Purpose of the user script**: The end client opens a public chat link without registration, enters a password if necessary, enters a mobile web chat, sends messages and receives a basic system response, and transcript is saved as a session available for further dashboard and AI engine functions.
- **Outside the region**: full AI orchestration, LiteLLM integration, mandatory field tracking, validation loop, retry behavior and completion detection are `FB-008`; attachment download is `FB-009`; session viewing and transcript in Portal is `FB-010`; hybrid operator mode is `FB-011`; email notifications and webhooks on chat template events are ZZXPH8Z; dialog export is `FB-036`; sending links to ZZZPH7.
- **User roles affected**: End client without registration; authorized Portal user as chat template owner and indirect owner of the client session being created; administrator only for operational diagnostics without a separate UI.
- **BRD compliance**: `docs/Product.Name-BRD.md` sections 3.3 "End Client", 4 "Resolution Review", 5.2.2 "Reference and Access Settings" in the password gate part, 5.4 "AI-dialog engine" in the minimum preparatory part of session/transcript, 6.3 US-009 "Open Chat by Link", US-010 "Password Enter", US-011 "Chat Passage".
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-007: Basic ChatWebApp client'.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP for the U.S. market because without a client web chat, a public link prevents the end customer from going through a data collection script. Out-of-scope from BRD is not affected: native mobile apps, team accounts, billing and formal SLA are not added.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: `ChatWebApp` public link route for identifier; password gate page/state; mobile chat page/state; basic unavailable/error states for inactive, not found, limit and temporarily unavailable reached. Portal UI does not receive a new screen within the FB-007.
- **Shapes affected**: password gate form with password input, submit action, validation/error state; chat message composer uses single-line input and explicit Send button. Enter sends a message, empty input is blocked, long messages are limited to the agreed message length rule.
- **Affected tables/lists**: no UI tables/lists in FB-007; transcript is stored as a sequence of messages, but viewing the session list in Portal refers to FB-010.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: No changes to Portal; `ChatWebApp` Public UI does not use Portal sidebar/topbar/breadcrumbs/profile/search.
- **UI alternatives that require harmonization**: No; the owner chose single-line composer and static acknowledgement prior to connecting the AI engine.
- **Selected and agreed decision**: Q1=A - single-line input + Send; Q2=A - after the message, the client receives a static system acknowledgement; Q3=B - if the link is deactivated after the session starts, further messages are blocked.
- **Component style**: `ChatWebApp` uses its own lightweight responsive layout optimized for iOS Safari and Android Chrome; new frontend frameworks and icon packages are not added. Portal retains the existing `_Layout`, `_Navigation`, `_TopNavbar`, Bootstrap/INSPINIA and Font Awesome unchanged.
- **Portal UI Conventions**: Not applicable for Portal because FB-007 does not change the authorized UI. No destructive actions are required for `ChatWebApp`; notifications/confirmation dialog/tabs is not required. If a Portal link to session testing appears, it should use existing conventions and be made into a separate clarification/feature.

## User scripts and check *(required)*

### User Story 1 - Opening a Public Link (Priority: P1)

The end client opens a public link in the browser without registration and sees the correct public result: access to the chat, request a password or a secure message about the unavailability of the link.

**Why is this a priority?**: This is the entry point of the entire client experience; without it, it is impossible to check the password gate or chat UI.

**Independent verification**: The tester opens active, password-protected, inactive, limit-reached and unknown links in `ChatWebApp` and receives the expected states without logging into the Portal.

**Acceptance scenarios**:

1. **Dano.** active chat link without password and with an open limit available, ** when** the end client opens the URL, **then** `ChatWebApp` creates or continues the client session and shows the chat UI.
2. **Dano.** The link requires a password, ** when** the end client opens the URL, ** then** `ChatWebApp` shows the password gate without disclosing the chat name/settings beyond a secure public context.
3. **Dano.** The link is not found, turned off or exhausted the opening limit, ** when** the end client opens the URL, **then** `ChatWebApp` shows a secure public message and does not create an active chat session.

---

### User Story 2 - Password gate (Priority: P1)

The end client enters the password for the secure link and accesses the chat UI only with the correct password.

**Why is this a priority?**: BRD clearly requires password protection, and FB-006 already retains a protected state without full client input.

**Independent verification**: For protected link, the wrong password remains on the gate with an error, the correct password translates to chat UI, re-updating the page does not require immediate re-entry within the same browser session.

**Acceptance scenarios**:

1. **Dano.** The link is password protected, ** when** the client enters the wrong password, **then** the system shows an inline error without disclosing details and does not start the chat session.
2. **Dano.** The link is password protected, ** when** the client enters the correct password, **then** the system allows you to log into the chat UI and records the successful passage of the gate.
3. **Dano.** The client has already passed the password gate in the current browser session, ** when** it updates the page, ** then** the system returns it to the current chat session without again requesting the password.

---

### User Story 3 - Mobile chat UI and messaging (Priority: P1)

The end client sees the mobile chat interface, sends text messages and receives a visible system response or standby state corresponding to the selected boundary to FB-008.

**Why is this a priority?**: The value of FB-007 lies in the real customer experience, not just in link verification.

**Independent verification**: On mobile viewport, a client can send multiple messages, see them in a transcript order, and not face superimposition of controls, loss of text, or incorrect scroll behavior.

**Acceptance scenarios**:

1. **Dano.** The client is in chat UI, ** when** he enters text and clicks send, ** then** the message appears in the dialogue history in the correct order and input is cleared.
2. **Dano.** The message is successfully received by the system, ** when ** transcript is updated, ** then ** the system stores the client message and displays the basic response/state according to the agreed FB-007 boundary.
3. **Dano.** The user is working on the mobile screen, ** when ** several messages appear, ** then ** chat viewport remains readable, the composer is available, and the last replica is visible without manual search.

---

### User Story 4 - Session Saving and Transcript (Priority: P2)

The system stores the fact of the client session, link/template ownership context and all transcript messages so that the following features can show the session to the owner and connect the AI engine.

**Why is this a priority?**: The stored transcript is the basis of FB-008 AI processing, FB-010 dashboard and further analytics.

**Independent verification**: After opening a link and sending messages in the database there are session record and message records with the correct order, timestamps, link/template references and secure statuses.

**Acceptance scenarios**:

1. **Dano.** The client enters the chat room for the first time, ** when** a session is created, **then** it communicates with the chat link, the chat template and the template owner without requiring customer registration.
2. **Dano.** The client sends multiple messages, ** when** the system saves transcript, **then** each message has a sender role, body, order/timestamp and a session connection.
3. **Dano.** The client updates the page in the same browser session, ** when** he returns to the chat, ** then** he sees the current transcript history for that session.

### Border cases

- An empty message, a message from a single space and a message longer than the agreed limit are rejected with an understandable error without losing the active session.
- Resending a slow response should not create duplicate messages if the UI has already blocked the current submit.
- If backend/API is not available, the client sees the recoverable error state and can repeat the action.
- Password gate should not disclose what password is expected, password hash, or private link settings.
- `ChatWebApp` does not require registration, email, name or phone number of the end client in FB-007, unless the owner agrees to a separate pre-chat form.
- Open limit and single-use behavior should take into account the beginning of the permissible session; further refresh within the same session should not artificially exhaust the limit.
- If the link is deactivated after the session begins, the current session remains in history, but further customer messages are blocked by a secure public message about the inaccessibility of the chat.
- Transcript messages can contain PII, so they don’t have to get into structured logs entirely.

## Requirements * (required)*

### Functional requirements

- **FR-001**: `ChatWebApp` MUST open a public chat link without the end client's Identity login.
- **FR-002**: `ChatWebApp` MUST use the existing link resolution contract/statuses of FB-006 to determine ready, passwordRequired, inactive, limitReached, notFound and error states.
- **FR-003**: The system MUST display the password gate for the protected link and allow the chat UI only after the server-side has verified the correct password.
- **FR-004**: The system MUST save the fact of a successful password gate for the current browser session without disclosing the password to the client or in logs.
- **FR-005**: The system MUST create a client chat session for a valid link without registering the end client.
- **FR-006**: Client chat session MUST refer to chat link, chat template and owner user id so that future Portal dashboard functions can filter the session by owner.
- **FR-007: The system MUST display mobile-first chat UI with transcript area and message composer.
- **FR-008**: The client must be able to send text messages from chat UI.
- **FR-009**: The system MUST validate the message body for binding and maximum length specified by the database-backed business setting or agreed default for the MVP.
- **FR-010: The system MUST store each received client message in transcript with sender role, body, order/timestamp and session reference.
- **FR-011**: The system MUST display stored messages in a stable chronological order at refresh current browser session.
- **FR-012**: The system MUST display the static system acknowledgement after the received client message before connecting the AI engine to FB-008.
- **FR-013: The system MUST prevent duplicate submit to UI and server-side handling for the same pending request as possible in the MVP.
- **FR-014**: The system must correctly apply inactive, single-use and open-limit rules when creating a new session.
- **FR-014a**: If the link is deactivated after the session begins, the system MUST block further messages in that session and save the transcript already recorded.
- **FR-015: The system MUST not increase open count when notFound, inactive, limitReached, error and failed password attempts.
- **FR-016**: The system MUST consider a successful session start/open according to the agreed rule FB-007 and not exhaust the limit by repeat refresh within the same session.
- **FR-017**: The system MUST show safe public error/unavailable states without owner id, prompt, required fields, password metadata and internal exception details.
- **FR-018**: The system MUST leave AI orchestration, field tracking, validation loop, attachments, Portal session dashboard, export/actions and campaign flows outside FB-007.
- **FR-019**: `ChatWebApp` MUST work in iOS Safari, Android Chrome and desktop Chrome/Firefox/Edge at the base responsive UI level.

### Authorization and security

- **AUTH-001**: End client does not pass ASP.NET Core Identity login and does not receive Portal account/session.
- **AUTH-002**: Password verification for protected links is performed by a server-side using a secure password representation from FB-006; plaintext password is not stored or logged.
- **AUTH-003**: State-changing POST/handler actions in `ChatWebApp`, including password submit and message submit, must have CSRF protection or an equivalent Razor Pages antiforgery mechanism.
- **AUTH-004**: Public endpoints return only safe public state and do not disclose owner user id, prompt, required fields, password hash, business settings or stack traces.
- **AUTH-005**: Transcript body may contain PII of the end client; structured logs should not record the full text of messages.
- **AUTH-006: Session ownership for the future Portal dashboard is inherited from the chat template owner and is not determined by the end client input.

### Data and models

- **Substances**: `ChatSession` (id, chat link id, chat template id, owner user id, public client/session token hash or equivalent browser-session key, status, started utc, last activity utc, password gate status, completion placeholder), `ChatMessage` (id, session id, sender role, body, ZZXPH4Z, created utc, ZZPH5Z metadata), possibly ZZXPH2Z for audit-friendly state changes.
- **Changes to ApplicationDbContext/EF Core models**: add runtime models for client sessions and transcript messages; expand link resolution/session service contracts to start session and password verification.
- **Source of business data**: common MS SQL base; BRD `Portal` and `ChatWebApp` use the same MS SQL base, so FB-007 by default saves sessions/transcript through the agreed runtime data access to the common base without introducing a new separate backend application. If the Portal-hosted boundary API is selected for future allocation, this shall not change the FB-007 user contract.
- **Business settings/tariffs/limits**: The maximum message length and maximum number of messages per session must be database-backed business settings; if settings rows are not already available, FB-007 adds them with MVP defaults.
- **File configuration**: bootstrap/connection/API base URL/secret material only for the environment; business rules and limits are not stored in YAML/JSON/static config.

### Database and Database Project

- **Affected Database Project Objects**: tables for chat sessions and chat messages/transcript; foreign keys on chat link, chat template and owner user; indexes for lookup by session token/hash, link/template/owner, last activity and message order; for sender role/status/max lengths; seed/settings rows for message/session limits, if absent.
- **Expected schema diff**: add client session storage objects and transcript without changing existing FB-001..ZFB-006 tables, except for agreed foreign key/index references, if required.
- **Transfer/backfill/cleanup of data**: Backfill is not required; existing links will only start creating sessions once FB-007 is implemented.
- **Risks of deleting/changing existing data**: low, the feature adds new objects; the main risk is an incorrect increase in open count or the creation of orphan sessions/messages in case of errors.
- **Remote target database for sync**: use the same remote target and controlled schema compare/sync workflow as for FB-004..FB-006 when running remote sync.
- **Local targeted verification**: The current FB-007 check is recorded as local target smoke against current `ConnectionStrings__DefaultConnection` fallback database, with check session/message tables, foreign keys, indexes, constraints, settings rows, insert/select smoke for session start and transcript order; confirm the absence of EF migrations.

## Observations and errors

- **Logated events**: public link opened, password gate shown, password gate success/failure without password value, session started, message accepted/rejected by validation, transcript save failure, unavailable link state, open-limit/single-use block, unexpected resolver/session errors; without full text messages and without secrets.
- **User errors**: Password gate shows inline error for an incorrect password; chat composer shows inline/recoverable error for an empty, too long or unsent message; unavailable states are shown with secure public text.
- **Developer/operational errors**: database save errors, concurrency/open-count conflicts, invalid link/session state, missing business settings, API/service failures are logged through Serilog with correlation context, session id/link id where safe, but without transcript body and password values.

## Success criteria * (required)*

### Measurable results

- **SC-001**: 95% of test clients can open an active unprotected link and see chat UI in less than 3 seconds with an available database and local development network.
- **SC-002**: 100% protected links require the correct password before displaying chat UI.
- **SC-003**: 100% of incorrect password attempts remain on the password gate and do not create an active chat session.
- **SC-004**: A customer can send a minimum of 5 consecutive text messages to mobile viewport, all of which are displayed in the correct order after refresh.
- **SC-005**: 100% of saved messages have session reference, sender role, body, sequence/order and timestamp.
- **SC-006**: Not found, inactive, limit reached and error states do not disclose owner/template private details or store transcript messages.
- **SC-007: Refresh of the current browser session does not re-enlarge the open count and does not create a new session unnecessarily.
- **SC-008**: UI is manually checked on iOS Safari/Android Chrome-sized viewport: composer is available, text is not overlapping, the last replica is visible after sending.
- **SC-009**: Schema sync adds only FB-007 objects and does not change existing tables/settings FB-001...ZFB-006 without explicit consent.

## Verification plan

- **Minimum local inspection**: `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`, `dotnet build Portal/Portal.csproj --no-restore`; complete `dotnet build Portal.sln` with SSDT tooling for `Database.sqlproj`.
- **Backend checks**: tests for password verification, session start, open count/single-use/open-limit semantics, transcript persistence/order, message validation, safe public states, ownership references, no-plaintext password/logging boundaries where verifiable.
- **UI checks**: mobile/desktop `ChatWebApp` states for unprotected ready link, protected password gate success/failure, inactive/notFound/limitReached/error; composer message empty/long/success states; refresh transcript; no overlap/scroll regression. For new/modified UI functionality `Portal` and `ChatWebApp` add/update Playwright UI tests only in `Portal.UiTests`.
- **Database checks**: schema text checks for session/message tables, constraints/indexes/settings; schema compare/sync plan for agreed remote database; local target smoke insert/select for session and ordered transcript against configured fallback current target; check no EF migrations.

## Assumptions

- FB-007 relies on the completed FB-006: chat links, link servers, link resolution statuses, password-protected state, active/open-limit/single-use semantics already exist.
- The end client in the MVP is anonymous: the session communicates with the browser session/token and chat link, not the Portal Identity user.
- In FB-007 transcript stores only text messages; files and images are added to FB-009.
- `ChatWebApp` remains a separate.NET Core web project in current Solution and uses the same MS SQL base as specified in BRD.
- A real AI response, mandatory field collection and chat completion will appear in FB-008; FB-007 should prepare a sustainable session/transcript foundation.
