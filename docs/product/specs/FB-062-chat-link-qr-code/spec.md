# Feature specification: QR code for chat link

**Feature Branch**: `FB-062-chat-link-qr-code`
**Created.**: 2026-07-06  
**Status**: Draft  
**Input description**: Implement the qr code generation for the chat link on the Chat Template page -> Edit -> Links as a new Action in the Actions menu for the link.

## Purpose and boundaries

- **Purpose of the user script**: give the Portal user a quick way to retrieve a QR code for an already created chat link.so that the link can be placed in printed materials, at the reception, in a presentation or otheroffline/visual channel.
- **Outside the region**: creating new link types, changing URL generation rules, branded/custom QR styling, bulk exportQR codes, QR analytics/tracking, changing ChatWebApp flow, campaigns, SMS/email delivery and storing QR images as separaterecords.
- **User roles affected**: an authorized chat template owner; the end client indirectly opens the same public URL after scanning the QR code.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Sections 4 Solution Review, 5.2.2 Link and Access Settings, 5.7 Notifications and Link Distribution, US-006 Link Setup, US-008 Link Sending, and US-009 Link Chat Opening.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-062: QR code for chat link`; feature complements completed `FB-006: Chat link management and `FB-014: Sending links to customers.
- **Backlog closeout**: After successful implementation of item `FB-062` in `docs/Feature-Backlog.md` should be upgraded from `[ ]` to `[x]`If the blocker is expected, the item remains open and the blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current branch `FB-062-chat-link-qr-code`.
- **MVP/US market/out-of-scope check**: It is included in the MVP as a way to simplify the distribution of chat link in the US market without new integrations; out-of-scope BRD items are not affected.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates -> Edit -> Links`.
- **Shapes affected**: The form of link creation does not change; the form of link row editing does not change.
- **Affected tables/lists**: Table of existing chat links in `Links` tab; `Actions` column gets new action for QR code
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Modal preview, direct PNG download and inline expansion under the link bar are considered; the owner has selected modal preview.
- **Selected and agreed decision**: `QR code` action opens modal with QR preview, read-only link field and copy/download actions to use QR code outside Portal.
- **UILib reference examples**: verified by `UILib/buttons.html` for ZZXPH1ZZ/icon button/dropdown patterns, `UILib/table_basic.html` for table actions, `UILib/tabs.html`to save the current Links tab, `UILib/modal_window.html` for the modal preview variant, `UILib/notifications.html` and `UILib/toast_notifications.html` for messageserrors/results.
- **Component style**: use existing `_Layout`, `_Navigation`, `_TopNavbar`, `ibox`, Bootstrap table/form/modal patterns and Font Awesome action icon style; do not add a new UI framework or frontend pipeline.
- **Portal UI Conventions**: existing chat template tabs remain on the ZZXPH0ZZ/ZZXPH1ZZ pattern; confirmation dialog is not requiredRead-only QR action; notifications are only used for recoverable UI errors, for example if the QR code failsget it.

## User scenarios and verification

### User Story 1 - Get a QR code for chat link (Priority: P1)

As an authorized chat template editor, I want to call `QR code` from `Actions` at a specific link.to obtain a QR code specifically for this public link and use it outside of Portal.

**Why is this a priority?**: This is the main user result of the feature; without it, there is no QR capability.

**Independent verification**: open `Chat Templates -> Edit -> Links` for the saved template with the active link, click the new QR action and make sure that the resulting QR code when scanning opens the same URL that is shown in the link bar.

**Acceptance scenarios**:

1. **Dano.** The user owns the chat template with an active link, ***** when** he opens the `Links` tab, **then** in the `Actions` of this link action `QR code` is available.
2. **Dano.** The user has called `QR code` for reference, ** when** the QR code is displayed or issued to the user according toAccording to UX, **then** the QR code contains the same public URL as shown in the `URL` link line field.
3. **Dano.** The QR code was scanned by the mobile device, ** when** the device opens the recognized URL, **then** the client enters the existing ChatWebApp flow for that chat link.

---

### User history 2 - Safely work with unavailable links (Priority: P2)

As a user, I want QR action not to push me to distribute a link that is no longer suitable for the client, and to keep the state of the link clear.

**Why is this a priority?**: The QR code is a link distribution channel, so inactive/limit reached states should not lead to the random issuance of non-working code.

**Independent verification**: Open Links tabs with links in Active, Inactive and Limit reached states and check that QR action is only available for redistributable links with understandable disabled state for others.

**Acceptance scenarios**:

1. **Dano.** an inactive link or has reached the opening limit, ** when** the user watches `Actions`, **then** QR action does not allow you to obtain a QR code to distribute this link.
2. **Dano.** The password protected link ** when** the user receives the QR code, **then** the QR code contains only the public URL, and the password is not included in the QR code and is not displayed as part of the QR payload.

### Border cases

- The link changed identifier via regenerate after receiving the QR code: a new QR action call must use the current `PublicUrl`, the old QR code should not be silently updated outside Portal.
- There is no chat link: `No chat links yet.` remains empty without QR controls.
- Template is not yet saved on Create: Links tab remains visible, but controls depend on existing template; QR action is missing until saved links appear.
- The user does not own the link or template: QR action/endpoint should not disclose the URL of someone else's link.
- QR generation failed: The user sees the recoverable error notification/message without revealing secrets or internal diagnostics.

## Requirements

### Functional requirements

- **FR-001**: The system MUST add a new action `QR code` for each distributionable chat link to `Chat Templates -> Edit -> Links` in the existing `Actions` column/menu.
- **FR-002**: A QR code MUST encode exactly the public URL that appears in the link bar as `PublicUrl`.
- **FR-003**: QR action MUST be available only to an authorized owner of the corresponding chat template/link.
- **FR-004**: QR action MUST NOT create a new chat link, change identifier, activation status, open count, open limit, password settings, send attempts or quotas.
- **FR-005**: For inactive or limit reached links, QR action MUST be unavailable or manifestly disabled in the same sense that an existing send action is not available for such links.
- **FR-006**: For password-protected links, the QR code must include only the public URL; the password must not be included in the QR payload, UI labels or logs.
- **FR-007**: If the QR code cannot be generated or downloaded, the user MUST receive an understandable recoverable message and the Links tab page MUST remain usable.
- **FR-008**: QR action MUST open modal with QR preview, read-only link field and copy/download actions for QR code.

### Authorization and security

- **AUTH-001**: only an authorized user who owns chat template/link has access to QR action; the existing Identity owner-scope model for protected Portal behavior is used.
- **AUTH-002**: QR generation is a read-only operation; if the implementation adds a state-changing action, it mustCSRF protection and server-side validation, but basic scope state-changing action is not required.
- **AUTH-003**: no user/role operations are added; custom password handling is not entered.

### Data and models

- **Substances**: `ChatTemplate`, `ChatLink`, `ChatLinkServer`; QR-code representation is a transient user-facing artifact for the existing `PublicUrl`.
- **Changes to ApplicationDbContext/EF Core models**: There are no expected changes to storage models; only read-only DTO/view model additions are allowed to display QR action.
- **Source of business data**: Existing MS SQL database via EF Core runtime access to verify ownership and build a public URL.
- **Business settings/tariffs/limits**: No new business-managed settings are required; existing link rules and quotas do not change.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: SQL users/logins/server principals/role memberships are environment-specific and are not included in `Database.sqlproj`, DACPAC or schema sync.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: No, because QR action read-only.
- **Remote target database for sync**: Not applicable, there are no schema changes.
- **Checking plan after schema sync**: Confirm no changes to the Database project and no schema sync requirement for this feature.

## Observations and errors

- **Logated events**: Safe technical events for QR generation failure and denied/missing link lookup with `TemplateId`, `LinkId`, ZZXPH2ZZ/owner context; full public URL, password and PII do not log.
- **Runtime service debug panel**: Not used.
- **User errors**: recoverable UI message/notification in case of QR code error; disabled state for inappropriate link states.
- **Developer/operational errors**: Structured Serilog events for failures without secrets and without excessive personal data.

## Criteria for success

### Measurable results

- **SC-001**: In 100% verified active chat links, the QR code when scanned opens the same URL that is visible to the user in the Links tab bar.
- **SC-002**: The user can open the QR preview for the active link from Links tab in no more than 15 seconds and no more than 2 clicks after opening `Chat Templates -> Edit -> Links`.
- **SC-003**: In 100% verified scenarios, QR action does not change the link state, discovery counter, shipment history or access settings.
- **SC-004**: Links tab remains readable without visual overlays on desktop and mobile/tablet viewport for multiple action strings.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`; full-solution/Database.sqlproj check through Visual Studio MSBuild with SSDT is required only if the implementation unexpectedly affects the Database project.
- **Backend checks**: add/update `Portal.Tests` for owner-scope lookup, exact public URL payload, inactive/limit achieved behavior and no state mutation.
- **UI checks**: add/update Playwright UI tests in `Portal.UiTests` for `Chat Templates -> Edit -> Links`, QR action availability, modal openingpreview, copy/download actions, disabled states, scan-equivalent payload check, responsive/no-overlap states;`Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <filter>`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: confirm that `Database.sqlproj` and schema scripts have not been changed; if schema change appears in planning, return to Database project workflow and SSDT/MSBuild validation.
- **Feature Backlog closeout**: After successful checks, update only item `FB-062` to `docs/Feature-Backlog.md` from `[ ]` to `[x]` andinclude this change in the final commit; if the item remains `[ ]`, specify the blocker and do not call the feature completed.

## Assumptions

- A QR code is needed for an existing public chat link URL, not a separate tracking URL.
- The QR code should not increase the open count until the end client actually opens the link.
- Password-protected link remains password-protected: QR code replaces URL input, but does not replace password input.
- The user expects QR action in the current Links tab, without the new sidebar/topbar navigation.
