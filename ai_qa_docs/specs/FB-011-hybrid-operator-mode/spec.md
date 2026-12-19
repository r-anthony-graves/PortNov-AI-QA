# Feature specification: Hybrid operator mode

**Feature Branch**: `FB-011-hybrid-operator-mode`
**Created.**: 2026-05-06  
**Status**: Draft  
**Input description**: FB-011: Hybrid mode operator - real-time viewing of messages, pause bot, manual operator messages, resume bot, parallel AI / operator messages, edit/delete. ban

## Purpose and boundaries

- **Purpose of the user script**: An authorized Portal user must see new sessions and active session client messages in almost real time without reloading the page, stop AI responses if necessary, write to the client manually and then return control of the bot without the ability to change the correspondence history.
- **Outside the region**: editing and deleting messages; session blocking from US-016; email notifications and webhooks on chat template events; dialogue export; full-fledged team inbox, assignment, presence, SLA dashboard, operator roles beyond owner access, saved replies, operator internal notes, mobile native app and advanced analytics.
- **User roles affected**: Authorized Portal user as chat owner template/session and operator of their chat; end client of ChatWebApp as recipient of AI messages and operator; administrator without new cross-tenant operator UI.
- **BRD compliance**: `docs/Product.Name-BRD.md` section 5.5 “Operator Intervention Mode (Hybrid Mode)”, US-013 “Real-Time Chat Viewing”, US-014 “Bot Pause and Manual Maintenance”, US-015 “Bot Renewal”; the feature relies on US-018 “Session Details” from ZZXPH1Z.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-011: Hybrid Operator Mode'.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP for the US market because the chat owner must be able to intervene in the AI dialogue without transferring the client to a separate support system. Ficha does not add out-of-scope elements of BRD: team accounts, native mobile app, HIPAA-ready workflow, direct billing, SLA dashboard, AI scoring/ranking or full-fledged helpdesk routing.

## Clarifications

### Session 2026-05-06

- Q: Where should the main UI operator live in an MVP? A: In the existing session detail page.
- Q: Do I need to interrupt the AI response in `Pause bot`? A: Pause only affects future AI responses; the AI response that has already begun is ending.
- Q: Are manual operator messages allowed without prior `Pause bot` in the first MVP-slice? A: No, manual operator messages are only available after `Pause bot`; parallel mode is deferred to a separate slice inside FB-011.
- Q: Do I need to display new sessions and posts online without reloading the page? A: Yes, the list of `Sessions` and transcript/detail should be updated online without manual reload.
- Q: How does `ChatWebApp` transmit new sessions/client messages to `Portal` SignalR? A: `ChatWebApp` calls the protected internal endpoint in `Portal`, and `Portal` validates the event and sends out owner-scoped SignalR updates.
- Q: How do operator messages from `Portal` appear on an already open `ChatWebApp` client page without reload? A: `Portal` calls the secure internal endpoint in `ChatWebApp`, and `ChatWebApp` validates the event, rereads the transcript snapshot from MS SQL and sends the client-session-scoped SignalR update to the client’s open page.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: an existing `Sessions` page where new sessions of the current owner appear online without reload; an existing session detail page from FB-010 where operator controls and real-time transcript updates are embedded; a ChatWebApp page where the client sees new operator messages in transcript.
- **Shapes affected**: a new form of sending operator message; state-changing forms/buttons `Pause bot` and `Resume bot`; all POST actions must have antiforgery token and server-side validation.
- **Affected tables/lists**: The `Sessions` list should show new sessions of the current owner, update the last activity/status/message count online and show the operator/bot control state for active sessions without turning the table into an action grid; the transcript detail should distinguish between `Client`, `AI` and `Operator` messages.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: sidebar `Sessions` remains from FB-010; topbar/profile/global search does not change; breadcrumbs for detail are saved.
- **UI alternatives that require harmonization**: A separate operator page/route and tab inside parts are rejected for MVP; behavior of pause/resume controls in the `Sessions` list remains a compact status indicator without row-level state-changing actions.
- **Selected and agreed decision**: The main operator UI is built into an existing session detail page from FB-010; a separate route/page and tab-based layout are not added to the first MVP-slice.
- **Component style**: use existing `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap grid/forms/buttons/table and Font Awesome icons. Buttons should be compact, scanable and not create horizontal overflow on desktop or overlap on mobile.
- **Portal UI Conventions**: tabs do not apply; confirmation dialog is mandatory for irreversible-like ZZXPH0ZZ/ZZXPH1ZZ if deemed operationally significant switching; notifications are used via standard notification stack to send messages, real-time update errors, pause/resume success/error.Z

## User scripts and check *(required)*

### User Story 1 - See new sessions online (Priority: P1)

The user keeps the `Sessions` list open and sees new client sessions and activity updates without manual reloading of the page.

**Why is this a priority?**: Operator mode doesn’t just start in detail view; the owner should notice a new active session right in the dashboard list.

**Independent verification**: Open `Sessions` in Portal as the owner, then open ChatWebApp at that owner's link as the client and start the session; make sure that the new session appears in the list without reload within the target time.

**Acceptance scenarios**:

1. **Dano.** The owner watches the `Sessions` list, ** when** the client opens a new chat and creates a session, **then** the new session appears in the list without manual reload.
2. **Dano.** In an existing session, a new client/AI/operator message appears, ** when** the owner looks at the `Sessions` list, ** then** row updates the last activity, status/message or other visible activity indicator without manual reload.
3. **Dano.** The new session belongs to another user, ** when** the current user views the `Sessions` list, **then** it does not appear in his online updates.

---

### User Story 2 - Watch an active session in real time (Priority: P1)

The user opens an active session and sees new client messages without manually updating the page to understand when to intervene.

**Why is this a priority?**: Real-time visibility is the basis of the hybrid mode and directly implements BRD US-013.

**Independent verification**: Open one session in ChatWebApp as a client and the same session in Portal as the owner; send a client message and make sure it appears in operator UI without refresh within the target time.

**Acceptance scenarios**:

1. **Dano.** The client sends a message in an active session, ** when** the owner watches the operator UI of that session, **then** the new client message appears in transcript without manual refresh.
2. **Dano.** The real-time channel is temporarily unavailable, ** when** the user is on operator UI, **then** Portal shows a recoverable alert and provides a safe way to restore the current state without losing the sent text.
3. **Dano.** The user does not own the session, ** when** he opens the direct URL operator UI, ** then** transcript and control state are not disclosed.

---

### User Story 3 - Pause the bot and write manually (Priority: P1)

The user presses `Pause bot`, after which the AI stops responding to new client messages, and the operator can send manual messages to the client.

**Why is this a priority?**: This is a key manual scenario from BRD US-014.

**Independent verification**: activate a pause in a session, send a client message, make sure no AI response is created, then send an operator message and see it in ChatWebApp.

**Acceptance scenarios**:

1. **Dano.** The session is active and the bot does not pause, ** when** the owner presses `Pause bot`, ** then** the session gets an understandable operator state, and new client messages do not start AI reply.
2. **Dano.** The session is in the paused state, ** when** the operator sends a manual message, ** then** the client sees this message in the ChatWebApp transcript as the operator's message.
3. **Dano.** session is completed, blocked or inaccessible to the owner, ** when** the user attempts pause/send manual message, **then** the action is rejected with the secure message without changing the transcript.

---

### User Story 4 - Renew AI after Intervention (Priority: P1)

The user clicks `Resume bot` to return the AI to control further dialogue after manual intervention.

**Why is this a priority?**: Without resume, the manual mode becomes irreversible and does not implement BRD US-015.

**Independent verification**: pause the session, send the operator message, then resume, and check that subsequent client messages receive the AI response again.

**Acceptance scenarios**:

1. **Dano.** session paused by operator, ** when** the owner presses `Resume bot`, **then** new client messages are processed again by AI.
2. **Dano.** resume is executed ** when** the user watches transcript, **then** the message history remains unchanged and shows all client/AI/operator messages in order of sending.
3. **Dano.** resume is not possible due to the completed/blocked session state, ** when ** the user tries to perform the action ** then ** Portal shows recoverable error and does not change the state.

---

### User Story 5 - Delay parallel mode without losing history (Priority: P2)

In the first MVP-slice, the user cannot send a manual operator message without `Pause bot`; the system must explicitly store transcript and state so that the parallel AI/operator mode can be added to a separate slice inside the FB-011 without edit/delete history.

**Why is this a priority?**: BRD explicitly allows parallel AI and operator messages, but for the first MVP-slice, it is safer to implement a reliable pause/manual/resume flow first.

**Independent verification**: At an unpauseed session, try to send an operator message and make sure the action is unavailable or deflected with an understandable message; after the pause, the sending becomes available.

**Acceptance scenarios**:

1. **Dano.** The session is active and the bot is not paused, ** when** the user is watching operator controls, **then** the manual operator message form is not available until `Pause bot`.
2. **Dano.** The user attempts to send a manual operator message without pause via direct POST, ** when** server processes the request, ** then** the action is rejected without changing transcript.
3. **Dano.** Parallel mode will be added later, ** when** the current slice saves operator messages, ** then** transcript and sender roles do not require edit/delete existing messages.

### Border cases

- The user opens the operator UI for a session without messages.
- Session completed, blocked, abandoned or password gate not yet passed: controls must be hidden or disabled with understandable state.
- Two browser tabs of the same owner simultaneously try pause/resume/send manual message.
- AI streaming started before pressing `Pause bot`: already started AI response is not interrupted and can be terminated; paused state applies to future client messages and does not run new AI replies before resume.
- The client and the operator send messages almost simultaneously; sequence/order should remain stable.
- Operator message is empty, too long, or contains only whitespace.
- Real-time connection terminated during operator message dial.
- Real-time connection is severed on the `Sessions` list: the user must see the warning/reconnect state, and after recovery, get the current new sessions/updates without manual reload.
- Messages cannot be edited or deleted after being sent from either Portal or ChatWebApp.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST update the current owner's `Sessions` list online without manual reloading when new sessions appear or existing sessions activity changes.
- **FR-001a**: Online updates of the `Sessions` list MUST follow the current user's ownership filter and not transfer other users' sessions.
- **FR-001b**: Online updates of the `Sessions` list MUST update at least session row creation, last activity, status/operator state and message count/activity indicator.
- **FR-001c**: The system MUST provide the owner of the session operator UI to view transcript with automatic appearance of new client, AI and operator messages without manual refresh.
- **FR-001d**: `ChatWebApp` MUST notify `Portal` of session creation and client message acceptance via secure internal server-to-server endpoint; `Portal` MUST validate the event, re-read the owner-scoped snapshot from MS SQL and only then send SignalR update to the owner.
- **FR-002**: Operator UI MUST show the sender role for each message: Client, AI/Assistant and Operator.
- **FR-003**: The system MUST store all messages in a single transcript in a stable chronological/sequence order.
- **FR-004**: The User MUST be able to pause the active owned session via `Pause bot`.
- **FR-005**: While the session is in the paused state, new client messages MUST NOT run a new AI response.
- **FR-005a**: If the AI response has already started streaming to `Pause bot`, the system MUST allow this response to terminate and apply pause only to the following AI responses.
- **FR-006**: The user MUST be able to send a manual operator message in an active owned session if the session allows manual messages.
- **FR-007**: Operator message MUST appear in the ChatWebApp transcript of the client and Portal transcript of the owner without manual refresh within the target time.
- **FR-007a**: `Portal` MUST notify `ChatWebApp` of the received operator message via a secure internal server-to-server.endpoint; `ChatWebApp` MUST validate the event, re-read trusted transcript/message snapshot from MS SQL and only afterwardSend SignalR update to client-session-scoped browser group.
- **FR-008**: The User MUST be able to execute `Resume bot` for a paused owned session.
- **FR-009**: After `Resume bot`, new client messages MUST start AI behavior again according to the chat settings and current session state.
- **FR-010**: In the first MVP-slice, the system MUST NOT allow manual operator messages without prior `Pause bot`.The parallel sending of operator messages along with active AI is deferred to a separate slice inside FB-011.
- **FR-010a**: Direct POST sending operator message without paused state MUST reject server-side without changing transcript.
- **FR-011**: The system MUST NOT provide edit/delete for client, AI or operator messages.
- **FR-012: The system MUST validate operator message: non-empty after trim, maximum length aligned with existing chat message limit, safe server-side rejection on invalid input.
- **FR-013**: The system MUST show the current bot/operator state in the operator UI and in the `Sessions` list sufficiently clearly thatThe user understands whether the bot has paused; the change in this state must be reflected online without reloading on open surfaces.owner.
- **FR-014**: The system MUST handle concurrent pause/resume/send attempts without duplicate state corruption; the user must obtain an understandable current state.
- **FR-015**: The system MUST save audit-relevant timestamps/user id for pause, resume and operator messages.
- **FR-016: System MUST leave blocking session, export actions, email/SMS/webhook completion actions, assignment and teamoperator workflows outside FB-011; parallel AI/operator send without pause remains outside the first MVP-slice, but insideFuture scope FB-011.

### Authorization and security

- **AUTH-001**: Operator UI and all operator actions are available only through authenticated Portal users via ASP.NET Core Identity.
- **AUTH-002**: All reading of transcript/control state and all POST/state-changing actions must verify ownership by current user id.session returns not found/forbidden behavior without disclosing transcript, chat name or owner.
- **AUTH-003**: `Pause bot`, `Resume bot` and `Send operator message` require POST, antiforgery token, server-side validation and secure resending processing.
- **AUTH-004**: No user/role transactions are added; new permission boundaries use existing onesOwner-Based Access or Identity Policies: Separate Operator Behavior from Regular Owner Access.
- **AUTH-005**: Operator message body may contain client/operator PII, so logs should not record body, transcript payload, raw collected field values or secrets.
- **AUTH-006**: Internal endpoint that receives events from `ChatWebApp` MUST use shared secret or HMAC/signaturevalidation, accept only minimal identifiers/event type, do not trust owner/session payload from `ChatWebApp` without rereadingData from MS SQL and log denial without secrets.
- **AUTH-007**: Internal endpoint that receives operator-message events from `Portal` in `ChatWebApp` MUST useseparate shared secret or HMAC/signature validation, accept only minimal identifiers/event type, do not trust messagebody/session payload from the query without rereading MS SQL and log denial without secrets.

### Data and models

- **Substances**: `ChatSession`, `ChatMessage`, new / extended view operator control state, operator message sender role, session action audit metadata.
- **Changes to ApplicationDbContext/EF Core models**: Changes to runtime entities for operator state and operator messages are required if current enum/value objects do not support `Operator` sender role and paused/resumed state.
- **Source of business data**: MS SQL via EF Core; `Portal` writes operator actions/messages to a common database, `ChatWebApp` reads and displays messages from the same database.
- **Business settings/tariffs/limits**: maximum operator message length must use the existing message limit orBusiness-managed limit in MS SQL if the owner needs a separate setup; new YAML/JSON business settingsforbidden.
- **File configuration**: requires bootstrap configuration for bidirectional internal server-to-server notifications:`PortalRealtime__SharedSecret` in `Portal`; `PortalRealtime__BaseUrl` and `PortalRealtime__SharedSecret` in `ChatWebApp`; `ChatWebAppRealtime__BaseUrl` and `ChatWebAppRealtime__SharedSecret` in `Portal`; `ChatWebAppRealtime__SharedSecret` in ZZXPH9Z;The corresponding `Portal/.env.example`, `ChatWebApp/.env.example`, `Util/.env.portal.example` and `Util/.env.chatwebapp.example` must be upgraded to secure placeholders without real-worldsecrets.

### Database and Database Project

- **Affected Database Project Objects**: probably `Database/dbo/Tables/ChatMessages.sql` for sender role `Operator`; `Database/dbo/Tables/ChatSessions.sql` for bot/operator state and audit timestamps/user id; possibly a separate session operator event table if state history is needed for audit.
- **Expected schema diff**: add support for operator sender role and paused/resumed bot state without deleting data; add indexes/constraints for active owned operator queries if necessary.
- **Transfer/backfill/cleanup of data**: Existing messages are saved; backfill must set default state "bot active/no operator intervention" for existing sessions.
- **Risks of deleting/changing existing data**: Destructive changes are not allowed; the main risk is changing check constraints enum values without synchronously updating the EF model and the Database project.
- **Remote target database for sync**: development/test MS SQL target used by the current Portal/compose environment; production sync beyond the current task.
- **Checking plan after schema sync: schema compare should show only additive/constraint-safe changes; after sync checkinsert/select for client, assistant and operator messages, pause/resume state transitions, ownership queries and no EFmigrations.

## Observations and errors

- **Logated events**: operator UI opened, Portal real-time update connected/disconnected, ChatWebApp client real-time connected/disconnected, internal ChatWebApp-to-Portal notification accepted/rejected, internal Portal-to-ChatWebApp notification accepted/rejected, pause requested/succeeded/rejected, resume requested/succeeded/rejected, operator message accepted/rejected, forbidden operator access, AI reply skipped because bot paused, concurrency conflict handled.
- **User errors**: invalid/empty/too-long message, session unavailable, session not active, pause/resume conflict, real-time reconnectissue and send failure are displayed via standard notification stack or inline validation next to the message form.
- **Developer/operational errors**: Serilog captures event category, current user id, session id, operation, safe state transition,request/correlation id and exception details without body messages, raw transcript, attachment content, secrets or redundantpersonal data.

## Success criteria * (required)*

### Measurable results

- **SC-001**: 95% of new sessions and new client/operator messages appear in the second open surface of Portal/ChatWebApp without manual refresh for 3 seconds in the local / test environment.
- **SC-002**: In owner-isolation checks, 100% operator UI reads and POST actions are available only to the session owner.
- **SC-003**: The user can pause the bot, send a manual message and resume the bot in 4 actions or less from the session detail/operator UI.
- **SC-004**: After a pause, 100% of new client messages in verified scripts do not create a new AI reply before resume.
- **SC-005**: After resume, 100% of new client messages in proven happy-path scenarios again receive AI behavior according to the chat settings.
- **SC-006**: Transcript saves all client, AI and operator messages in verifiable order without edit/delete controls.
- **SC-007**: Desktop and mobile UI for active, paused, completed, new-session online update and reconnect/error states do not have horizontal overflow, text overlaps and inaccessible basic actions.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: add/update `Portal.Tests` for ownership, pause/resume state transitions, AI skipped while paused,resume restores AI eligibility, operator message validation, sender role mapping, concurrency/idempotency and Database enum/constraintalignment.
- **UI checks**: add `Portal.UiTests/FB-011-hybrid-operator-mode.cs`; cover navigation to operator surface, online appearance of new sessions in `Sessions`list, real-time transcript update, pause/resume controls, manual message send, disabled states for completed/blocked sessionreconnect/error notification, desktop/mobile no overlap; browser run only through `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB011`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: check that `Portal/.env.example`, `ChatWebApp/.env.example`, `Util/.env.portal.example` and `Util/.env.chatwebapp.example` contain canonical `PortalRealtime__*` and `ChatWebAppRealtime__*` variables with secure placeholders without real secrets.
- **Database checks**: Check Database project schema diff, no EF migrations, additive/backfill-safe changes, enum/check constraint alignment, post-sync insert/select operator messages and pause/resume state.

## Assumptions

- FB-010 already provides owner-only `Sessions` list and session detail, which FB-011 extends rather than duplicates.
- In an MVP operator, access coincides with the session owner; separate employee roles and assignments are delayed.
- Operator messages are part of transcript and are visible to the client, not internal notes.
- Existing message length limit is used for operator messages unless the owner agrees on a separate business-managed limit.
- Blocking session from BRD US-016 remains a separate future scope, despite its proximity to operator intervention.
