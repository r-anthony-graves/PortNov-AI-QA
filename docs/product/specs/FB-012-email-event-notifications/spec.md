# Feature specification: Email notifications on chat template events

**Feature Branch**: `FB-012-email-event-notifications`  
**Created.**: 2026-05-17  
**Status**: Draft  
**Input description**: "ZFB-012: Email notifications for chat template events. In the editor of Chat Templates addEvents tab, general event list for ZZXPH1ZZ/ZZXPH2ZZ, email delivery channel, several email addresses with mandatoryconfirmation of the subscription with a one-time code, and these events are transmitted through placeholders in the body of an email message.

## Purpose and boundaries

- **Purpose of the user script**: an authorized Portal user configures a specific chat template event.whereby the system sends email notifications to confirmed addresses so that the owner or trusted recipientsautomatically receive the results of important events without manually checking dashboard.
- **Outside the region**: webhook delivery channel refers to `FB-013` but uses the same general list of events andplaceholder dictionary; dialog export refers to `FB-036`; SMS event notifications, campaign notifications,billing/limit notifications, WYSIWYG email builder, provider admin UI, delivery callbacks beyond initial accepted/failed status,manual resend completed-session email from dashboard and cross-tenant/team subscriptions are not included in FB-012.
- **User roles affected**: Authorized Portal user as chat template owner and notification configurerthe recipient of the email subscription as the owner of the confirmed address; the end client of ChatWebApp does not receive a new UI;Administrator only for operational diagnostics without new admin UI.
- **BRD compliance**: `docs/Product.Name-BRD.md` Sections 4 "Review of the Decision" regarding actions after the chat, 5.0 "General"Architectural Requirements: Database Configuration, 5.6 Actions to End Chat, 5.7 Notifications and Distributions6.2 U.S.-007 "Actions upon completion", 8 "Fare plans (MVP)" in the part of paid delivery capabilities.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-012: Email Notifications for Chat Template Events`; general event catalog is aligned with future `ZFB-013: Webhooks for Chat Template Events`.
- **Bug Backlog Compliance**: This is a backlog feature, not a bugfix.
- **Git workflow**: current branch `FB-012-email-event-notifications`.
- **MVP/US market/out-of-scope check**: the feature is included in the MVP for the US market because BRD requires email action after completionchat, and address confirmation reduces the risk of sending the collected data to an erroneous or someone else's email. UI and default copyEnglish/business-facing remains for the U.S. market; the legal valuation of HIPAA/regulated workflows remains out of scope.

## Clarifications

### Session 2026-05-17

- Q: How to store email recipients for Events? A: Email recipients are stored at the chat template level and are used by all the included email events of this template.
- Q: What placeholders to support for collected data? A: Fixed event/session placeholders plus dynamic `{{data.fieldName}}` from collected JSON data.
- Q: How to limit email event notifications on rates? Add DB-backed capability `EventEmailNotifications`: Free off, Basic/Gold on by default.
- Q: What are the end-to-end events in FB-012? A: All events of the general catalog ZZXPH7ZZ/ZZXPH8ZZ: `Chat Completed`, `Chat Started`, `Chat Abandoned / Inactivity Timeout`, `Attachment Uploaded`, `Operator Attention Needed`, `Chat Failed`.
- Q: How to determine the timeout for a `Chat Abandoned / Inactivity Timeout` event? Global DB-backed setting `ChatEvents.AbandonedTimeoutHours`, default `1` hour after last activity without completion.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: The existing `Chats/Create` and `Chats/Edit/{id}` get a new `Events` tab next to the current `Template` and `Links`. No new sidebar/topbar item is added.
- **Shapes affected**: event inclusion form and email channel; email setting form subject/body template; add-on formemail addresses; one-time confirmation code input form; actions resend code, disable/remove recipient, save eventnotification settings.
- **Affected tables/lists**: a list of events in `Events` tab with event name, description, email enabled state and delivery summary;single list of email recipients at chat template level with status `Pending confirmation`, `Confirmed`, `Disabled` and secure maskeddisplay. This list is used by all included email events of this template.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: sidebar, topbar, profile menu and global search remain unchanged; breadcrumbs remain in the context of `Chat Templates` -> current template -> `Events`.
- **UI alternatives that require harmonization**: no; the owner has explicitly selected the `Events` tab within the Chat Templates, and the export is placed in a separate FB.
- **Selected and agreed decision**: `Events` tab is part of the existing chat template editor. The tab is visible onCreate and Edit; prior to first saving template controls inside `Events` disabled/read-only with understandable inactive state becauseSubscriptions must be linked to the stored template id. After saving, the user can select an event.Enable email delivery, add template-level confirmed recipients, and configure email body with placeholders per event.
- **Component style**: use existing `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap grid/forms/buttons/table,Current chat template tabs partial `_EditorTabs.cshtml`, Font Awesome icons for actions and without the new frontend framework/build pipeline.
- **Portal UI Conventions**: `Events` added via standard tabs pattern from `docs/Portal-UI-Conventions.md`; ZZXPH2Z recipientuses a common confirmation dialog if an action disables an active subscription or deletes a recipient; success/warning/errorSave, send code, confirm code, and delivery settings are shown using standard notification stack.ZZXPH2ZZ/ZZXPH3ZZ is not used.

## User scripts and check *(required)*

### User History 1 - Enable email notifications for chat events (Priority: P1)

The user opens the chat template, goes to the `Events` tab, includes one or more events from the generalConfigures the email body with placeholders for each selected event and saves the email channel.

**Why is this a priority?**: event notifications are the main subject of FB-012; `Chat Completed` remains a mandatory MVP event, but the owner chose end-to-end email delivery for the entire general directory already in FB-012.

**Independent verification**: create or open a stored chat template, enable each shared directory event,Save email subject/body with supported placeholders, call the appropriate test runtime trigger and make sure thatDelivery attempt is created only for this purpose template/event.

**Acceptance scenarios**:

1. **Dano.** The user owns the stored chat template, ** when** he opens the `Events` tab, ** then** he sees a general list of events, and each event is available for email delivery configuration.
2. **Dano.** The user has enabled the event and entered a valid email body with `{{session.collectedDataJson}}` or `{{data.fieldName}}`, ** when** he savessettings, **then** the system saves settings for this template/event and shows success notification.
3. **Dano.** The email body contains unsupported placeholder, ** when** the user saves settings, ** then** Portal shows inline validation error and does not save a invalid template.
4. **Dano.** Runtime event from common directory originated for template with email delivery enabled, **when** eventThe system generates the email via the stored template event body and creates a delivery attempt for theEach confirmed recipient.

---

### User history 2 - Confirm subscription address (Priority: P1)

The user adds one or more email addresses for notifications, and each address becomes active only after entering a one-time code sent to that address.

**Why is this a priority?**: Notifications may contain collected business data and PII, so you cannot send an eventemails to unverified addresses; one confirmed list of addresses must serve all included email eventsThe current chat template.

**Independent verification**: add a new address, verify the status of `Pending confirmation`, enter the wrong code, then the correct code and check the transition to `Confirmed`.

**Acceptance scenarios**:

1. **Dano.** The user adds a valid email address to the `Events` tab, ** when** he submits the form, **then**the system creates a template-level pending recipient, sends a one-time code to the added address and does not use thisaddress for event notifications prior to confirmation.
2. **Dano.** The recipient is located in `Pending confirmation`, ** when ** the user enters incorrect, expired or already used code, ** then ** Portal shows an understandable error and the address remains unconfirmed.
3. **Dano.** The recipient received the current one-time code, ** when** the user enters it into the `Events` tab, ** then** the address becomes `Confirmed` and becomes available for future email notifications.
4. **Dano.** template has several confirmed recipients, ** when** any email event enabled with runtime supportedThe system creates a separate delivery attempt record for each active confirmed recipient.

---

### User Story 3 - Manage shared event list and placeholder data (Priority: P1)

The user sees a single event directory that will be used by the email channel in FB-012 and the webhook channel in FB-013, and understands which placeholders are available in the message template.

**Why is this a priority?**: Email and webhook must transmit the same event data via different channels, otherwise FB-013 will receive an incompatible model.

**Independent verification**: Open the `Events` tab and check that event names and placeholder help describe the same.Source data for email body and future webhook body, including dynamic `{{data.fieldName}}` placeholders from JSON collected data.

**Acceptance scenarios**:

1. **Dano.** The user has opened `Events`, ** when** browses the event catalog, **then** sees the general list: `Chat Completed`, `Chat Started`, `Chat Abandoned / Inactivity Timeout`, `Attachment Uploaded`, `Operator Attention Needed`, `Chat Failed`.
2. **Dano.** The user edits the email body, ** when** opens the placeholder help, **then** Portal showssupported placeholders minimum for event metadata, chat/template metadata, session metadata, raw collected data JSON,dynamic data values collected in `{{data.fieldName}}` format and owner-facing session link.
3. **Dano.** Any event from the general directory is included for template, ** when** corresponding runtime triggere-mail delivery uses the same placeholder dictionary and delivery pipeline as the others.events.

---

### User History 4 - Securely disable or delete recipient (Priority: P2)

The user disables or deletes the email recipient so that future events are no longer sent to that address.

**Why is this a priority?**: The owner must quickly stop delivering notifications to outdated or erroneous addresses.

**Independent verification**: The confirmed receiver is deactivated through a confirmed action, after which the new event does not create a delivery attempt for that address.

**Acceptance scenarios**:

1. **Dano.** Recipient is confirmed and active, ** when ** the user selects disable/remove and confirms the action, ** then ** the address ceases to receive future notifications.
2. **Dano.** The pending recipient is not confirmed, ** when** the user deletes it, **then** the pending code becomes invalid and the address disappears from the active recipients list.
3. **Dano.** Delivery attempts already exist, ** when** the user deletes the recipient from future subscriptions, **then** the history of delivery attempts is saved for audit without resending.

### Border cases

- Chat template not yet saved: `Events` tab is visible, but event settings and recipients are locked until template id appears.
- The user attempts to open or change the `Events` settings of someone else's template via a direct URL.
- Email address is empty, incorrect format, too long, template/channel has already been added for this purpose or differs only in register.
- Confirmation code expired, was used, exceeded the number of attempts to enter or the user requested a new code.
- Confirmation email provider is not available: a pending recipient is created only if the user receives an understandable recoverable status; the system should not silently consider the address to be confirmed.
- Event notification body is empty, too long, contains unsupported placeholders or unsafe HTML/script markup.
- The same runtime event occurrence is republished for the same session/attachment/operator state: the system must not create duplicate successful notifications for the same event occurrence/channel/recipient..
- `Chat Abandoned / Inactivity Timeout` uses global DB-backed setting `ChatEvents.AbandonedTimeoutHours` with default `1` hour after last activity withoutcompletion; if the session later becomes completed, the system must not rename or delete the already created session.abandoned notification history.
- A `Attachment Uploaded` event may occur several times in a single session; each attachment occurrence must have a separate event occurrence id.
- The `Operator Attention Needed` event may be repeated with new client messages or handoff errors; the duplicate guard must distinguish new occurrences from reprocessing the old occurrence.
- `Chat Failed` shall not disclose technical stack traces or provider/internal errors in user-facing email body unless owner explicitly adds safe failure category placeholder.
- Collected data JSON is missing, empty, partial, contains nested objects or long values; rendering shouldMaintain the validity of the email body and do not break the UI. An unfilled `{{data.fieldName}}` should not fall with a runtime delivery error, butmust be rendered by a predictable empty or fallback value.
- Template does not have confirmed recipients: event settings can be saved, but delivery is not sent and is logged as no confirmed recipients.
- Provider secrets, raw confirmation codes, raw collected data and raw recipient email should not be included in Serilog.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST add the `Events` tab to the existing chat template editor next to `Template` and `Links`.
- **FR-002**: The `Events` tab MUST use a single event catalog for FB-012 and FB-013 with values `Chat Completed`, `Chat Started`, `Chat Abandoned / Inactivity Timeout`, `Attachment Uploaded`, `Operator Attention Needed`, Z`Chat Failed`.
- **FR-003**: FB-012 MUST implement end-to-end email notification delivery for all general catalog events: `Chat Completed`, `Chat Started`, `Chat Abandoned / Inactivity Timeout`, `Attachment Uploaded`, `Operator Attention Needed`, `Chat Failed`.
- **FR-004**: The system MUST allow the template owner to turn on/off email delivery per event for their chat template.
- **FR-005**: The system MUST allow the template owner to configure the email subject and email body for event notification; the message body is the primary carrier for placeholder data.
- **FR-006**: Email body MUST support placeholders from the general event payload dictionary, minimum `{{event.name}}`, `{{event.occurredUtc}}`, `{{chat.title}}`, `{{session.id}}`, `{{session.status}}`, `{{session.startedUtc}}`, `{{session.completedUtc}}`, ZZZXPH7Z, ZZZZZZZ.
- **FR-006a**: General event payload dictionary MUST support dynamic `{{data.fieldName}}` placeholders forTop-level values collected data JSON; the same placeholders should be available to the future webhook POST body in FB-013.
- **FR-007**: Placeholder dictionary MUST be a common contract for FB-012 email body and FB-013 webhook POST body; FB-012 does not add webhook UI or webhook delivery.
- **FR-008**: The system MUST validate unsupported placeholders, required subject/body, max lengths and unsafe HTML/server-side before save.
- **FR-009**: Email body MUST pass safe HTML allowlist sanitization on save or render if HTML formattingActive scripts, event-handler attributes and unsafe links must not be saved, displayed or sent.
- **FR-010**: The system MUST allow you to add one or more email recipients for event notifications as part of owner-scoped template settings.
- **FR-010a**: Email recipients MUST be stored at the chat template level and used by all included email events of this template; FB-012 does not add separate per-event recipient lists.
- **FR-011**: Each added email recipient MUST receive a one-time confirmation code to that address and remain inactive until successful confirmation.
- **FR-012**: Confirmation code MUST be disposable, have a limited duration, limit the number of attempts andthe possibility of resend disabling the previous active code for that recipient.
- **FR-013**: Only recipients with `Confirmed` status and active subscription state can receive event notifications.
- **FR-014**: The system MUST allow the owner to disable or delete the recipient from future notifications; past delivery attempt history is retained.
- **FR-015**: When processing any general directory event, the system MUST render email subject/body separately for eachconfirmed recipient and create delivery attempt record with event occurrence id, template id, event type, channel ZZXPH0Z,recipient reference, status, timestamps and provider result category.
- **FR-016: The system MUST prevent duplicate successful delivery attempts for one event occurrence, channel and recipient.
- **FR-017**: If the event is enabled but confirmed recipients are not available, the system MUST not execute the provider send and mustfix the diagnostic state without user-facing errors for the end client.
- **FR-017a**: Each common directory event must have a runtime trigger and event occurrence identity:session id for `Chat Started`, `Chat Completed`, `Chat Abandoned / Inactivity Timeout`, `Operator Attention Needed`, `Chat Failed`; attachment id plus session id for `Attachment Uploaded`.
- **FR-017b**: Runtime trigger for `Chat Abandoned / Inactivity Timeout` MUST use global DB-backed setting `ChatEvents.AbandonedTimeoutHours`; baseline default value - `1` hour after `last activity` session without completion.
- **FR-018**: The system MUST show save/confirm/resend/disable/remove results via standard Portal notification stack.
- **FR-019**: The system MUST store business-managed event notification settings in MS SQL via Database project; YAML/JSON/static config for events, templates or subscriptions is not allowed.
- **FR-020**: FB-012 MUST NOT add export, SMS notifications, webhook endpoint fields, webhook POST delivery, campaign notifications or a new sidebar item.
- **FR-021**: Email delivery MUST use the existing Portal email delivery/provider abstraction where applicable.FB-014 link delivery services are reused, event notifications must have separate event template/subscription/delivery-attemptentities rather than mixing with link-send templates.
- **FR-022**: The system MUST use DB-backed plan capability `EventEmailNotifications` for email event notifications; baselineseed: Free disabled, Basic enabled, Gold enabled. The entitlement check is performed by the server-side, and the UI showsdisabled/blocked state.

### Authorization and security

- **AUTH-001**: Access to the `Events` tab and event notification settings are only authenticated Portal users via ASP.NET Core Identity.
- **AUTH-002**: The user can read and change event settings, recipients, confirmation state and delivery history only for chat templates belonging to his Identity user id.
- **AUTH-003: All POST/state-changing actions, including save event settings, add recipient, resend code, confirm code, disable/remove recipient, require antiforgery validation and server-side validation.
- **AUTH-004**: Confirmation code verification validates recipient ownership through the current template owner context and never reveals whether an address is subscribed under another owner/template.
- **AUTH-005**: Recipient email and event payload data are PII/business-sensitive; UI may display masked recipient values where possible, and Serilog must not write raw recipient emails, raw confirmation codes, raw email bodies, full collected data JSON or provider secrets.
- **AUTH-006**: Email confirmation codes must be stored as non-reversible hashes or equivalent secure representation, not as raw reusable codes.
- **AUTH-007**: Owner-facing session links in notifications must require authenticated Portal access and owner authorization; public client chat links/passwords must not be injected into event notification templates by default.

### Data and models

- **Substances**: `NotificationEventType`/catalog entry (event key, display name, description, runtime trigger, event occurrence identity rules), `ChatTemplateEventNotificationSetting` (owner, chat template, event type, channel, enabled, subject/body template, timestamps), `EventNotificationRecipient` (owner, chat template, normalized email, masked email, status, confirmed timestamp, disabled/deleted timestamps), `EventNotificationConfirmationCode` (recipient, hashed code, expires, attempts, consumed timestamp), `EventNotificationDeliveryAttempt` (event occurrence, event type, channel, recipient, provider status, failure category, timestamps), existing `ChatTemplate`, `ChatSession`, `ChatSessionStructuredDataState`, `ChatSessionAttachment`.
- **Changes to ApplicationDbContext/EF Core models**: runtime EF Core models/DbSets/configuration is required for event notification settings, recipients,confirmation codes and delivery attempts; EF Core is used only as runtime access to the `Database` scheme, without EFmigrations.
- **Source of business data**: shared MS SQL database via EF Core runtime access in `Portal`; ChatWebApp writes ZZXPH1Z statec the same database or calls an existing internal boundary, and Portal handles owner-scoped notification delivery.
- **Business settings/tariffs/limits**: event catalog, enabled channels, template-level settings, delivery attempts, runtime setting`ChatEvents.AbandonedTimeoutHours` and plan capability `EventEmailNotifications` are stored in the database; provider enabled state and SMTP settings reuse existingDB-backed provider/runtime settings where available. Baseline capability values: Free disabled, Basic enabled, Gold enabledabandoned timeout default is `1` hour.
- **File configuration**: no new mandatory env variables are planned if existing ZZXPH0ZZ/email provider settingsFrom FB-014 cover sending email. If implementation introduces a separate event email provider key, `Portal/.env.example` and`Util/.env.portal.example` must obtain safe placeholders without real secrets; `ChatWebApp/.env.example` does not change if delivery remains in Portal.

### Database and Database Project

- **Affected Database Project Objects**: new tables/constraints/indexes for event catalog/settings, email recipients, confirmation codes,delivery attempts; seed rows for common event catalog, `EventEmailNotifications` plan capability baseline and `ChatEvents.AbandonedTimeoutHours = 1`; foreign keys at`AspNetUsers`, `ChatTemplates`, ZZXPH4ZZ/event occurrence source where applicable; indexes for owner/template/event lookup and duplicate delivery guard.
- **Expected schema diff**: add DB-backed common event catalog, owner-scoped email notification settings per chattemplate/event/channel, template-level recipient confirmation state, hashed confirmation code records, email delivery attempthistory, `EventEmailNotifications` capability seed/update for Free/Basic/Gold, ZZXPH1Z runtime setting default `1` and uniqueness/index constraintsfor recipient duplicates per template and event occurrence delivery idempotency.
- **Transfer/backfill/cleanup of data**: existing users start with no event notifications enabled; seed only common event catalog/default body template if needed; no backfill of historical sessions.
- **Risks of deleting/changing existing data**: destructive changes are not allowed; primary risk is incorrect foreign keys oridempotency constraints blocking valid notifications. Existing ZZXPH0ZZ/ZZXPH1ZZ from FB-014 must not be repurposeddestructively.
- **Remote target database for sync**: development/test MS SQL target used by the current Portal/compose environment; production sync is outside the current task and requires separate confirmation/backup.
- **Checking plan after schema sync**: check for event catalog rows, settings/recipient/code/delivery tables, owner/template FKs, duplicaterecipient constraints, delivery idempotency constraint, no EF migrations, successful insert/select smokesetting, pending recipient, confirmed recipient and delivery attempt.

## Observations and errors

- **Logated events**: event settings saved, recipient added, confirmation code sent, confirmation succeeded/failed/expired, recipient disabled/removed, event received, notification skipped no confirmed recipients, template render failed, provider accepted, provider failed, duplicate delivery suppressed, forbidden owner access.
- **User errors**: inline validation for subject/body/placeholders/email/code; notification stack for save/send code/confirm/disable/remove; understandable states for disabled channel, unavailable event source, provider unavailable, expired code and no confirmed recipients.
- **Developer/operational errors**: database save failures, provider failures, event payload missing required data, sanitization/rendering failuresand idempotency conflicts logged via Serilog with correlation context, IDs and failure categories, without secrets/PII/rawpayload.

## Success criteria * (required)*

### Measurable results

- **SC-001**: The user can enable email notification for `Chat Completed`, add and confirm at least one recipient in 5 minutes with the available email provider.
- **SC-002**: 100% event notifications for all public catalog events are sent only to recipients with status`Confirmed` and only with enabled `EventEmailNotifications` capability; pending/disabled/deleted recipients and disabled-plan users do not receive providerdelivery attempts.
- **SC-003**: Unsupported placeholders and invalid email/code inputs are blocked until saved or confirmed with understandable error without loss of input data.
- **SC-004**: Reprocessing the same event occurrence does not create more than one successful delivery attempt per recipient.
- **SC-005**: UI tabs `Events` passes desktop and mobile check without overlapping text/controls, with correct statesFor unsaved template, empty recipients, pending confirmation, confirmed recipient and validation errors.
- **SC-006: Session without completion creates ZZXPH0Z notification occurrence after configured timeout; in default settings, this occurs after 1 hour of inactivity without completion.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: add/update `Portal.Tests` with filter `FB012` for event catalog, owner authorization, settingsvalidation, placeholder validation/rendering, HTML sanitization, confirmation code lifecycle, recipient status rules, triggerhandling for every catalog event, `ChatEvents.AbandonedTimeoutHours` default/settings behavior, duplicate delivery guard and provider failure paths.
- **UI checks**: add feature-specific Playwright tests to `Portal.UiTests/FB-012-email-event-notifications.cs`: `Events` tab appears in chat template editor,unsaved template disabled state, enable/configure events from the common catalog, add recipient pending state, confirm codesuccess/failure UI, validation errors, disable/remove receive confirmation, desktop/mobile layout. Tests should only run the browservia `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB012`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: not applicable if an existing email delivery configuration from FB-014 is used;implementation adds separate event email provider variables, update `Portal/.env.example` and `Util/.env.portal.example` safe placeholders andverify no real secrets.
- **Database checks**: schema text tests for new tables/catalog/constraints/indexes, Database project inclusion checks, controlled schema compare/sync to development/test MS SQL target, post-sync smoke insert/select for setting, recipient confirmation and delivery attempt.

## Assumptions

- Runtime source events for the full catalog are available or added in FB-012 through existing shared DB/internal boundaries; Portal receives or observes them with stable event occurrence identities before email delivery.
- `ChatEvents.AbandonedTimeoutHours` is a business-managed runtime setting in MS SQL with default `1`; implementation may use an application constant only as bootstrap fallback before DB settings load.
- Confirmation code lifetime defaults to a short operational window such as 15 minutes, with resend replacing the previous active code; exact numeric limits may be finalized in planning without changing user scope.
- Email body may contain business/PII data from collected JSON because the owner explicitly configures the template and each recipient confirms control of the destination address.
- FB-012 owns the shared event catalog/placeholder dictionary contract; FB-013 will add webhook channel using the same catalog and payload dictionary without redefining event names.
- Existing FB-014 email delivery infrastructure is available or can be reused/adapted; FB-012 does not create a second unrelated SMTP configuration if the existing provider contract is sufficient.
- `EventEmailNotifications` is a business-managed plan capability in MS SQL; it is not hardcoded into UI or source code beyond the canonical capability key.
