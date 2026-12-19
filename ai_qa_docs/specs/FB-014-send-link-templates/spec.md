# Specification of the feature: Sending links to customers

**Feature Branch**: `FB-014-send-link-templates`  
**Created.**: 2026-05-15  
**Status**: Draft  
**Input description**: "ZFB-014: sending a link must be done from the Edit chat screen -> Links -> Actions viapop-up window with choice of transport and template - email/sms. To customize templates, you need to add a menu item on the leftTemplates where you can set templates in HTML format for email and text for sms. It is necessary to realize the possibility of choicethe default template that will be automatically selected when sent.

## Purpose and boundaries

- **Purpose of the user script**: An authorized Portal user sends an already created chat link to one clientvia email or SMS directly from `Edit chat -> Links -> Actions`, selecting transport and template in the pop-up window, and custom templates in advanceConfigures on a separate page `Templates`.
- **Outside the region**: mass mailings and campaigns; import of contacts; shipment planning; completion actionscompletion of chat; webhooks; WYSIWYG template editor; A/B- template tests; provider admin UI; email selectionAPI provider in UI; retries and carrier/provider callback lifecycle beyond initial send attempt; team accounts and sharedTemplates between users.
- **User roles affected**: an authorized Portal user as the owner of the template/link chat and sender of the invitation;end client as recipient of email/SMS; system administrator/operator for operational diagnostics onlyprovider/quota/config errors without new admin UI.
- **BRD compliance**: implements `docs/Product.Name-BRD.md`, Sections 5.7 Notifications and Linking, 6.2 US-008 Send Link, 5. 0General architectural requirements: configuration in the database, 8 Tariff plans (MVP) in terms of SMS availability and quotasmessages.
- **backlog correspondence**: implements `docs/Feature-Backlog.md`, `ZFB-014: Sending links to customers' from the "Actions after completion" section.
- **Bug Backlog Compliance**: This is a backlog feature, not a bugfix.
- **MVP/US market/out-of-scope check**: the feature is included in the MVP for the U.S. market because the BRD requires sending a link to the client over theemail/SMS with customized templates. Out-of-scope BRD does not expand: native mobile apps, teamAccounts, direct billing, formal SLA and mass campaigns are not added.

## Clarifications

### Session 2026-05-15

- Q: Scope delivery of email/SMS to FB-014? A: Real delivery of email and SMS to FB-014: email via provider abstraction, SMS via Twilio abstraction, plus secure local/test adapter.
- Q: Receiver PII storage in send history? A: Store full normalized email/phone in `LinkSendAttempt`, display masked value in UI, and do not log raw values.
- Q: HTML policy for email templates? A: Allow only safe HTML allowlist; sanitize on save, store/preview/send sanitized HTML.
- Q: Removal of default template? A: Disable deletion of default template until the user assigns another default.
- Q: Email delivery provider for MVP? → A: SMTP provider in FB-014, with abstraction for future API providers.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: existing `Chats/Edit` page with `Links` tab; new `Templates` page accessible from leftsidebar; possibly a read-only/history fragment on the `Links` tab for the latter send status, as long as it does not overload the action grid.
- **Shapes affected**: modal `Send link` from `Links -> Actions`; forms of creating / editing email template and SMS template; state-changing actions `Save template`, `Set as default`, `Delete template`, `Send link`.
- **Affected tables/lists**: the list of chat links on the `Links` tab receives action `Send`; the list of templates on the `Templates` page shows transport, name, default badge, updated timestamp and actions edit/set default/delete.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: sidebar gets a new `Templates` next to ZZXPH1ZZ/ZZXPH2ZZ; breadcrumbs for a new page go in the context of `Templates`; topbar, profile and global search do not change.
- **UI alternatives that require harmonization**: No; the owner explicitly chose the popup from `Edit chat -> Links -> Actions` and the separate sidebar `Templates`.
- **Selected and agreed decision**: send from the action selected chat link row in the `Links` tab; modalcontains a selection of `Email/SMS` transport, recipient field, template dropdown, preview/rendered content and primary action `Send`.Template dropdown automatically selects the default template of that transport.
- **Component style**: use existing `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap grid/forms/buttons/table/modal and Font Awesome icons. Do not add a new UI framework, icon package or frontend build pipeline.
- **Portal UI Conventions**: tabs remain in the existing chat template editor pattern; modal must not break the `Links` tabURL-state; destructive delete template uses common confirmation dialog; success/error results of sending and savingTemplates are displayed via standard notification stack, not page-width banners or native `alert`.

## User scripts and check *(required)*

### User Story 1 - Send a link to one client (Priority: P1)

The user opens the existing chat template, goes to `Links`, selects action `Send` from the desired link and sends it to one client via email or SMS with the selected template.

**Why is this a priority?**: This is the main script of FB-014 and BRD US-008; without it, the user must copy the link and submit it manually outside the Portal.

**Independent verification**: create or use an existing chat link, open the `Send link` modal, selectTransport / template, specify recipient and get user-facing successful or correctly explained failure without reloading the page.

**Acceptance scenarios**:

1. **Dano.** The user has a chat template with an active chat link, ** when ** he selects `Links -> Actions -> Send`, ** then ** Portal opens the modal sending for the selected link and shows the full URL in the context of modal.
2. **Dano.** The user has available email transport and default email template, ** when** he selects email and entersvalid email of the recipient, **then** template dropdown is automatically selected to default email template and sentCreates a send attempt.
3. **Dano.** The user has available SMS transport and default SMS template, ** when** he selects SMS and entersvalid phone number of the recipient, **then** template dropdown is automatically selected on default SMS template and sentCreates a send attempt.
4. **Dano.** provider, quota or validation rejects sending, ** when** user clicks `Send`, **then** modalor the notification shows an understandable reason, and the user can fix recipient/template/transport without losing the entered data.

---

### User Story 2 - Set up email and SMS templates (Priority: P1)

The user opens a new sidebar `Templates` and creates or edits templates: HTML body and subject for email, plain text body for SMS.

**Why is this a priority?**: The sending of a link should be repeatable and branded, rather than depending on manual text input each time it is sent.

**Independent verification**: create email template and SMS template, save them, see them in the list and select `Send link` modal only for the corresponding transport.

**Acceptance scenarios**:

1. **Dano.** The user opens `Templates`, ** when** he creates an email template with name, subject and HTML body containing `{{link_url}}`, **then** template is saved and appears in the list of email templates.
2. **Dano.** The user creates an SMS template with name and plain text body containing `{{link_url}}`, ** when** he savesThe form **then** template appears in the list of SMS templates and does not accept HTML-only formatting as mandatory.opportunity.
3. **Dano.** template body does not contain placeholder `{{link_url}}`, ** when** the user tries to save template forWhen sending links, **then** Portal shows validation error and does not save template as suitable for link send.
4. **Dano.** The user saves an email template with HTML that contains an insecure markup, **when** PortalThe system uses safe HTML allowlist sanitization, saves sanitized HTML and uses it.It is for preview and sending.
5. **Dano.** The user tries to open, change or delete the template of another owner through a direct URL, ** when ** the request is processed, ** then ** other people's data is not disclosed or changed.

---

### User Story 3 - Use the default template (Priority: P1)

The user marks one email template and one SMS template as default, so that each time Portal sends, it automatically selects the correct template after selecting the transport.

**Why is this a priority?**: The default template reduces the number of actions in sending and makes the script fast for repeated invitations.

**Independent verification**: Assign default template for email and SMS, open send modal and make sure that the selected default applies separately for each transport.

**Acceptance scenarios**:

1. **Dano.** The user has several email templates, ** when** he selects one of them default, **then** all subsequent email send modals for his links open this template automatically selected.
2. **Dano.** The user has several SMS templates, ** when * he chooses one of them default, ** then * SMS transport selects this SMS template and does not change the email default.
3. **Dano.** The user tries to delete his default template, ** when ** no other user is assigned for this transport.default, **then** Portal blocks the deletion and asks to assign another default template first.

---

### User Story 4 - Consider the quota and sending status (Priority: P2)

The system checks the availability of transport and the quota of messages before sending, records the result of the initial send attempt and shows the user a safe diagnosis.

**Why is this a priority?**: FB-014 clearly requires the inclusion of messages in the quota, and SMS availability depends on the tariff and provider configuration.

**Independent verification**: bring the test user to the message limit or use the tariff without SMS, then make sure that send action is blocked by a clear user-facing result and does not create unnecessary expense.

**Acceptance scenarios**:

1. **Dano.** The user has reached the monthly message quota, ** when** he tries to send a link via email or SMS, **then** the sending is blocked before contacting the provider and the quota is not rewritten.
2. **Dano.** The user tariff does not allow SMS, ** when** he selects SMS to modal, **then** Portal shows disabled/blocked state with an understandable reason and does not allow sending.
3. **Dano.** The provider received the message for sending, ** when ** Portal completes the send attempt, ** then ** the system records the quota expense and shows the success notification.
4. **Dano.** the provider returned the error before receiving the message, ** when ** Portal completes the send attempt, ** then ** the system fixes the failed status without writing off the successful-send quota and shows the recoverable error.

### Border cases

- Chat template does not have active links or selected link inactive/limit reached/password protected: send modal should explicitly showWhat link is being sent, and do not send an unavailable link without clear warning.
- The user opens `Send link` from direct/old tab state after deleting the link.
- Email recipient is empty, incorrect format or too long.
- SMS phone number is empty, incorrect format, does not look like a US-compatible E.164/normalizable phone number or is too long.
- Template removed or default changed in another browser tab between opening modal and pressing `Send`.
- The user tries to remove the default template; the deletion must be blocked until another default template of the same transport is assigned.
- Rendered content exceeds the transport limit after substitution of variables, for example, SMS becomes too long for the permissible business limit.
- The user quickly presses `Send` several times; the system must not create duplicate successful attempts for a single browser submit.
- Provider credentials/settings is missing or transport is temporarily turned off in business settings.
- HTML email template contains a potentially dangerous markup; Portal must apply safe HTML allowlist sanitization on save, and preview and sending use only sanitized HTML.
- Logs and UIs must not disclose provider secrets, raw provider credentials, password-protected link password, or the recipient’s unnecessary PII.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST add action `Send` for each chat link row in the `Links` tab of the existing `Chats/Edit` UI.
- **FR-002**: Action `Send` MUST open the modal with the context of the selected link, ZZXPH1ZZ/ZZXPH2ZZ transport selection, recipient field, template dropdown, preview/rendered content and primary action sending.
- **FR-003**: Template dropdown MUST filter templates over the selected transport and automatically select the default template of the current user for that transport.
- **FR-004**: In the absence of a custom default template, the system MUST use the fallback default template system for the respective transport.
- **FR-005**: The system MUST allow the user to manually select another template of the same transport before sending.
- **FR-006**: The system MUST validate recipient server-side: email for email transport, phone number for SMS transport.
- **FR-007**: The system MUST render template from the selected chat link URL and supported placeholders, including a minimum of `{{link_url}}`, `{{chat_title}}` and `{{recipient}}` where applicable.
- **FR-008**: The system MUST ensure that the message sent contains the selected chat link URL after rendering; template without `{{link_url}}` cannot be stored as link-send template.
- **FR-009**: The system MUST add sidebar `Templates` to manage custom link-send templates.
- **FR-010**: The `Templates` page MUST allow you to create, view, edit, delete and assign default templates separately for `Email` and `SMS`.
- **FR-011**: Email template MUST have name, subject and HTML body; SMS template MUST have name and plain text body.
- **FR-012**: The system MUST validate the mandatory, maximum length and transport-specific format of template server-side fields and show inline errors.
- **FR-012a**: Email template HTML MUST undergo safe HTML allowlist sanitization when saved; the system stores sanitized HTML and uses it for preview and sending.
- **FR-013**: There must be no more than one active default template for each user and transport; changing default atomically removes default from the previous template of that transport.
- **FR-014**: The system MUST prevent deletion of the user default template until the user assigns another user defaultThe fallback system applies only when the user does not already have a default template.
- **FR-015**: Sending email/SMS MUST check owner access to chat template/link before rendering and provider send.
- **FR-016**: Sending MUST check the message quota and transport entitlement before contacting the provider.
- **FR-017**: Successful provider-accepted send attempt MUST be counted in the user's message quota according to FB-004quota contract; validation/provider-unavailable failures prior to acceptance shall not write off successful-send quota.
- **FR-018**: The system MUST save send attempt history with transport, template id/version reference, link id, fullnormalized recipient email/phone, masked recipient value for UI, status, failure reason category, timestamps and owner id.
- **FR-019**: The system MUST show the user success/error the results of the sending through standard notification stack and, if the story is displayed on the link row, do not overload the list with personal data.
- **FR-020**: SMS transport MUST not be available to users/tariffs where SMS capability is turned off; BRD baseline: Free does not send SMS, Basic and Gold can send SMS when the provider is configured.
- **FR-021**: Email/SMS provider settings and transport availability are business/runtime settings in MS SQL.It refers to managed parameters; real provider secrets are not stored in source code.
- **FR-022**: The system MUST NOT add bulk send, campaign contact list, scheduled send, import contacts or completion-action delivery to FB-014.
- **FR-023**: FB-014 MUST perform real delivery: email via SMTP-backed provider abstraction, SMS viaTwilio-backed abstraction, and for local/test environments provide a secure adapter without external sending.
- **FR-024**: Selecting a specific email API provider is not part of FB-014; email delivery contract must allow you to add an API provider later without changing the `Send link` user script.

### Authorization and security

- **AUTH-001**: Access to `Templates`, `Send link` modal and send history have only authenticated Portal users via ASP.NET Core Identity.
- **AUTH-002**: The user can read, modify, delete and use to send only templates and chat links belonging to his account.
- **AUTH-003: All POST/state-changing actions, including save template, set default, delete template and send link, require antiforgery validation and server-side validation.
- **AUTH-004**: SMS entitlement, quota availability, provider enabled state and ownership are verified by the server-side, regardless of the disabled controls in the UI.
- **AUTH-005**: Recipient email/phone are PII; `LinkSendAttempt` stores a full normalized recipient for shipment history andDiagnostics, but Serilog does not have to write raw recipient values, and UI history by default shows masked value.
- **AUTH-006**: HTML template preview/rendering in Portal must be secure against XSS; custom HTML email bodyallowlist sanitization on save, and the active script/event-handler markup must not be stored, displayed or sent.
- **AUTH-007**: Provider API keys, SMTP credentials, Twilio tokens, link passwords and antiforgery tokens must notlogs, database fields for common templates/send attempts or client-visible errors.

### Data and models

- **Substances**: `LinkMessageTemplate`/equivalent (owner, transport, name, subject for email, sanitized body, body format, is)default, system/user scope, timestamps), `LinkSendAttempt`/equivalent (owner, chat template, chat link, transport, template)reference/version, full normalized recipient, masked recipient display value, status, quota result, provider result category.timestamps), existing `ChatLink`, existing tariff/quota entities from FB-004.
- **Changes to ApplicationDbContext/EF Core models**: runtime models/queries is required for templates and send attempts; EF Core is used only as runtime access to the `Database` scheme, without EF migrations.
- **Source of business data**: Common MS SQL database via EF Core runtime access in `Portal`.
- **Business settings/tariffs/limits**: transport availability, SMS capability, message quota, provider enabled state, SMTP emailproviders settings and transport limits must be read from MS SQL/business settings or existing quota/provider settingscontract; Free/Basic/Gold baseline is stored as data, not hardcoded UI logic.
- **File configuration**: only bootstrap/secrets/environment allowed for SMTP provider credentials/base endpoints, Twiliolocal/test delivery adapter. FB-014 uses canonical env keys from the table below; `.env.example`It should only contain secure placeholders with no real secrets.

### Runtime env/secret contract

Business-managed provider availability, transport limits and tariff rules remain DB-backed through `ProviderSettings`, `RuntimeSettings`, `PlanCapabilities` and quota tables. Secret-bearing `ProviderSettings` store a secret-reference name, not the secret value; runtime resolves that reference from process environment.

| Env key | Type | Required when | Secret? | Notes |
|---------|------|---------------|---------|-------|
| `LinkDelivery__Mode` | enum: `LocalTest` or `External` | Always in `Portal/.env.example` and `Util/.env.portal.example` | No | `LocalTest` is the safe default for local/UI tests and must not send external messages. |
| `LinkDelivery__Smtp__Host` | string | `External` mode with email provider enabled | No | SMTP endpoint/base host; may mirror DB `SmtpEmail.Host` bootstrap value. |
| `LinkDelivery__Smtp__Port` | number | `External` mode with email provider enabled | No | SMTP port, for example `587`. |
| `LinkDelivery__Smtp__UseSsl` | boolean | `External` mode with email provider enabled | No | SMTP TLS/SSL flag. |
| `LinkDelivery__Smtp__FromEmail` | email | `External` mode with email provider enabled | No | Sender address used by SMTP provider. |
| `LinkDelivery__Smtp__Username` | string | `External` mode with email provider enabled | Yes | SMTP username/API key style credential; tracked examples must use placeholder only. |
| `LinkDelivery__Smtp__Password` | string | `External` mode with email provider enabled | Yes | SMTP password/token; tracked examples must use placeholder only. |
| `LinkDelivery__Twilio__AccountSid` | string | `External` mode with SMS provider enabled | Yes | Twilio account identifier treated as credential in tracked examples. |
| `LinkDelivery__Twilio__AuthToken` | string | `External` mode with SMS provider enabled | Yes | Twilio auth token; tracked examples must use placeholder only. |
| `LinkDelivery__Twilio__FromPhoneNumber` | E.164 phone | `External` mode with SMS provider enabled | No | Twilio sender phone number for MVP SMS. |

`ChatWebApp/.env.example` and `Util/.env.chatwebapp.example` should not receive these variables unless implementation later introduces shared delivery configuration outside Portal.

### Database and Database Project

- **Affected Database Project Objects**: new tables/constraints/indexes for link message templates and link send attempts; possiblyseed/system rows for default email/SMS templates; constraints/indexes for owner-scoped default per transport; foreign keys on`AspNetUsers`, chat templates/chat links and quota/provider reference objects where applicable; provider settings rows/objects for SMTP emailDelivery if the current scheme does not cover it.
- **Expected schema diff**: add storage of email/SMS templates with sanitized body, initial system defaults, send attempthistory with full normalized recipient and masked display value, owner/transport default uniqueness, template transport/body formatconstraints, indexes for `Templates` lists, send modal lookup and send history by link/user, and SMTP provider settingrecords/constraints without an existing provider settings contract.
- **Transfer/backfill/cleanup of data**: existing users receive an effective default through the fallback templates system; mass backfill user templates are not required.
- **Risks of deleting/changing existing data**: The main risk is an incorrect unique default constraint or schema sync that affects existing chat link/quota/provider tables.
- **Remote target database for sync**: development/test MS SQL target used by the current Portal/compose environment; production sync is outside the current task and requires separate confirmation/backup.
- Checking plan after schema sync: check for template/send tables, default rows, owner/transport default uniqueness, FKintegrity, indexes for lookup, no EF migrations and successful insert/select smoke for email template, SMS template, andsend attempt.

## Observations and errors

- **Logated events**: template created/updated/deleted/default changed, send modal opened, send requested, quota blocked, transport disabled, provider send accepted, provider send failed, local/test delivery adapter used, invalid template render, forbidden template/link access, duplicate send prevented.
- **User errors: inline validation for template/recipient fields; disabled or warning state for inaccessible transport;notification stack for save/send success/error; clear messages for quota reached, provider unavailable, template deleted,Attempts to remove default template without replacement and invalid recipient.
- **Developer/operational errors**: missing system default template, missing provider settings, quota contract failure, database savefailure, duplicate default constraint violation, provider exception, HTML sanitization exception and rendering exceptionLog in via Serilog with correlation context without secrets, raw HTML beyond safe diagnostic category, full recipientPII or full message body.

## Success criteria * (required)*

### Measurable results

- **SC-001**: A user can send an existing chat link to one client from `Links -> Actions` in 4 user actions or less after opening the edit page.
- **SC-002**: 100% send modal openings select the default template of the selected transport if an effective default exists.
- **SC-003**: The user can create at least one email HTML template and one text template, assign each default and see them selected in the send modal.
- **SC-004**: 100% of unlicensed, inaccessible transport or quota attempts are blocked before provider call.
- **SC-005**: 100% provider-accepted send attempts in verified scenarios create a send attempt record and are accounted for in the message quota.
- **SC-006**: Desktop and mobile UI for the `Templates` page and `Send link` modal do not have horizontal overflow, overlapping or hidden primary actions.
- **SC-007: System fallback default templates allow a new user to open send modal without first manually creating templates.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: add/update `Portal.Tests` for template CRUD, default uniqueness per user/transport, blocked delete ofcurrent default without replacement, fallback defaults, template placeholder validation/rendering, safe HTML allowlistsanitization, ownership checks, recipient validation, recipient normalization/masking, SMS entitlement, quota blocked/consumed flow,provider accepted/failed outcomes, duplicate submit/idempotency and Database constraint alignment.
- **UI checks**: add `Portal.UiTests/FB-014-send-link-templates.cs`; cover sidebar `Templates`, create/edit email template, create/edit SMS template, setdefault, delete confirmation, open `Chats/Edit -> Links -> Actions -> Send`, default template auto-selection for email/SMS, validation errors, quota/transportdisabled state, success/error notifications, desktop/mobile no overlap; browser run only through the general `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB014`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: Check the `Portal/.env.example`, `ChatWebApp/.env.example` or `Util/.env.*.example` update for SMTP email, Twilio SMS and local/test delivery adapter with secure placeholders without real secrets.
- **Database checks**: check Database project schema diff, no EF migrations, additive/backfill-safe changes, systemfallback default rows, owner/transport default uniqueness, insert/select smoke for templates/send attempts and quota consumption.

## Assumptions

- FB-014 is based on FB-006: chat links are already created and displayed in the `Links` chat template editor tab.
- The MVP script sends one link to one receiver for one submit; the bulk/campaign sends to ZZXPH0Z+.
- Email is available with a configured SMTP provider; SMS is only available with tariff capacity and a configured Twilio-backed SMS provider. Local/test adapter must not send external messages.
- Email delivery contract is designed with the possibility of a future API provider, but the implementation of email API provider selection is not included in FB-014.
- An effective default template is defined as a user default for transport, and if the user has not yet created/assigneduser default - system fallback default for transport; already assigned user default cannot be deleted without replacement.
- Sending fixes initial provider acceptance/failure; final carrier delivery receipts, retries and bounce management are not included in the first scope FB-014.
- Templates owner matches the account holder; team/shared templates are deferred to a separate backlog item.
