# Specification of the feature: Display attachments in ChatWebApp messages

**Feature Branch**: `FB-025-chat-attachment-messages`
**Created.**: 2026-05-06  
**Status**: Draft  
**Input description**: You need to display submitted attachments to ChatWebApp directly in the listMessages: Uploaded [filename] now appears under the message input field, but you need to show it in chat(message list) attached file icon and its sending status (round icon and green tick for successful transfer)Or a red exclamation point in case of error. The current under the input field must be removed.

## Purpose and boundaries

- **Purpose of the user script**: The end client that attaches a file or photo to ChatWebApp must see the sent file.attachment as part of chat history, next to regular messages, and understand the status of sending without separate text underinput field.
- **Outside the region**: changing download rules, tariff limits, acceptable file types, file size, storageattachments, view attachments in Portal, resend failed attachment, drag-and-drop upload and a new dashboardinvestment.
- **User roles affected**: the end client of ChatWebApp; the authorized user of Portal indirectly receives the same persisted attachment/transcript behavior from FB-009 without new actions.
- **BRD compliance**: complies with `docs/Product.Name-BRD.md`, Sections 3.3 End Client, 4 Solution Review and 5.4 AI enginedialog, where ChatWebApp is a client web interface, transcript is saved, and the client can attachdocuments and photographs.
- **backlog correspondence**: expands `docs/Feature-Backlog.md` item `ZFB-009': Embedding in chat’ separate UX-slice `FB-025`, because the basic download is already implemented, and the new feature refines the display of attachments in transcript.
- **MVP/US market/out-of-scope check**: feature is included in MVP as an improvement in the trust and clarity of mobile client chat; UI copystays in English; does not add out-of-scope elements of BRD like native mobile app, team accounts, directbilling or formal SLA.

## Clarifications

### Session 2026-05-06

- Q: Should successful attachments be restored to the post list after reloading the page? A: Successful attachments should be restored in the message list after reloading the page.
- Q: What to show a user next to a failed attachment other than a red exclamation point? A: Show a specific user reason if the server returned a safe message.
- Q: Should the Input and Submission Field remain available during the pending upload? A: During pending upload, the input field and text submission remain available.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: ChatWebApp `Link` public page / client chat by link.
- **Shapes affected**: The form of sending the message and the existing attachment upload control in ChatWebApp; the composition of the fields does not change.
- **Affected tables/lists**: Message list/transcript in ChatWebApp.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: no; the owner explicitly chose to display attachments in the message list and remove status under input.
- **Selected and agreed decision**: After selecting the file, ChatWebApp adds the attachment item to the listmessages/transcript. Element contains a readable filename, attached-file icon and round status indicator: pending/inprogress to the result of sending, a green tick for successful transfer, a red exclamation point for error. Text`Uploaded [filename]` is removed under the input field.
- **Component style**: ChatWebApp stores existing mobile chat UIs and local CSS/JS conventions; new visuals should look like part of the message list, not like Portal `ibox` or notification stack.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` does not apply directly to the public ChatWebApp layout, but the feature follows a common feature.No page-width banners/extra notifications and adds/updates Playwright UI tests.

## User scripts and check *(required)*

### User Story 1 - Successful attachment is visible in chat (Priority: P1)

The end client selects a file or photo in ChatWebApp and sends it. Instead of a separate line under input, he seesEmbedding in the message history as a separate chat item with a file icon and a successful status.

**Why is this a priority?**: This is the main UX result of sending; the client should understand that the file has become part of the dialogue and has been shared.

**Independent verification**: open a public chat with attached attachments, select a valid file, waitsuccessful download and check that the attachment item is in the message list, contains filename, attached-fileicon, green tick and does not leave `Uploaded [filename]` under input.

**Acceptance scenarios**:

1. **Dano.** active ChatWebApp chat with available attachments, ** when** the client selects a valid file, **then** attachment item with filename and pending status indicator appears in the list of messages.
2. **Dano.** attachment upload is in pending status, ** when** the client enters or sends regular text.The message, **then** the input field and the text sending remain available unless the chat itself is blocked by other rules.
3. **Dano.** attachment upload completed successfully, ** when ** ChatWebApp receives a successful response, **then ** attachment itemshows a green tick, remains in the message list and `Uploaded [filename]` is not displayed under input.

---

### User Story 2 - Embedded error visible in chat (Priority: P1)

The end client sees a failed attachment in the chat history if the file was not transferred due to validation, quota, network, orserver-side errors. If the server returned a secure user message, it will be displayed next to the failed one.attachment; otherwise, the overall safe error text is shown.

**Why is this a priority?**: The error must be linked to a specific file, otherwise it is not clear to the client which upload did not pass and whether it is possible to continue chatting.

**Independent verification**: call a recoverable upload error and check that there is an attachment item in the list of messageswith filename, attached-file icon, red exclamation point and safe message, and under input there is no old upload-statustext.

**Acceptance scenarios**:

1. **Dano.** ChatWebApp receives a safe message for the upload error of the selected file, ** when** the error is processed on the client,**Then** attachment item remains on the message list with a red exclamation point and this safe message.
2. **Dano.** ChatWebApp receives an upload error without a safe message, **When** the error is processed on the client, **then**attachment item remains in the list of messages with a red exclamation point and a general safe error text.
3. **Dano.** One upload ended in an error ** when the client continues to type or sends a regular message,**Then the input and sending of messages remain available unless the chat itself is blocked by other rules.

---

### User Story 3 - Chat history is not contaminated by service text (Priority: P2)

The client and the platform owner see transcript without a temporary service message under input; the visual state of the attachment is next to the attachment itself.

**Why is this a priority?**: Reduces UI noise and makes transcript look more like a regular chat.

**Independent verification**: After a successful and unsuccessful upload, check that legacy upload status under input is not displayed and does not occupy a place on mobile viewport.

**Acceptance scenarios**:

1. **Dano.** attachment upload in any terminal state, ** when** the user looks at the input area, **then** under input there is no ZZXPH0Z string or equivalent legacy status text.

### Border cases

- A file with a long name should not break the width of the message list on mobile viewport; the filename should be ported or cropped according to the adopted chat UI style.
- Several attachments sent in a row should be displayed as separate attachment items in the selection/sending order.
- If the upload ends faster than the pending state, the user still sees terminal status in the message list without flashing the old status under the input.
- If attachments are not available for chat, the existing blocked/recoverable error behavior is retained; this feature does not change the quota/capability decision.
- Reload pages must recover successfully sent attachments to chat histories; failed local upload attempts may not survive reload if they were not saved by the server.

## Requirements * (required)*

### Functional requirements

- **FR-001**: ChatWebApp MUST display the client-selected attachment as a message list/transcript element immediately after the start of upload.
- **FR-002**: Attachment item MUST show a readable filename and a visual icon attached file.
- **FR-003**: Attachment item MUST show pending/in-progress status before receiving the terminal send result.
- **FR-004**: Upon successful submission of attachment item MUST show the green tick in the round status icon.
- **FR-005**: When sending an error attachment item must show a red exclamation point in the round status icon andsafe message: a specific user reason from the server response, if provided, or a general secure reasontext error.
- **FR-006**: ChatWebApp MUST NOT show `Uploaded [filename]` legacy text or its replacement under the message input field after attachment upload.
- **FR-007**: Normal text messaging must continue after a successful or failed attachment upload unless the chat is completed and blocked by other rules.
- **FR-008**: Multiple successive upload attempts MUST appear in the list of messages in user order and not rub each other’s statuses.
- **FR-009**: Attachment UI MUST work correctly on mobile viewport without overlaying filename, status icon, input and send/upload controls.
- **FR-010**: Successfully saved attachments MUST be displayed in the chat history after reloading the page.
- **FR-011**: During the pending attachment upload, the input and sending of normal text messages MUST remain available unless the chat itself is completed and blocked by other rules.

### Authorization and security

- **AUTH-001**: The public ChatWebApp client continues to operate without registration under chat link, password gate and active link rules from the existing implementation.
- **AUTH-002**: Upload endpoint retains existing server-side validation, link/session ownership checks, quota/capability enforcement and safe error responses from FB-009.
- **AUTH-003: New UI states and safe error messages should not disclose storage paths, internal ids, stack traces, provider details or secrets.

### Data and models

- **Substances**: `ChatSessionAttachment` / existing attachment record, ChatWebApp message/transcript view model, client-side upload status item.
- **Changes to ApplicationDbContext/EF Core models**: No expected changes; the FB-009 attachment model is used.
- **Source of business data**: MS SQL via the existing EF Core/runtime access for persistent attachments and session transcript.
- **Business settings/tariffs/limits**: No new settings are added; existing attachment capability/quota/size/type settings are used.
- **File configuration**: No new file configuration is required.

### Database and Database Project

- **Affected Database Project Objects**: No expected schema changes; attachment schema from FB-009 is used.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: No; the feature changes the display and client-side/server view model composition, not storage.
- **Remote target database for sync**: is not required unless the implementation detects the missing attachment schema from FB-009.
- **Checking plan after schema sync**: not applicable; in case of unexpected DB diff, stop the implementation and issue a separate agreement.

## Observations and errors

- **Logated events**: Existing attachment upload success/failure logs must be saved without raw file content, storage path secrets and excessive PII.
- **User errors**: ChatWebApp shows failed attachment item with red exclamation point and safe message from serverresponse, if any, otherwise common safe error text; the input field remains available when recoverable upload error.
- **Developer/operational errors**: server-side upload failures continue to log through Serilog with correlation/session identifiers without file content, secrets and stack trace in user UI.

## Success criteria * (required)*

### Measurable results

- **SC-001**: In 100% verified successful upload scenarios, the client sees an attachment in the list of messages with filename.attached-file icon and green tick without legacy `Uploaded [filename]` under input, including page reload.
- **SC-002**: In 100% tested failed upload scenarios, the client sees a failed attachment item in the list of messages with redan exclamation mark, a safe message and can continue chatting if the session is active.
- **SC-003**: On mobile viewport 390px attachment item, filename, status icon and input controls do not overlap or cause horizontal scroll.
- **SC-004**: With three consecutive upload attempts, the order of attachment items and their terminal statuses remain clear and unmixed.
- **SC-005**: In 100% verified pending upload scenarios, a client can send a regular text message without waiting for terminal upload status if the session is active.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`; if `Database.sqlproj` blocks a full solution build because of an SSDT, record this separately and build relevant.NET projects.
- **Backend checks**: Update/add ChatWebApp/Portal attachment view model or upload result mapping if the implementation changes the server-side contract.
- **UI checks**: Update `Portal.UiTests/FB-009-chat-attachments.cs` or add feature-specific `Portal.UiTests/FB-025-chat-attachment-messages.cs` for successful upload, failed upload, delete legacy status under input, reload persisted successful attachment and mobile viewport layout.
- **Launching UI tests**: `Portal.UiTests` is a single UI test project for Portal and ChatWebApp. Local `Portal.UiTests/portal-ui.local.runsettings` shouldenter `PORTAL_UI_BASE_URL`, `CHATWEBAPP_UI_BASE_URL` and `DB_CONNECTION_STRING` for the seed step. Check `GET http://localhost:64921/Chats` and availability of SQL from host testprocess; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, start `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <filter>`, then stopCompose stack if it was raised just for the test.
- **Local SQL contract for UI tests**: Docker compose applications can use `host.docker.internal` to access SQL Servera host, but `dotnet test` runs on the host and must receive a host-reachable connection string, such as `Server=localhost;Database=portal;...`.A successful `/Chats` response is not a substitute for DB connectivity testing because FB-025 UI tests seed-yet public chat data beforebrowser opening.
- **Testing `.env.example`**: not applicable, no new configuration is added.
- **Database checks**: schema sync is not required; check that the implementation does not add DB diff over FB-009 attachment schema.

## Assumptions

- FB-009 already provides working upload endpoint, attachment validation, persisted attachment records and ChatWebApp.capability/quota behavior; FB-025 requires the use of these persistent records to restore successful attachment itemsafter reloading.
- Failed upload item can be a local UI state and does not need to be saved after reload unless the server creates an attachment record for failed attempts.
- The Attached-file icon may use the existing asset/icon ChatWebApp approach; a new icon library is not added without separate approval.
- Upload status text under input is deleted only for attachment upload status; other safe validation/error states ChatWebApp are saved unless they duplicate attachment item status.
