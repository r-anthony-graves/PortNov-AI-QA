# Feature specification: Permission checkbox for Send Link

**Feature Branch**: `FB-069-send-link-permission`
**Created.**: 2026-07-29  
**Status**: Draft  
**Input description**: "In Chat Template -> Links -> Send Link, add checkbox "I have permission to contact"This receiver" at the bottom align on the left edge of the Cancel Send buttons. Template preview area should be limitedat a maximum height of 250px and add scrolling if the template does not fit. If the checkbox is not marked, the Send button is notactive

## Purpose and boundaries

- **Purpose of the user script**: Before sending a chat link via email or SMS, the Portal user must explicitly confirm,that he has permission to contact the specified recipient; a long preview template should not stretch the modal andhide action controls.
- **Outside the region**: Terms/Privacy copy, separate consent management module, double opt-in for endpointsCustomers, campaigns/bulk send, new transports, changing email/SMS provider flow, changing message templates and history UIoutside the audit confirmation field.
- **User roles affected**: authorized chat owner template/link who sends the link; the end client is indirectly protected from sending without explicit confirmation of the sender.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Sections 4 "Resolution Review", 5.7 "Notifications and Linking", US-008 "Sending Link"; the feature also enhances PII/logging boundaries of 5.9.5.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-069: Permission checkbox for Send Link'; feature specifies completed `ZFB-014: Sending links to customers.
- **Backlog closeout**: After successful implementation of item `FB-069` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current branch `FB-069-send-link-permission`.
- **MVP/US market/out-of-scope check**: MVP is included as compliance hardening for US-market sending email/SMS invitations; out-of-scope BRD is not extended.

## Clarifications

### Session 2026-07-29

- Q: What audit data should be stored for permission acknowledgement? A: timestamp, text/version of checkbox acknowledgement, IP, User-Agent and Portal user email.
- Q: Do I need to reset the checkbox when changing recipient/transport/template or save it? A: No field-dependent statetracking; checkbox always opens unchecked, does not save state, after submit becomes unchecked again ifThe modal remains open due to an error, and the audit records the confirmation at the time of each attempt.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates -> Edit -> Links`, the existing `Send Link` modal.
- **Shapes affected**: modal `Send Link`; the required checkbox with the text `I have permission to contact this recipient` is added.
- **Affected tables/lists**: The chat links table does not change; the existing `Send` action continues to open the same modal.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the owner explicitly chose checkbox at the bottom of the `Send Link` modal, left-aligned relative to the lower action area, and disabled `Send` to the checkbox mark.
- **Selected and agreed decision**: checkbox is located at the bottom of the modal next to the action area: on desktop it is left-aligned.`Cancel` and `Send` remain lower action buttons; on narrow screens, checkbox can be portedabove the buttons, retaining left alignment and not overlapping preview/buttons.
- **UILib reference examples**: `UILib/form_basic.html` for checkbox/form-group/action row, `UILib/modal_window.html` for modal body/footer, `UILib/validation.html` for validation/disabled submit behavior, `UILib/buttons.html` for states button.
- **Component style**: use existing `_Layout`, `_Navigation`, `_TopNavbar`, `ibox`, Bootstrap modal/form/button classes, FontAwesome only where current send action is already in use; do not add a new UI framework, icon package, orfrontend build pipeline.
- **Portal UI Conventions**: existing chat template tabs pattern remains unchanged; confirmation dialog does notThe success/error of the sending result continues to use the standard Portal notification stack.

## User scenarios and verification

### User history 1 - Confirm permission before sending (Priority: P1)

The user opens the `Send Link` modal for a specific chat link, enters the receiver, selects transport/template and can only press `Send` after explicit confirmation of `I have permission to contact this recipient`.

**Why is this a priority?**: This is the main compliance/user-safety result; sending a message without confirmation should not be possible in both the UI and the server-side.

**Independent verification**: Open `Chat Templates -> Edit -> Links -> Send`, make sure the checkbox is not marked by default, `Send` disabled, then mark the checkbox and check that `Send` becomes available only with other valid fields.

**Acceptance scenarios**:

1. **Dano.** The user has opened the `Send Link` modal, ** when ** checkbox is not marked, **then ** the `Send` button is disabled and the user cannot initiate sending via the UI.
2. **Dano.** The remaining modal fields are valid, ** when** the user notes `I have permission to contact this recipient`, **then** the `Send` button becomes available.
3. **Dano.** User closes modal after successful sending or cancellation, ** when** he opens `Send Link` modal again forany link/recipient, **then** checkbox is again unchecked and `Send` disabled to the new mark.
4. **Dano.** Sending back is an error and modal remains open, ** when** the user wants to repeat sending, **then**Checkbox is again unchecked and the user must reconfirm permission before submitting again.
5. **Dano.** malicious/client-side request is sent without permission acknowledgement, ** when** server processes POST `Send Link`, ** then** sending is blocked to provider/quota call and the user receives validation error.

---

### User Story 2 - Read a long preview without stretching modal (Priority: P1)

The user views rendered template preview in the `Send Link` modal, but the long email/SMS body does not increase the modal.So much so that recipient fields, checkbox or buttons leave the visible bottom.

**Why is this a priority?**: The preview can be long, and the user should always see the lower controls and understand why `Send` is disabled.

**Independent verification**: Choose template with rendered preview longer than 250px and make sure the preview area is limited in height, scrolls vertically, and checkbox and buttons remain available without horizontal overflow.

**Acceptance scenarios**:

1. **Dano.** rendered preview fits in 250px, ** when** modal displays preview, ** then** preview takes a natural height without unnecessary scroll artifact.
2. **Dano.** rendered preview above 250px, ** when** modal displays preview, ** then** preview area has a maximum height of 250px and vertical scroll inside preview.
3. **Dano.** The user works on a desktop or mobile viewport, ** when ** preview is long, ** then ** checkbox, `Cancel` and `Send` remain visible / accessible without overlaying text and horizontal overflow.

### Border cases

- Modal reopens after successful or cancelled submission: permission checkbox is unchecked again.
- Checkbox state is not saved between modal openings and does not require special state recalculation logic when changing.receiver, transport or template inside an already open modal; server-side validation checks posted acknowledgementat the time of submission.
- If the submit fails and the modal remains open, the checkbox returns to the unchecked state so that the retry is a separate confirmation at the time of the new attempt.
- Link inactive, limit reached, transport disabled, quota blocked or recipient invalid: existing disabled/error states are retained; permission checkbox should not mask the real reason for blocking.
- The preview must not create horizontal page/modal overflow; dangerous active content remains blocked by existing sanitized preview behavior.
- User sends POST without checkbox via devtools/script: server-side validation blocks action without provider call, quota consumption and new send attempt with PII.
- Older `LinkSendAttempt` records before FB-069 do not have permission audit data and must not break the history/query UI.

## Requirements

### Functional requirements

- **FR-001**: `Send Link` modal MUST show a checkbox with the exact `I have permission to contact this recipient` text at the bottom of the form.
- **FR-002**: Checkbox MUST be unchecked every time a modal opens.
- **FR-003**: The `Send` button MUST be disabled until the checkbox is marked, even if the transport, receiver and template are valid.
- **FR-004**: Checkbox state MUST NOT be saved between `Send Link` modal openings; each new modal opening requires a new mark before being sent.
- **FR-004a**: If submit fails and modal remains open, checkbox MUST return to unchecked state, and re-submit again requires manual marking.
- **FR-005**: Server-side POST `Send Link` MUST require permission acknowledgement and block request without providercall, quota check/consume and create send attempt with raw receiver if acknowledgement is not available.
- **FR-006**: For each `LinkSendAttempt` created after a valid acknowledgement, the system MUST save audit data.Permission confirmation: timestamp, text/version of checkbox acknowledgement, IP, User-Agent and email of the Portal user.
- **FR-007**: Rendered template preview in `Send Link` modal MUST have max-height 250px and vertical scroll when content is above 250px.
- **FR-008**: Preview area MUST NOT create horizontal overflow modal/page on supported desktop and mobile widths.
- **FR-009**: Existing validation/disabled states for inactive link, limit reached, transport disabled, quota blocked, invalidRecipient and missing template must be saved and operated together with permission checkbox.
- **FR-010**: User-facing validation for missing permission MUST be clear and not disclose provider secrets, raw recipient beyond already entered field or internal diagnostics.
- **FR-011**: Feecha MUST NOT modify the creation/editing of chat links, templates, providers, quotas or delivery transports beyond permission acknowledgement and preview height.

### Authorization and security

- **AUTH-001**: Access to the `Send Link` modal and sending remains only for the authenticated owner user through the existing Identity owner-scope model.
- **AUTH-002: POST `Send Link` remains state-changing action with antiforgery validation and server-side validation.
- **AUTH-003**: Permission acknowledgement is verified by server-side regardless of client-side disabled state.
- **AUTH-004**: Logs must not contain raw recipient, full rendered message body, provider secrets, raw IP/User-Agent, or text that can reveal PII over existing safe metadata.
- **AUTH-005**: User/role operations and custom identity behavior are not added.

### Data and models

- **Substances**: existing `ChatTemplate`, `ChatLink`, `LinkMessageTemplate`, `LinkSendAttempt`; permission acknowledgement is an audit attributespecific attempt and includes timestamp, acknowledgement text/version, sender IP, sender User-Agent and Portal useremail.
- **Changes to ApplicationDbContext/EF Core models**: Add a nullable audit field permission acknowledgement to runtime entity `LinkSendAttempt`; EF Core is used only as runtime access, without EF migrations.
- **Source of business data**: Common MS SQL database via EF Core runtime access in `Portal`.
- **Business settings/tariffs/limits**: No new business-managed settings are required; existing quotas and transport availability do not change.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: `dbo.LinkSendAttempts` receives nullable audit columns for permission acknowledgement:timestamp, acknowledgement text/version, Portal user email, sender IP and sender User-Agent; indexes/FK are not required ifPlanning will not detect query/reporting need.
- **SQL security bindings**: SQL users/logins/server principals/role memberships are environment-specific and are not included in `Database.sqlproj`, DACPAC or schema sync.
- **Expected schema diff**: Additive nullable columns in `dbo.LinkSendAttempts`; destructive changes and backfill existing rows are not required.
- **Transfer/backfill/cleanup of data**: Existing strings remain with `NULL` audit fields, new processed attempts after FB-069 receive audit data with valid acknowledgement.
- **Risks of deleting/changing existing data**: low, since the change in additive/nullable; the risk is only in the incorrect sync, which will affect the existing send history.
- **Remote target database for sync**: development/test MS SQL target used by the current Portal/compose environment; production sync is outside the current task and requires separate confirmation/backup.
- **Checking plan after schema sync**: check for new nullable audit columns in `dbo.LinkSendAttempts`, no changesSQL users/logins/security bindings, successful insert/select smoke for send attempt with permission audit data and preservation of legacy rows with`NULL`.

## Observations and errors

- **Logated events**: validation blocked due to missing permission acknowledgement, send request accepted afteracknowledgement, unexpected preview render layout/data errors; logs use ids/status categories without raw recipient, full receivermessage body, raw IP/User-Agent and full Portal user email.
- **Runtime service debug panel**: Not used.
- **User errors**: inline validation next to checkbox or in modal validation summary if acknowledgement is missing; existing notification stack for send success/error is saved.
- **Developer/operational errors**: server-side missing acknowledgement, DB save failure for permission audit data and JS initialization errors are diagnosed via Serilog/safe browser diagnostics without secrets/PII.

## Criteria for success

### Measurable results

- **SC-001**: In 100% tested `Send Link` modal openings checkbox by default unchecked, and `Send` disabled to the mark.
- **SC-002**: 100% server-side POST requests without permission acknowledgement are blocked to provider call, quota consumption and send attempt persistence with recipient PII.
- **SC-003**: 100% of `LinkSendAttempt` rows created after valid acknowledgement store permission audit fields: timestamp, acknowledgement text/version, Portal user email, sender IP and sender User-Agent.
- **SC-004**: Preview templates above 250px in 100% verified scripts scroll inside the preview area and do not shift/hide checkbox or buttons.
- **SC-005**: Desktop and mobile `Send Link` modal do not have horizontal overflow, text overlap or hidden primary/secondary actions.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`; if the implementation affects `Database.sqlproj`, check the Database project/full solution through Visual Studio MSBuild with an SSDT, such as `MSBuild.exe Portal.sln /restore:false`.
- **Backend checks**: add/update `Portal.Tests` for `SendLinkRequestViewModel` permission field, controller/service validation before provider/quota, persisted permission audit fields, legacy `NULL` compatibility and Database schema alignment.
- **UI checks**: add/update Playwright UI tests to `Portal.UiTests` for `Chat Templates -> Edit -> Links -> Send Link`: checkbox default unchecked on eachopen modal, `Send` disabled/enabled behavior, no persistence checkbox state between openings, checkbox uncheckedafter failed submit retry state, long preview max-height 250px/scroll, desktop/mobile no-overlap/no-horizontal-overflow; tests should use`Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <filter>`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: check `Database/dbo/Tables/LinkSendAttempts.sql`, `Database.sqlproj` inclusion unchanged, ApplicationDbContext mapping, schema compare/syncplan, post-sync audit columns presence and insert/select smoke; confirm that the environment-specific SQL users/logins/roleMemberships are not included in sync.
- **Feature Backlog closeout**: After successful checks, update only item `FB-069` to `docs/Feature-Backlog.md` from `[ ]` to `[x]` andinclude this change in the final commit; if the item remains `[ ]`, specify the blocker and do not call the feature completed.

## Assumptions

- Permission checkbox is mandatory for email and SMS send the same.
- The checkbox text remains in English as specified by the product owner.
- Permission audit data is used to reduce legal/compliance company risk and is stored only after valid acknowledgement.
- Existing send attempts to FB-069 remain valid historical data without retroactive permission audit data.
