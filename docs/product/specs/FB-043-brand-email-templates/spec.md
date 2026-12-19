# Feature specification: Branded email templates

**Feature Branch**: `FB-043-brand-email-templates`  
**Created.**: 2026-06-05  
**Status**: Draft  
**Input description**: Unify all found email communications Portal brand template `UILib/email_templates/chatby.html`: registration/emailconfirmation, forgotten password, `Default email invitation`, chat event email notifications, event receive confirmation and usage limitalert emails."

## Purpose and boundaries

- **Purpose of the user script**: all Product.Name system email communications received by the account holder orThe client should look like a single branded email template Product.Name/DIGIORUM INC., not a set of disparate inline HTML.snippets.
- **Outside the region**: SMS templates; webhook JSON body templates; new email providers; WYSIWYG email editor; newPortal pages; mass campaigns; changing shipping rules/quot/confirmation of addresses; rewriting user accountscustom templates without a clear safe rule.
- **User roles affected**: the owner of the Portal account as the recipient of registration/forgot/usage emails and the sender of client communications;end client as the recipient of the chat-link invitation; event notification recipient as the recipient of the confirmation code; andchat event emails; operator as delivery diagnostics observer.
- **BRD compliance**: supports [docs/Product.Name-BRD.md](../../docs/Product.Name-BRD.md), Sections 5.1 Authentication, 5.7 Notifications and Distributionsreferences", US-007 "Action upon completion", US-008 "Sending reference", US-022 "Notice of approaching the limit", andIt also requires branded email delivery for the US market.
- **backlog correspondence**: implements [FB-043: Branded email templates] (../../docs/Feature-Backlog.md); linked to already completed email templates`FB-003` (authentication and account), `FB-012` (email notifications for chat template events), `FB-014` (link sending)`FB-032` (usage visibility and limit notifications)
- **Backlog closeout**: After successful implementation of item `FB-043` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current branch `FB-043-brand-email-templates`.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP as the brand/polish layer on top of mandatory email communications; does not add out-of-scope channels or new business processes.

## Current defect * (required for bugfix/FIX-XXX) *

Not applicable: this is a backlog feature of `FB-043`, not bugfix.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: There are no new Portal pages; email visual output changes for external HTML emails.
- **Shapes affected**: Existing forms of registration, forgotten password, chat link send, event receive confirmation, event notification settings and usage notification subscription keep the current flow without new fields.
- **Affected tables/lists**: There are no new Portal tables/listss; existing previews and delivery body previews should remain readable after changing the HTML shell.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the project owner chose reference `UILib/email_templates/chatby.html` for all email communications found.
- **Selected and agreed decision**: Use the branded email shell from `UILib/email_templates/chatby.html` as a shared visual baseline for everyonefound HTML email flows by adapting the headline, preheader, CTA, fallback/link/code block, security note and footer to a specificscript.
- **UILib reference examples**: `UILib/email_templates/chatby.html` as mandatory reference; `UILib/email_template.html`, `UILib/mail_detail.html` and `UILib/mail_compose.html` are viewed as general email context only, but are not selected visual source.
- **Component style**: Portal MVC/Razor pages, existing Bootstrap/INSPINIA UI and shared notification/confirmation patterns do not change; email HTML must be self-contained/table-based compatible with email clients, with inline styles and without a new frontend pipeline.
- **Portal UI Conventions**: in-app tabs, confirmation dialog and notification stack do not changeFor existing template editor preview/status messages, success/error feedback remains through standard Portal notifications.

## User scripts and check *(required)*

### User story 1 - Single branded account email flow (Priority: P1)

As a new or existing Portal user, I want to receive confirmation and password reset emails in a single Product.Name branded layout so that emails look trusted and recognizable.

**Why is this a priority?**: account emails are the first product emails and directly affect activation/password recovery.

**Independent verification**: Generate registration confirmation and forgot password reset email, check branded shell, correct CTA/fallback link, no unsafe/unescaped URL and save current security rules.

**Acceptance scenarios**:

1. **Dano.** The user registers via email/password, ** when ** Portal sends confirmation email, **then** emailUses branded layout from `UILib/email_templates/chatby.html`, contains CTA confirmation, fallback confirmation URL and security note.
2. **Dano.** Confirmed user requests password reset, ** when** Portal sends forgotten password email,**Then** the email uses the same branded layout, contains CTA reset password, fallback reset URL, and text about the securityIgnore the letter if the request is not initiated by the user.
3. **Dano.** The URL contains query string or HTML-sensitive characters, **when** the email is rendered, **then** the URL is securely encoded in href and fallback text, and the email does not contain raw script/content injection.

---

### User history 2 - Branded invitation by chat link (Priority: P1)

As a chat template owner, I want `Default email invitation` to look like a Product.Name brand letter to send a link to a client and keep the mandatory placeholders.

**Why is this a priority?**: `Default email invitation` is used by client communication and must be explicitly included in scope by the project owner.

**Independent verification**: Create or use a default email invitation, open/send preview for chat link, check subject/body, branded layout, `{{link_url}}`, `{{recipient}}`, `{{chat_title}}` and successful render.

**Acceptance scenarios**:

1. **Dano.** system default `Default email invitation`, ** when** the user sends a chat link via email without custom template, **then** the client receives a branded email with a CTA opening chat link and a fallback URL.
2. **Dano.** A new chat-scoped default email template is created automatically when the owner saves/opens chat.Template defaults, **then** default body conforms to branded template and contains the mandatory `{{link_url}}`.
3. **Dano.** `{{recipient}}` and `{{chat_title}}` are used in the template, ** when** renderer substitutes values, ** then** encoded values, the link remains operational, and rendered body contains the actual public URL.

---

### User Story 3 - Branded email notifications from chat rooms (Priority: P1)

As a recipient of chat event notifications, I want to receive subscription confirmation and notifications in a single branded layout to understand the source of the email and the action.

**Why is this a priority?**: Event notifications are the main automatic email channel for chat events, and confirmation code is the mandatory step of activating the recipient.

**Independent verification**: Add event notification recipient, receive confirmation code email, then send event notification for each catalog event and check branded body, placeholders and delivery attempt preview.

**Acceptance scenarios**:

1. **Dano.** Owner adds email recipient to Events tab, **When** Portal sends confirmation code, **then**It uses branded layout, code block, expiry 15 minutes and context event-notification subscription.
2. *Dano.** Email notifications are included for `ChatStarted`, `ChatCompleted`, `ChatAbandoned`, `AttachmentUploaded`, `OperatorAttentionNeeded` or `ChatFailed`, ** when**event delivered **then** default/generated email uses branded layout and saves supported placeholders event/chat/session/attachment/failure/data.
3. **Dano.** body template contains unsupported or unsafe HTML, **when** settings or render validation is executed, **then** current validation/sanitization rules continue to prevent unsafe email content.

---

### User history 4 - Branded usage limit alerts (Priority: P2)

As an account owner who subscribes to the usage threshold, I want to receive usage limit alerts in the same branded layout so that the email is recognizable and contains a clear CTA to the usage page.

**Why is this a priority?**: Use alerts were found as email communication with the user and by the decision of the owner are included in the scope of "all communications found".

**Independent verification**: call threshold email for quota item, check branded layout, summary limit/usage/period and CTA on the usage page without disclosing unnecessary PII/runtime data.

**Acceptance scenarios**:

1. **Dano.** threshold by visible quota crossed, **when** Portal sends usage alert, **then** email usesbranded layout, contains display name limit, plan, threshold, consumed/limit, period UTC and CTA `View usage and limits`.
2. **Dano.** SMTP is not configured when** threshold evaluator tries to send email, **then** the current skip/audit behavior is saved, and rendered subject/preview remain secure and without raw PII.

---

### Border cases

- Reset/confirmation/chat link URL is missing or cannot be generated: flow must store the current error/rollback behavior and not send broken email.
- Email client does not support modern CSS or dark mode: the letter must remain readable thanks to table-based structure, inline styles and fallback link/code.
- Existing user-authorized custom link templates or event templates: implementation should not destructively overwriteuser-generated content; if a shared shell is used when sending, the user body must remain inSafe content area.
- Existing system default `LinkMessageTemplates` rows are already present in the database: seed/update must be non-destructive for user rows and is explicitly limited to system/default rows.
- Delivery previews/logs does not have to store the entire HTML if the existing model only stores the sanitized body preview.
- Unsubscribe/privacy/site placeholders from reference must have secure project defaults or be deleted/replaced if they are not applicable for a particular transactional email.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST use a branded email shell based on `UILib/email_templates/chatby.html` for account email confirmation.
- **FR-002**: The system MUST use a branded email shell based on `UILib/email_templates/chatby.html` for forgotten password/reset password email.
- **FR-003**: The system MUST explicitly update `Default email invitation` for email transport so that system default, generated chat-scoped default and DB seed use branded layout and save `{{link_url}}`.
- **FR-004**: The system MUST use a branded email shell for event recipient confirmation code emails.
- **FR-005**: System MUST use branded email shell for default/generated chat event email notification templates forall active event catalog rows: `ChatStarted`, `ChatCompleted`, `ChatAbandoned`, `AttachmentUploaded`, `OperatorAttentionNeeded`, `ChatFailed`.
- **FR-006**: The system MUST use a branded email shell for use limit alert emails.
- **FR-007**: All CTA/fallback URLs in email templates MUST be HTML-encoded and must save the current destination routes/semantics.Z
- **FR-008**: All dynamic values, including recipient, chat title, quota names, event payload values, confirmation code and URLs, MUST be rendered without unsafe HTML injection.
- **FR-009**: Templates MUST keep mandatory placeholders of the corresponding flow: `{{link_url}}` for link invitations;event renderer placeholders for event notifications; reset/confirm URL slots for account emails; use URL slot for alerts.
- **FR-010**: The system MUST NOT change SMS body templates and webhook JSON templates within FB-043.
- **FR-011: The system MUST NOT disruptively overwrite user-authored custom templates without an explicit migration/backfill rule; system/default/generated templates can be updated.
- **FR-012**: Email subjects MUST remain clear and do not exceed existing 200-character limits where applicable.

### Authorization and security

- **AUTH-001**: Registration and forgotten password remain anonymous Identity flows with current ASP.NET Core Identity token rules.
- **AUTH-002**: Chat link invitation templates and sends remain owner-scoped authenticated Portal operations with existing antiforgery/server-side ownership checks.
- **AUTH-003**: Event notification settings/recipients remains owner-scoped authenticated Portal operations; confirmation code activation retains one-time code, expiry and max-attempt rules.
- **AUTH-004**: Usage limit alerts are sent only for confirmed account email/eligible subscription state under current FB-032 rules.
- **AUTH-005**: New / updated email bodies should not log secrets, raw confirmation tokens, password resettokens, raw receiver PII beyond existing masked previews, full transcripts or attachment file contents.

### Data and models

- **Substances**: conceptual branded email template shell; `LinkMessageTemplate`; `ChatTemplateEventNotificationSetting`; `EventNotificationRecipient`/confirmation code; `UsageLimitNotificationDelivery`; Identity account email flows.
- **Changes to ApplicationDbContext/EF Core models**: Not expected.
- **Source of business data**: MS SQL via EF Core for link templates, event notification settings/recipients, usage alert deliveries and previews.
- **Business settings/tariffs/limits**: Use alert email takes data from existing quota/usage models.
- **File configuration**: No new provider/secrets/env variables are expected; existing SMTP settings are retained.

### Database and Database Project

- **Affected Database Project Objects**: `Database/Scripts/SeedLinkMessageTemplates.sql` and, if necessary, post-deploy seed path for system default email invitation; tables `dbo.LinkMessageTemplates`, `dbo.ChatTemplateEventNotificationSettings`, `dbo.EventNotificationDeliveryAttempts`, `dbo.UsageLimitNotificationDeliveries` are used without schema change.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Non-destructive update is only possible for known system/default `Default email invitation` row; user-scoped/custom rows must not be overwritten.
- **Risks of deleting/changing existing data**: risk of inadvertently overwriting user email templates; spec requires limiting updates to system/default rows and retaining user-authored content.
- **Remote target database for sync**: not required for schema diff; when deploying, check seed/update in the current target environment without EF migrations.
- **Checking plan after schema sync**: confirm the absence of schema diff, the availability of an updated system default email invitation body, the safety of user-scoped templates, successful render generated/default emails.

## Observations and errors

- **Logated events**: existing delivery sent/skipped/failed events remain; template render failure logs flow/correlation/template identifiers without raw tokens, secrets, full body or PII.
- **Runtime service debug panel**: not used.
- **User errors**: registration delivery failure, forgotten password confirmation page, event recipient failure, send-link validation/provider errors and usage skipped delivery store current user-facing messages.
- **Developer/operational errors**: missing URL, missing required placeholder, unsafe HTML after sanitization, render failure, provider failure and seed mismatch are diagnosed with existing logs/tests without revealing secrets.

## Success criteria * (required)*

### Measurable results

- **SC-001**: 100% of HTML email communications found in scope are rendered via branded shell: registration confirmationForgotten password, `Default email invitation`, event recipient confirmation, chat event email notifications and usage limit alerts.
- **SC-002**: All link invitation defaults and generated chat-scoped email defaults contain `{{link_url}}` before render and the actual public URL after render.
- **SC-003**: Account reset/confirmation tests confirm encoded CTA/fallback URLs and the absence of raw unsafe URL fragments in rendered HTML.
- **SC-004**: Event notification tests confirm branded default bodies for all 6 active event catalog keys and successful placeholder rendering.
- **SC-005**: Usage alert tests confirm branded body, CTA to use page and absence of transcript/attachment/raw phone/full PII leakage.
- **SC-006**: Database verification confirms no schema diff and no destructive overwrite of user-scoped custom templates.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: update/add focused tests in `Portal.Tests/EmailTemplates`, `Portal.Tests/Auth`, `Portal.Tests/LinkMessages`, `Portal.Tests/EventNotifications`, `Portal.Tests/Usage`; run the filter on AccountEmailTemplates|ForgotPassword|LinkMessage|EventNotification|UsageLimitEmail`.
- **UI checks**: as external email HTML changes, add/update Portal.UiTests where flows are already checkedregistration confirmation, send-link modal/event notifications/usage notification behavior; use `UILib/email_templates/chatby.html` as reference;No new pages/navigation.
- **Pre-fix UI Verification for Bugfix**: It doesn't apply.
- **Post-fix UI Verification for Bugfix**: It doesn't apply.
- **Git branch/commit for bugfix**: It doesn't apply.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; if Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`,run the relevant `Portal.UiTests` through `Portal.UiTests/portal-ui.local.runsettings`, then stop the compose stack if it was raised only for the test. AllNew/modified Playwright tests use `Portal.UiTests/UiBrowserLauncher.cs`.
- **Testing `.env.example`**: No new SMTP/provider settings are added.
- **Database checks**: Check `Database/Scripts/SeedLinkMessageTemplates.sql` / post-deploy seed consistency, lack of schema diff, user-scoped custom rows and update system/default invitation.
- **Feature Backlog closeout**: After successful checks, update `docs/Feature-Backlog.md` item `FB-043` from `[ ]` to `[x]` and include this change in the final commit.

## Assumptions

- `UILib/email_templates/chatby.html` is the owner-approved visual reference for all email communications in scope.
- SMS and webhook templates were found in the system, but are not email communications and remain outside of FB-043.
- User-authored custom templates are user data; their destructive migration requires a separate owner.approval if the implementation finds that the shared shell cannot be used without changing the stored body.
- The existing SMTP delivery mode, provider abstraction and LocalTest behavior remain the source of delivery; FB-043 changes the content/formulation of the letter, not the delivery infrastructure.
