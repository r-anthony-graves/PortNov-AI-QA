# Feature specification: Realtime investments in Portal Sessions

**Feature Branch**: `FB-026-realtime-attachments`
**Created.**: 2026-05-08  
**Status**: Draft  
**Input description**: "ZFB-026: Realtime attachments to Portal Sessions - after a successful file submission by a client from theChatWebApp attachment must appear in Portal Sessions list/detail without reload. Recommended approach: separate internal`ClientAttachmentUploaded` event from ChatWebApp to Portal, DB-backed attachment DTO with owner-scope verification, SignalR event for Portal UI,Append attachments to the `Attachments` block, attachment count update in the Sessions list and Playwright UI test in feature-specificfile Portal.UiTests."

## Purpose and boundaries

- **Purpose of the user script**: an authorized user of the Portal who works on the details page of a particular session inOperator mode, should see a new client attachment immediately after successful upload in ChatWebApp without manual reloadpages.
- **Outside the region**: Upload UI ChatWebApp change, type/size/investment quota change, repeatsending failed uploads, deleting or editing attachments, bulk download/export, email/SMS/webhook file delivery, new pagenew tariff settings and change storage backend.
- **User roles affected**: End client ChatWebApp as a source of successful upload; authorized user Portal as owner of chat/session, working on detail/operator page.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Sections 4 Decision Review, 5.4 AI Dialogue Engine, 5.5 Operator Intervention ModePart real-time viewing activity, 6.3 U.S.-012 Document Attachment, 6.4 U.S.-013 Viewing live chat6.5 US-018 Session Details, 7 Data Storage.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-026: Realtime investments in Portal Sessions`; feature is based on `FB-009`, `FB-010`, `FB-011` and `FB-025`.
- **MVP/US market/out-of-scope check**: feature is included in the MVP for the US market, as it increases the operational value of the session dashboardand real-time monitoring without adding out-of-scope BRD elements such as team accounts, native mobile app, directbilling, HIPAA workflow or formal SLA.

## Clarifications

### Session 2026-05-08

- Q: Do I need to update the attachment count on the General Sessions list with realtime upload? A: No; only update the individual session page where the operator works.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: existing authorized session detail page where the operator works; public pageChatWebApp is only affected as the source of a successful upload event, with no new visual behavior. General list`Sessions` does not change within FB-026.
- **Shapes affected**: No new Portal forms are added; the existing upload form in ChatWebApp retains the ZZXPH0ZZ/ZZXPH1ZZ. rules
- **Affected tables/lists**: the `Attachments` block on the detail page must add an attachment record with the same metadata anddownload action that after reload; the `Sessions` general list and its `Attachments` column do not receive realtime updates within the framework ofThis thing.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: no; owner clarification narrows FB-026 to the existing session detail/operator page without realtime changes to the general list of `Sessions`.
- **Selected and agreed decision**: use the existing detail page and the current `Attachments` block; realtime eventAdds a new attachment to detail and removes the empty state at the first attachment. New tabs, drawers, modals, sidebarsItems, individual pages and realtime count updates are not added to the `Sessions` general list.
- **Component style**: Portal retains `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content animated fadeInRight`, `ibox`, Bootstrap table/grid/classes and Font Awesome `fa-paperclip`; new elements must not break the current INSPINIA/Bootstrap layout.
- **Portal UI Conventions: tabs and confirmation dialog do not apply; recoverable realtime/reconnect errors must usestandard notification stack via `window.Portal.notify` if the user needs a visible message. Native ZZXPH1ZZ/ZZXPH2ZZ isn'tused.

## User scripts and check *(required)*

### User Story 1 - Appears in detail without reload (Priority: P1)

The Portal user keeps an open session detail page. The end client successfully sends the file to ChatWebApp.The owner sees a new attachment in the `Attachments` block without refresh, with secure filename, size, content type, timestamp andThe action of downloading / opening.

**Why is this a priority?**: This is the main user value FB-026 and a direct continuation of ZZXPH1ZZ/ZZXPH2ZZ/ZZXPH3ZZ..

**Independent verification**: Open a detailed page session by the owner, download a valid file from ChatWebApp in the same session, wait for the online update and check for the attachment item without reload.

**Acceptance scenarios**:

1. **Dano.** The owner opened the detail page session without attachments, ** when** the client successfully uploads the file to ChatWebApp, **then** the empty state of the `Attachments` block disappears and the attachment record appears without reload.
2. **Dano.** The detail page already contains attachments, ** when** the client successfully downloads another file, **then** the new record is added to the existing list without duplicating old records.
3. **Dano.** the owner clicks download/open at the online-added attachment, ** when** the file belongs to his session, **then** the same owner-only access is applied as after the reload page.

---

### User Story 2 - Non-owner does not receive or see the attachment (Priority: P1)

The Portal user should not receive realtime events and download access for other people's session attachments, even if he knows the session id or attachment id.

**Why is this a priority?**: attachments may contain PII and end-customer documents; owner isolation is more important than realtime UI convenience.

**Independent verification**: Create a session of one owner, open the Portal by another user, upload attachment to ChatWebApp and check for no realtime update and no direct access to the attachment.

**Acceptance scenarios**:

1. **Dano.** Another authenticated user opened their session detail/operator page, ** when** the client uploads an attachment to someone else's session, **then** the user does not receive the attachment update and does not see the attachment.
2. **Dano.** Another authenticated user tries to open a direct download URL of the online-added attachment, ** when**attachment does not belong to him, **then access is prohibited in a secure way without disclosing the file name or owner data.

### Border cases

- Duplicate or re-delivered internal event `ClientAttachmentUploaded` shall not create a duplicate attachment item on the detail/operator page.
- An event for a missing/deleted/unauthorized session or attachment must be rejected and pledged without posting a SignalR event.
- Events should only be published after successful persisted upload; pending and failed uploads from ChatWebApp do not appear in Portal.
- If the Portal browser is temporarily disconnected, after reconnect/reload, the usual DB-backed detail view should show the correct attachments.
- A long filename must not cause horizontal overflow or overlap in the `Attachments` block and the `Sessions` table.
- If the attachment record exists but the storage file is not available, the UI can show the record, and the download action should give an existing secure error without stack trace.

## Requirements * (required)*

### Functional requirements

- **FR-001**: ChatWebApp MUST send a separate internal `ClientAttachmentUploaded` event to Portal only after successful persisted attachment upload.
- **FR-002**: Internal event MUST contain minimum identifiers sufficient for trusted DB re-read: session id,attachment id and occurred timestamp; filename, path, content and owner data should not be accepted as a source of truth fromevent payload.
- **FR-003**: Portal MUST validate an internal event and download attachment DTO from MS SQL with owner-scope verification prior to publication in browser clients.
- **FR-004**: Portal SignalR MUST publish attachment update only to owner/session-scoped groups available to the current session owner.
- **FR-005**: Detail page MUST online add attachment item to an existing `Attachments` block with filename, formatted size, content type, uploaded UTC and owner-only download URL.
- **FR-006**: Detail page MUST delete the empty state of the `Attachments` block if the online-added attachment is the first in the session.
- **FR-007**: The `Sessions` general list MUST NOT receive new realtime behavior for attachment count within FB-026; correct count after conventional reload remains an existing DB-backed behavior.
- **FR-008**: Re-delivery of the same attachment event MUST NOT create a duplicate attachment item in detail.
- **FR-009**: Portal MUST maintain correct display after reload: online-added attachments must match the normal DB-backed state of the page.
- **FR-010**: Portal MUST ignore pending/failed upload states ChatWebApp and show only successful persisted attachments.
- **FR-011**: UI MUST work correctly on desktop and mobile viewport without overlap filename, metadata, download action and existing operator controls.

### Authorization and security

- **AUTH-001**: Session detail/operator page and SignalR subscriptions are only available through Identity and existing owner group/session group rules.
- **AUTH-002**: Internal ChatWebApp-to-Portal event endpoint must use an already agreed protected eventserver-to-server authentication for realtime notifications; invalid/missing secret/signature rejected prior to payload processing.
- **AUTH-003**: Attachment DTO and download URL must be built after server-side owner check; browser payload must not be builtStorage object key, private filesystem path, secrets, raw session token or PII-heavy content.
- **AUTH-004**: No user/role operations are added; Identity APIs are only used to determine the current owner of the session and SignalR group access.

### Data and models

- **Substances**: `ChatSessionAttachment`, `ChatSession`, owner-scoped realtime attachment DTO.
- **Changes to ApplicationDbContext/EF Core models**: no new entity changes expected; use existing `ChatSessionAttachment` model andquery/view DTO. If the implementation detects a missing field for the accepted upload timestamp/status, stop planning andmatch DB diff.
- **Source of business data**: MS SQL via EF Core/runtime data access; Portal and ChatWebApp share a common database.
- **Business settings/tariffs/limits**: No new business settings are added; upload capacity, size/type limits and storage rules remain in scope ZZXPH0ZZ/ZZXPH1ZZ.
- **File configuration**: new env variables are not expected; use existing `PortalRealtime__*`, `ChatWebAppRealtime__*` and attachment storage placeholders from current `.env.example` if they are already required by the environment.

### Database and Database Project

- **Affected Database Project Objects**: No new schema objects are expected; the existing `Database/dbo/Tables/ChatSessionAttachments.sql` table and existing session/message tables are used.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: No planned destructive operations; the main risk is an incorrect owner-scope query or duplicate UI event handling, not a change in data.
- **Remote target database for sync**: not required if schema diff is missing; if unexpected diff, use development/test MS SQL target of the current Portal/compose environment and separate owner approval.
- **Checking plan after schema sync**: not applicable in the absence of diff; further check that the implementation does not add EF migrations and does not change `Database` unnecessarily.

## Observations and errors

- **Logated events**: successful receipt/processing of `ClientAttachmentUploaded`, rejected invalid internal event, missing session/attachment, forbiddenowner-scope mismatch, SignalR publish failure, UI reconnect/load fallback; no raw file content, storage paths, session tokenhash, shared secrets and excessive PII.
- *User errors**: Happy path updates without notification; reconnect or temporary realtime failure can showA quick recovery message via the standard Portal notification stack that offers refresh only when needed.
- **Developer/operational errors**: Serilog captures event type, session id, attachment id, owner user id where secure, correlation/request id and technical category without file content and secrets.

## Success criteria * (required)*

### Measurable results

- **SC-001**: In 95% of happy path scenarios, a new successful attachment appears in the open Portal detail view within 3 seconds of completing the upload in ChatWebApp.
- **SC-002**: In 100% verified scenarios, the total `Sessions` list does not change the attachment count online due to FB-026; the correct count is available after the usual DB-backed reload.
- **SC-003**: In 100% owner-isolation checks, someone else's authenticated user does not receive a realtime update and cannot download someone else's online-added attachment.
- **SC-004**: In 100% duplicate-event checks, the same attachment id is displayed on the detail/operator page no more than once.
- **SC-005**: After refresh detail, the page shows the same set of attachments that were received online, without discrepancies in user status.
- **SC-006**: On mobile viewport 390px attachment block, filename, metadata and existing operator/detail panels do not overlap and do not cause horizontal scroll.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`; if a complete solution build is blocked by the Database/SSDT environment, clearly fix the cause and build relevant.NET projects.
- **Backend checks**: add/update `Portal.Tests` for processing `ClientAttachmentUploaded`, owner-scope attachment DTO, rejected invalid event, missing attachment/session and duplicate event idempotency.
- **UI checks**: add feature-specific `Portal.UiTests/FB-026-realtime-attachments.cs`; cover online append in detail/operator page, no ZZXPH3Z realtimeupdate on the general list `Sessions`, duplicate event/no duplicate UI, owner isolation, mobile layout. All Playwright testsThe browser must run through `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB026`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: not applicable if existing realtime/attachment env placeholders are used; if implementationAdd a new internal endpoint/config key, update the corresponding `.env.example` secure placeholder with no real secrets.
- **Database checks**: schema sync is not required in the absence of DB diff; check for no EF migrationsUnexpected changes to `Database`. If diff appears, execute schema compare plan against development/test target and confirmNo destructive operations.

## Assumptions

- `FB-009` already provides persistent attachment metadata, owner-only download behavior and storage validation.
- `FB-010` already provides `Sessions` list/detail, attachment count and `Attachments` block; FB-026 updates online only detail/operator page, and the general list remains the usual DB-back counted state after reload.
- `FB-011` already provides the Portal SignalR ZZXPH2Z groups and the protected ChatWebApp-to-Portal internal realtime notification pattern, which FB-026 extends with a new event type.
- `FB-025` already displays successful attachments in ChatWebApp transcript; FB-026 does not change this client UX.
- Portal shows only successful persisted attachments; failed local upload attempts remain only in ChatWebApp UI.
