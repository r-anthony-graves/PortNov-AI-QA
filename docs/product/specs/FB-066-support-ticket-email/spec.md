# Feature specification: Email-ticket technical support

**Feature Branch**: `FB-066-support-ticket-email`  
**Created.**: 2026-07-22  
**Status**: Draft  
**Input description**: It is necessary to implement the possibility of creating a technical support ticket in Help & Technicalsupport chat when receiving the intention to create a ticket bot should collect the following information: description of the problem, loginthe user, the criticality of the problem, the method of communication and contact (email / phone); the data must be sent to the addresse-mail artem.oganesyan@Zgmail.com using the current email gateway within the MVPprovide for the possibility of connecting another transport; templates and branding at the current stageJust a text message; after a successful message is sent, the user needs to confirm the successful message.the ticket and inform him that he will be contacted in the near future (no later than 24 hours from the date of sending), if it was not possiblesend - show an error message and request to send a request later

## Purpose and boundaries

- **Purpose of the user script**: an authorized Portal user can access the existing Help & Technical support chatAsk to create a ticket, answer the bot’s clarifying questions and receive confirmation that the ticket has been sent in support.
- **Outside the region**: separate support page, operator inbox, ticket status management UI, attachmentsin support-ticket flow, SLA beyond visible promise "no later than 24 hours", email templates, email branding, admin UIfor transport routing, second transport, change client ChatWebApp AI flow, billing/usage quota for support tickets.
- **User roles affected**: Authorized user Portal; support team as email recipient `artem.oganesyan@gmail.com`. Anonymous users, ChatWebApp end customers and support-operator roles do not receive new screens or rights.
- **BRD compliance**: complies with `docs/Product.Name-BRD.md` sections 1, 2, 3.1, 4, 5.7, 7 and 11 for web-first user supportPortal, secure server-side delivery boundary, use current email infrastructure and keep secrets out of the boxfrontend/tracked files. There is no direct BRD section about support tickets; the feature is MVP support enhancement next to ZZXPH1ZZ/ZZXPH2ZZ.
- **backlog correspondence**: implements `docs/Feature-Backlog.md`, `ZFB-066: Email Ticket of technical support`; extends completed`ZFB-045: Technical Support Chat and 'FB-046: RAG Support Bot' without changing their baselinefloating-widget contract.
- **Backlog closeout**: After successful implementation of item `FB-066` in `docs/Feature-Backlog.md` should be upgraded from `[ ]` to `[x]`final commit; if implementation or verification is blocked, the item remains open and the blocker is locked infinal report.
- **Bug Backlog Compliance**: This is a backlog feature, not a bugfix.
- **Git workflow**: current feature branch `FB-066-support-ticket-email`; subsequent plan/tasks/implement should remain in this branch.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP for the US market as self-service support escalation inside Portal.User support-widget messages remain in English or equivalent to the current product copy language.out-of-scope BRD items such as team accounts, native mobile, direct billing, formal SLA and regulated supportWorkflow is unaffected.

## Clarifications

### Session 2026-07-22

- Q: When all the required ticket fields are collected, should the bot send the ticket immediately or ask for the final confirmation first? Auto-send after all required fields are collected.
- Q: Should the MVP support ticket flow support the explicit cancellation of the draft ticket before shipping? A: No cancellation in MVP; draft lives until send or page reload/navigation.
- Q: Who is the authority for ticket draft, validation and sending decisions: server or LLM? A: Server owns draft, validation and send decision; LLM only assists with intent/copy/extraction suggestions.
- Q: Do you need an MVP rate limit to create support tickets to protect support mailbox and email gateway? 3 tickets per authenticated user per rolling 24 hours.
- Q: Where to store ticket data and rolling 24 hours for rate limit? Full persistent SupportTicket table with statuses and ticket details.

## UI, navigation and coordination

- **Pages affected**: Authorized Portal pages with existing floating Help & Technical support chat from ZZXPH2Z
- **Shapes affected**: existing support-widget: text input, 1000 character limit, action`Send`, inline validation/error region. No new HTML forms, on-page fields, tabs or modal windows added; collectionThe data occurs as a sequence of messages in an existing chat.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope. The owner explicitly specified the script in Help & Technical support chat; a separate page, drawer, modal or sidebar/topbar entry is not selected.
- **Selected and agreed decision**: Save floating lower-left support-widget. At ticket intent, the bot moves toticket collection flow within the same message history, asks only missing questions, and after delivery showsSuccess or recovery error message in widget.
- **UILib reference examples**: `UILib/chat_view.html`, `small-chat-box` and `#small-chat` blocks are verified as reference for compact floating chat;`UILib/notifications.html` is tested for error/success patterns, but the main result is shown inside support-widget, not through global support-widget.notification stack because the user script remains dialog.
- **Component style**: use existing `_Layout`, `_SupportChatWidget`, Bootstrap/INSPINIA classes, Font Awesome and current namespaced JS/CSS; do not add a new frontend framework, icon package or pipeline build.
- **Portal UI Conventions: `docs/Portal-UI-Conventions.md` is complied with: tabs, confirmation dialog and navigation changes do not apply.Recoverable errors remain inside the widget inline error/message region. If the implementation uses global notificationFor unrecoverable client/runtime failure, it must go through `window.Portal.notify`, not native `alert`.

## User scenarios and verification

### User Story 1 - Start creating a ticket in support chat (Priority: P1)

An authorized user writes a message in the Help & Technical support chat like “create a support ticket” or “I need”"to open a ticket", after which the bot understands the intention to create a ticket and begins to collect the missing information.

**Why is this a priority?**: Without a secure ticket flow login, the user cannot escalate the problem from the current support chat.

**Independent verification**: open an authorized Portal page, send an explicit request to create a ticket andCheck that the next support-widget response is not a normal RAG response, but asks for missing information.Ticket.

**Acceptance scenarios**:

1. **Dano.** The authorized user is on `/Chats` and the support-widget is open, ** when** he sends `Please create a support ticket`, **then** the bot starts the ticket collection flow and asks for the first missing field.
2. **Dano.** The user in the first message has already indicated the problem and the contact ** when ** ticket flow begins, ** then ** the bot uses the data already provided and does not ask a second question on these fields.
3. **Dano.** The message does not contain an intention to create a ticket, ** when** the user asks a normal support question, **then** the existing FB-046 RAG-support flow continues to respond without creating a ticket.

---

### User history 2 - Collect mandatory ticket data (Priority: P1)

The user answers the bot’s clarifying questions until the description of the problem, username, criticality, method of communication and email/phone contact are collected in the draft ticket.

**Why is this a priority?**: Support must obtain a minimum of data sufficient for triage and feedback without a separate manual follow-up just for basic information.

**Independent verification**: pass the ticket flow in support-widget, gradually provide all the fields and check that the bot does not attempt to send a ticket before filling in all the mandatory data.

**Acceptance scenarios**:

1. **Dano.** Ticket flow is active, ** when the draft does not have a description of the problem, ** then** the bot asks for a brief description of the problem before sending an email.
2. **Dano.** The current Identity session contains the user's login/email, ** when a draft ticket is formed, **then**The login is taken from the authenticated account automatically and is included in the ticket without a separate question to the user.
3. **Dano.** The user has indicated criticality with words like `critical`, `high`, `medium` or `low`, ** when** the bot updates the draft, **then** the criticality is normalized to one of the supported levels.
4. **Dano.** The user has selected contact method `email` or `phone`, ** when** he makes contact, **then** the systemValidates the appropriate format and asks to correct the value if it clearly does not resemble the type of contact selected.

---

### User Story 3 - Send a ticket and show the result (Priority: P1)

After collecting all the data, the system sends a plain-text email to support-recipient via the current email gateway, and the user sees a confirmation of success or an understandable sending error.

**Why is this a priority?**: The user should understand that the request is actually delivered in support, and not only recorded in the local chat history.

**Independent verification**: Use fake/current email gateway in success and failure modes and check the plain-text email content, recipient address, and visible success/error response in support-widget.

**Acceptance scenarios**:

1. **Dano.** All mandatory data is collected and the email gateway receives the message ** when** the last missing fieldThe system automatically sends one plain-text email to `artem.oganesyan@gmail.com` without a separate email.final confirmation and widget shows the user a message about the successful sending.
2. **Dano.** email gateway unavailable, disabled or returns failure, **when** ticket delivery is performed, **then**widget shows an error and a request to submit a request later without claiming that the ticket was created or received by a person.
3. **Dano.** The user re-clicks Send or the request is repeated due to client retry, **when** the sameCompleted draft has already been accepted for submission in the current page-session, **then ** the system does not send duplicate emails toOne submit action.
4. **Dano.** The user has already sent 3 tickets in the last rolling 24 hours, ** when** he completes the next ticket flow, ** then** the system does not send an email and shows a request to try later.

---

### User Story 4 - Save the Way for the Future of Transport (Priority: P2)

The owner of the product wants the MVP email-ticket flow and persistent ticket record not to interfere with the subsequent connection of other transport for tickets.

**Why is this a priority?**: The user has explicitly asked for a future replacement of the transport, but without extending the MVP to a second channel now.

**Independent verification**: review of the planned support-ticket delivery contract and persistent `SupportTicket` model: ticket fields and result states should not depend on SMTP/email-specific UI, and MVP transport remains email.

**Acceptance scenarios**:

1. **Dano.** support-ticket payload is fully collected, ** when** ticket record is saved and delivery is performed,**Then** persistent ticket details contain the business fields ticket separately from the selected transport.
2. **Dano.** MVP uses email transport, ** when another transport will be added in the future, **then** the existing user flow field collection does not require new UI fields or navigation changes.

### Border cases

- The user asks to create a ticket, but then asks the usual question: the ticket flow should save the draft in the current one.page-session and continue collecting until the ticket is sent or the page is reloaded/changed; explicit cancellationThe draft is not included in the MVP.
- The user transmits all the fields in one message: the bot should not ask unnecessary questions and should immediately proceed to sending a ticket without a separate final confirmation.
- The user specifies the contact without choosing a method: the bot must specify whether it is an email or a phone, if the format does not allow to confidently determine the method.
- The user indicates criticality in free text: the system should normalize obvious values and clarify only ambiguous ones.
- Current user login missing from Identity claims due to degraded state: ticket flow should show recoverable erroror ask the user to repeat at a later time; anonymous sending of the ticket is not included in the scope.
- Email gateway configured as local test mode: success/failure semantics must be the same as for external mode, so that the UI does not show a false result.
- User exceeds the limit of 3 tickets per rolling 24 hours: new ticket is not saved as submitted ticket and email is notIt is sent and the user sees a recoverable message without disclosing internal counters or provider details.
- Provider secrets, raw support prompt, full current page snapshot and complete contact/problem details should not be included in Serilog, metrics labels or Debug Panel.
- Widget reload/page navigation may lose unsaved draft; persistent draft recovery is not included in the MVP.

## Requirements

### Functional requirements

- **FR-001**: Support-chat MUST recognize the user's explicit intention to create a technical ticket at least through direct directformulations in English such as `create/open/submit a support ticket`, `contact support`, `escalate this issue`, and equivalent obvious userin the current conversation context.
- **FR-002**: If the ticket intention is recognized, the support-chat MUST go to the ticket collection flow inside the existing widget and not respond with the usual RAG response instead of collecting the ticket.
- **FR-003**: Ticket collection flow MUST collect mandatory fields: problem description, current user login, problem criticality, preferred contact method and contact value.
- **FR-004**: The current user's Login MUST be taken from the authenticated ASP.NET Core Identity account/session and included inticket payload; user-provided login must not replace Identity login without an explicit owner-approved security changemodel.
- **FR-005**: The server MUST be the authority for ticket draft state, required-field validation and send/no-send decision;It can only be used for intent detection, user-facing copy or extraction suggestions that the server checks.before updating the draft.
- **FR-006**: The bot must use the data already provided in the current support-chat history and only ask questions about missing or obviously invalid fields.
- **FR-007**: The bot must ask no more than one targeted follow-up question per turn for the ticket collection, unless the user has already provided all the data.
- **FR-008**: Criticism MUST normalize in supported values `Critical`, `High`, `Medium`, `Low`; if the value is missing or ambiguous, the bot MUST request clarification.
- **FR-009**: Contact method MUST support `Email` and `Phone`; contact value MUST pass the basic server-side validation of the selected format before sending the ticket.
- **FR-010**: After collecting all mandatory data, the system must automatically generate and send plain-text.support message without HTML template, branding or separate final user confirmation step.
- **FR-011**: Plain-text support ticket message MUST contain at least: UTC timestamp sending, Identity login,normalized criticality, preferred contact method, contact value, problem description and correlation id/current Portal pageSummary context without raw HTML.
- **FR-012**: MVP delivery MUST send a ticket to `artem.oganesyan@gmail.com` via the current gateway/reusable email delivery infrastructure without creating a second independent SMTP/provider configuration.
- **FR-013**: Support ticket recipient email MUST be DB-backed runtime/provider setting with baseline value `artem.oganesyan@gmail.com`, not hardcoded source/static JSON/YAML setting.
- **FR-014**: Email subject MUST be simple generated text without template/branding and should allow support-recipient to quickly see that it is a Product.Name support ticket and what criticality is indicated.
- **FR-015**: The system MUST keep a persistent `SupportTicket` record with ticket details before the delivery attempt to support audit, rate limit and future transport routing without a separate operator inbox.
- **FR-016**: `SupportTicket` record MUST have lifecycle status at least `PendingDelivery`, `Sent`, `DeliveryFailed` and `RateLimitedRejected`; `RateLimitedRejected` status can be recorded as diagnostic/audit record without ZZXPH7Z body.
- **FR-017**: When successful provider acceptance system MUST update `SupportTicket` status to `Sent` and store provider key/message id or safe delivery metadata without secrets.
- **FR-018**: For provider/configuration/network failure, the system MUST update `SupportTicket` status to `DeliveryFailed` with safe failure category.
- **FR-019**: For successful provider acceptance support-widget MUST show the user confirmation with meaning-equivalent copy: `Your support ticket has been sent. We will contact you as soon as possible, no later than 24 hours from now.`
- **FR-020**: provider/configuration/network failure support-widget MUST show meaning-equivalent copy: `We could not send your support ticket right now. Please try again later.`
- **FR-021**: The system MUST NOT show success confirmation if the email gateway has not accepted the ticket for sending.
- **FR-022**: For one completed ticket submit action, the system must send no more than one email; retry/double-click must not create duplicate ticket emails in the current page session.
- **FR-023**: The system MUST limit the creation of support tickets to 3 submitted tickets per authenticated user perrolling 24 hours, counting persistent tickets with statuses `PendingDelivery`, `Sent` or `DeliveryFailed`; if you exceed the limit, email does notIt's leaving.
- **FR-024**: If you exceed the ticket rate limit support-widget MUST show a recoverable message meaning-equivalent to `We could not send your support ticket right now. Please try again later.`
- **FR-025**: For messages without ticket intent, the existing FB-046 support RAG flow MUST continue to operate without regression.
- **FR-026**: Support-ticket delivery MUST use stable payload/result boundary so that future non-email transport canbe connected without changing the required user fields, widget placement or navigation.
- **FR-027**: MVP MUST NOT add an explicit ticket draft cancellation command; the draft only exists in the current page session before sending the ticket or reload/navigation.
- **FR-028**: Ficha MUST NOT add email templates, branded email rendering, new Portal page/tab/modal, operator inbox, ticket status management UI or ChatWebApp changes.

### Authorization and security

- **AUTH-001: Ticket flow is only available to authenticated Portal users through the existing ASP.NET Core Identity session and existing support-chat endpoint.
- **AUTH-002**: Support-chat submit remains state-changing POST/stream action with antiforgery protection and server-side validation messages, history/current-page payload and ticket fields.
- **AUTH-003**: Identity roles/policies does not change; a separate support/admin/operator role is not added to FB-066.
- **AUTH-004**: Ticket payload may contain PII/business-sensitive data; Serilog, metrics, Runtime Debug Panel and browser diagnosticsMust not contain full problem description, full contact value, raw email body, raw provider request/response, providersecrets, cookies, tokens or raw current page.
- **AUTH-005**: Logs may include correlation id, current user id/login hash or masked login, normalized criticality, contact method, message/contact lengths and delivery status category.
- **AUTH-006**: Email gateway secrets remain server-side and never appear in browser, support-widget history, ticket email body, Database seed values, `.env.example`, logs or Debug Panel.
- **AUTH-007**: Persistent `SupportTicket` records are owner-scoped by authenticated Identity user id; MVP does not expose a read/manage UI, and any future UI/API must enforce owner/support-role authorization before showing ticket details.

### Data and models

- Substances**: `SupportTicketDraft` as server-owned runtime/session concept with problem description, identity login, criticality, contactmethod, contact value, created/updated UTC, correlation id and field validation state; persistent `SupportTicket` entity with id,owner user id, identity login, problem description, normalized criticality, contact method/value, status, source page/pathsummary, correlation/idempotency key, transport key, recipient email, provider key/message id, safe failure category, created/submitted/sent/failed UTCtimestamps; `SupportTicketDeliveryRequest` as transport-agnostic payload; `SupportTicketDeliveryResult` with accepted/failed status and safe user message; DB-backedsetting `SupportTicket.RecipientEmail`.
- **Changes to ApplicationDbContext/EF Core models**: EF Core model/DbSet/configuration is required for persistent `SupportTicket`; EF Core is used only as runtime access to the `Database` scheme, without EF migrations.
- **Source of business data**: current Identity user/session, current support-chat history/page context and persistent `SupportTicket` records in shared MS SQL; the ticket is saved as a Portal MVP business record.
- **Business settings/tariffs/limits**: support receiver `artem.oganesyan@gmail.com` is stored in MS SQL as DB-backed runtime/provider setting; rolling 24-hour limit uses persistent `SupportTicket` records; plan capabilities/quotas is unchanged.
- **File configuration**: no new mandatory env variables are planned if an existing gateway/SmtpEmail email is usedconfiguration. Real Email Secrets are not added to tracked files; `.env.example` changes only if implemented.Introduces a new non-secret bootstrap name setting or placeholder.

### Database and Database Project

- **Affected Database Project Objects**: new `dbo.SupportTickets` table with FK on `AspNetUsers`, status check constraint, criticality/contactmethod constraints, idempotency/lookup indexes; seed/update existing DB-backed settings, e.g. `ProviderSettings` row for `ProviderKey = 'SupportTicket'`,`SettingKey = 'RecipientEmail'`, `ValueType = 'String'`, `Value = 'artem.oganesyan@gmail.com'`, active.
- **SQL security bindings**: SQL users/logins/server principals/role memberships are environment-specific and are not included in `Database.sqlproj` Build/DACPAC/schema sync.
- **Expected schema diff**: add `dbo.SupportTickets` with owner FK, status/criticality/contact constraints, idempotency key uniqueness per ownerwhere applicable, indexes for owner created UTC and rate-limit lookup; post-deploy data/settings diffreceiver if the row is not yet available.
- **Transfer/backfill/cleanup of data**: Support historical-chat conversations are not backfill; existing users start with empty `SupportTickets` history.
- **Risks of deleting/changing existing data**: destructive changes are not allowed. The main risks are to keep the PII-heavy ticketdetails without the necessary access/logging boundaries, incorrectly calculate rolling 24-hour limit, accidentally change existing`SmtpEmail` provider settings or event notification settings instead of adding isolated support-ticket recipient settings.
- **Remote target database for sync**: development/test MS SQL target used by the current Portal/compose environment; production sync is outside the current task and requires a separate owner confirmation/backup.
- **Checking plan after schema sync**: check for `dbo.SupportTickets`, constraints/indexes/FK, successful insert/update status smoke for `PendingDelivery -> Sent`and `PendingDelivery -> DeliveryFailed`, rolling 24-hour rate-limit query, active support-ticket recipient setting, immutability `SmtpEmail` secretreferences/enabled settings and no environment-specific SQL security objects in sync.

## Observations and errors

- **Logated events**: support ticket intent detected, ticket draft field accepted/missing/invalid, ticket delivery attempted, ticket delivery accepted, ticket delivery failed, ticket rate limit exceeded, duplicate submit suppressed, ticket flow degraded.
- **Runtime service debug panel**: can only be used for sanitized support-chat diagnostics under existing`SupportChat` source; details must be runtime-only, no DB persistence, no raw problem/contact/email body/current_page/provider payload.
- *User errors**: missing/invalid criticality/contact are shown as bot follow-up or inline widget validation; provider failure orTicket rate limit shows recoverable error message `We could not send your support ticket right now. Please try again later.`; success shows 24-hour contact promise.
- **Developer/operational errors**: missing recipient setting, disabled email gateway, provider unavailable, rate limit exceeded,validation mismatch and duplicate suppression logged via Serilog with correlation id/status category/latency without secrets andPII-heavy payloads.

## Criteria for success

### Measurable results

- **SC-001**: In 100% verified conversations with explicit ticket intent support-widget is included in the ticket collection flow and does not continue the usual RAG-only response.
- **SC-002**: The user can complete the ticket flow in 5 or less bot follow-up turns after providing theproblem description, criticality and contact preference; after the last valid mandatory field, sending beginswithout additional confirmation turn.
- **SC-003**: 100% of successfully completed ticket flows keep persistent `SupportTicket` record and send exactly oneplain-text email to configured support mailbox with problem description, Identity login, criticality and contactdetails.
- **SC-004**: 100% successful delivery confirmations inform the user that they will be contacted no later than 24 hours after sending.
- **SC-005**: 100% simulated provider-disabled/provider-failure/rate-limit-exceeded cases show a recoverable error and never show a success confirmation.
- **SC-006**: The user cannot send more than 3 support tickets for rolling 24 hours via MVP ticket flow.
- **SC-007**: 100% non-ticket support questions in regression checks continue using existing support-chat answer flow without starting ticket collection.

## Verification plan

- **Minimum local inspection**: perform `dotnet build Portal/Portal.csproj --no-restore`; because of the ZZXPH1ZZ/DACPAC change, perform a full Database-capable check through Visual Studio MSBuild with an SSDT, such as `MSBuild.exe Portal.sln /restore:false`.
- **Backend checks**: add/update `Portal.Tests` with filter `FB066` for ticket intent detection, server-owned draft fieldextraction/reuse, rejection of unvalidated LLM send decisions, Identity login inclusion, criticality normalization, contactvalidation, recipient setting read, persistent `SupportTicket` insert/status transitions, automatic send after final valid field,plain-text email payload, generated subject, current email gateway success/failure mapping, 3-per-24-hour rate limit frompersisted tickets, duplicate submit suppression, sanitized Serilog/Debug Panel details and non-ticket RAG regression.
- **UI checks**: add Playwright test `Portal.UiTests/FB-066-support-ticket-email.cs` via `Portal.UiTests/UiBrowserLauncher.cs`; check support-widget flow on `/Chats`, explicitticket intent, missing-field prompts, all-fields-in-one-message auto-send path, success confirmation with 24-hour copy,rate-limit/provider failure copy, no text/control overlap on desktop/mobile, no direct browser call to email gateway.
- **Pre-fix UI Verification for Bugfix**: It doesn't apply.
- **Post-fix UI Verification for Bugfix**: It doesn't apply.
- **Git branch/commit for bugfix**: It doesn't apply.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_066_support_ticket_email`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: Not applicable if you use an existing email gateway configuration. If implementation is addednew non-secret setting name or support-specific API key placeholder update `Portal/.env.example` and `Util/.env.portal.example` with safeplaceholders and no real secrets.
- **Database checks**: check `Database/dbo/Tables/SupportTickets.sql`, inclusion in `Database.sqlproj`, constraints/indexes/FK, seed/settings diff for `SupportTicket.RecipientEmail`, no EFZmigrations, no environment-specific SQL users/logins/role memberships, post-sync smoke insert/update/query for target DB.
- **Feature Backlog closeout**: after successful checks update exactly item `FB-066` in `docs/Feature-Backlog.md` on `[x]` and turn onchange to final commit; if item remains `[ ]`, specify blocker and do not call feature completed.

## Assumptions

- Support ticket MVP retains persistent ticket records with delivery statuses, but does not add operator inbox, status-management UI or manual support workflow.
- The current authenticated Identity login is the source of truth for the login field; the user must not manually enter his login in a normal Portal script.
- Explicit cancellation of ticket draft is not included in the MVP; the user can terminate the unfinished draft via reload/navigation, as the draft does not persist.
- The LLM can help recognize intent and retrieve candidate values, but is not the authority to send a ticket; the server validates the draft and runs delivery itself.
- Supported criticality values for MVP: `Critical`, `High`, `Medium`, `Low`; accurate synonyms and language handling can be expanded during planning/tests without changing field semantics.
- Contact phone validation uses a permissive international/US-friendly shape sufficient to catch obviously invalid input; strict phone verification/OTP is out of scope.
- Existing email gateway can operate in LocalTest or External mode; user-facing success means the gateway accepted the message for delivery, not guaranteed human read receipt.
- Future non-email transport will reuse the same support-ticket payload/result semantics; choosing or configuring that transport is outside FB-066.
