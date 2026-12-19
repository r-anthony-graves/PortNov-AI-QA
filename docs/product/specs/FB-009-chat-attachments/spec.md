# Specification of the feature: Chat investments

**Feature Branch**: `FB-009-chat-attachments`
**Created.**: 2026-05-05
**Status**: Draft
**Input description**: "FB-009: Chat attachments - upload of documents / photos, session binding, tariff and size restrictions, viewing of attachments by the user of the platform

## Purpose and boundaries

- **Purpose of the user script**: The end client can attach a document or photo during the chat, and the platform user can see these attachments in the context of a particular chat session.
- **Outside the region**: File editing/annotation, OCR/AI- analysis of attachment content, industrial-grade antivirus service, public file links, bulk download/export attachments, email/SMS/webhook file delivery, commands/multi-user accounts.
- **User roles affected**: end client without registration; authorized user of the platform owning the chat / session; administrator only within the framework of existing technical rights, if any.
- **BRD compliance**: `docs/Product.Name-BRD.md` Sections 6.3 US-012 "Attachment of Documents", 7 "Data Storage", 8 "Tariff Plans", 9 "Configurable System Restrictions".
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-009: Chat investments.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP for the US market, as file attachments are specified in the tariff features and user history of US-012; according to the current product solution, attachments are available on all current plans of Free/Basic/Gold, and out-of-scope BRD items are not affected.

## Clarifications

### Session 2026-05-05

- Q: Where should a platform user view MVP investments? A: Temporary minimum session attachments list.
- Q: Which upload UI do you choose for client chat UI? A: Icon button next to the message field.
- Q: What file formats are allowed in MVP? A: PDF, JPEG, PNG, DOC, DOCX, HEIC.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: client chat UI in `ChatWebApp`; authorized session/chat viewing in `Portal` for the session owner.
- **Shapes affected**: The form of sending a message in the client chat UI receives the icon button of selecting a file next to the message field and the upload state; the possible form of deleting / hiding attachments is not included in the MVP.
- **Affected tables/lists**: Temporary minimum session attachments list in Portal with specific session files; full session detail page remains for FB-010.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: No new global navigation elements are planned; attachments must be accessed from the existing chat/session context through a temporary minimum session attachments list.
- **UI alternatives that require harmonization**: No; upload control in client chat UI is placed as an icon button next to the message field.
- **Selected and agreed decision**: Viewing attachments in Portal is implemented as a temporary minimum session attachments list; upload in ChatWebApp is implemented as an icon button next to the message field.
- **Component style**: Portal uses `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap ZZXPH5ZZ/ZZXPH6ZZ, `form-group`, `form-control`, ZZXPH9Z, ZZXPH10Z, Font Awesome layout icons; ChatWebApp retains existing mobile chat without a new end framework.
- **Portal UI Conventions: destructive actions are not available under the MVP; operation results use notification stack in the Portal; if attachments are shown in the tab within the existing context, the standard tab pattern from `docs/Portal-UI-Conventions.md` is applied.

## User scripts and check *(required)*

### User Story 1 - Customer Uploading (Priority: P1)

The end client goes through the chat link and attaches a document or photo to the current session without registering.

**Why is this a priority?**: This is the core value of FB-009 and the direct implementation of BRD US-012.

**Independent verification**: Open an active chat link as an end client, select a supported file, send it and see confirmation in the chat without creating an account.

**Acceptance scenarios**:

1. **Dano.** an active chat session at the rate where attachments are allowed, ** when** the client selects a valid file and sends it, **then** the file is saved and linked to that session.
2. **Dano.** a file of an inappropriate type or size is selected, ** when** the client tries to send an attachment, **then** the system shows an understandable error and does not save the file.
3. **Dano.** `Attachments` capability is disabled for a plan or environment via business settings, ** when** the client sees a chat UI, **then** the upload capability is not available or the upload attempt is blocked with a neutral explanation.

---

### User Story 2 - Viewing attachments by the platform user (Priority: P1)

An authorized user of the platform opens a session of his chat and sees a list of files attached by the client with basic metadata and the ability to open or download the file.

**Why is this a priority?**: Without viewing attachments, upload does not provide business value to the platform user.

**Independent verification**: After downloading the attachment by the client, enter the Portal by the chat owner and make sure that the attachment is visible only in the session of this owner.

**Acceptance scenarios**:

1. **Dano.** session with one or more attachments, ** when** the owner opens the agreed viewing screen, **then** he sees the file name, type, size, download date and opening/download action.
2. **Dano.** The user of the platform does not own the chat/session, ** when ** he tries to open the attachment using a direct URL or identifier, ** then ** access is forbidden.

---

### User Story 3 - Application of investment limits (Priority: P2)

The system applies business-managed capability and maximum attachment size so that the chat owner does not exceed the permitted capabilities of the current plan configuration. According to the current product solution, attachments are included on all current Free/Basic/Gold plans; blocked scripts are checked through the disabled capability/config override, not through the default Free.

**Why is this a priority?**: The investment limits are specified in the MVP rates and must work in runtime, but the custom upload/view flow is more important.

**Independent verification**: Configure the tariff restrictions in the database and check the allowed / prohibited attempts of upload without changing the code.

**Acceptance scenarios**:

1. **Dano.** Free, Basic or Gold with enabled capacity `Attachments`, ** when** the client tries to download a valid file within the limit, **then** upload is allowed for any current plan.
2. **Dano.** `Attachments` capability is disabled via business settings/override, ** when** the client tries to download the file, ** then** upload is blocked and the quota block event is logged without the file contents.
3. **Dano.** any current plan with a maximum attachment size, ** when** the client downloads a file above the limit, **then** the file is rejected until saved as a business attachment.

### Border cases

- Resending the same form after a successful upload should not create a duplicate without a new explicit file selection.
- A network break or storage error should show a recoverable error to the client and not create a "broken" attachment record.
- An empty file, file without a name, executable file or file with an unsupported MIME type is rejected.
- Attachments should not be accessed through guessable public URLs.
- A session, chat, or link in an inactive/completed state must follow existing messaging rules; if messages can no longer be sent, upload is also unavailable.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST allow the end client to upload a document or photo as part of an ongoing chat session on any current Free/Basic/Gold plan if the `Attachments` capability is active in business settings.
- **FR-002**: The system MUST link each attachment to a specific session, chat template/link context, and data owner so that the attachment cannot be confused between sessions.
- **FR-003**: The system MUST store for each attachment at least the original file name, normalized content type, size, download date, session ID, and availability status.
- **FR-004**: The system MUST reject upload if the capacity of `Attachments` is disabled in business settings/config override or the file exceeds the maximum attachment size specified by the business settings in the database.
- **FR-005**: The system MUST limit the permissible types of MVP allowlist files: PDF, JPEG, PNG, DOC, DOCX, HEIC.
- **FR-006**: The system MUST show the authorized session owner a list of attachments with basic metadata and the action to open/download the file.
- **FR-007: The system MUST prohibit viewing and downloading attachments to users who do not own the relevant session.
- **FR-008: The system MUST show the end customer understandable upload errors without disclosing internal paths, storage details, stack trace or secrets.
- **FR-009**: The system MUST retain the attachments for the lifetime of the account according to the BRD until the owner or administrative retention policy deletes the associated data in future features.
- **FR-010**: The system MUST display an empty state if the session has no attachments.

### Authorization and security

- **AUTH-001**: Upload is only available to the end client via valid chat session/link flow; viewing and downloading in Portal is only available to the authorized session owner through Identity user ownership checks or an existing policy.
- **AUTH-002**: All POST/state-changing upload actions require server-side validation; Portal state-changing forms use antiforgery token, and ChatWebApp upload endpoint must use equivalent protection compatible with a public chat session.
- **AUTH-003: No user/role operations are added; existing Identity APIs are only used to determine the owner of the Portal session.
- **AUTH-004**: The system must not log file contents full of PII payloads, storage secrets or temporary signed URLs.

### Data and models

- **Substances**: ChatSessionAttachment: ID, session id, owner user id via session/chat, original file name, stored object key/path, content type, byte size, uploaded at, status.
- **Changes to ApplicationDbContext/EF Core models**: Requires a new runtime EF Core model for metadata attachments and link to the existing session model; EF migrations are not used.
- **Source of business data**: MS SQL via EF Core for metadata, tariffs and limits; binary content is stored in the agreed storage backend, and the database stores the link/object key.
- **Business settings/tariffs/limits**: `Attachments` capability is active for all current Free/Basic/Gold plans, and the maximum attachment size is taken from shared MS SQL runtime settings set by ZZXPH1ZZ/ZZXPH2ZZ; new hardcoded YAML/JSON settings are not allowed.
- **File configuration**: If the storage backend requires environment variables, `.env.example` must obtain secure placeholder names with no real secrets; a specific backend is selected at the planning stage.

### Database and Database Project

- **Affected Database Project Objects**: new metadata table attachments session, external key session, indexes session id and uploaded at; possibly constraint size/status.
- **Expected schema diff**: Adding the attachment metadata table without changing existing session/transcript. data
- **Transfer/backfill/cleanup of data**: Backfill is not required; existing sessions get an empty list of attachments.
- **Risks of deleting/changing existing data**: Direct deletion of existing data is not planned; the risk is associated with an incorrect FK connection to the session and should be checked by schema compare.
- **Remote target database for sync**: Development/test MS SQL base used by Portal/ChatWebApp compose stack; production sync beyond the current task.
- **Checking plan after schema sync**: Check for a new table, FK, indices, the ability to create attachment metadata for the test session and ban orphan metadata.

## Observations and errors

- **Logated events**: Successful upload metadata, rejected upload by tariff/size/type, storage failure, forbidden attachment access, attachment view/download by owner; without file content and without secrets.
- **User errors**: The client sees short recoverable messages ("File is too large", "This file type is not supported", "Attachments are not available for this chat"); the user sees the notification/empty/error state at UI conventions.
- **Developer/operational errors**: Serilog writes a technical cause, correlation/session identifiers and category error without PII-heavy payloads and without raw file content.

## Success criteria * (required)*

### Measurable results

- **SC-001**: The client can attach a valid file to the chat session within 30 seconds or less after selecting the file.
- **SC-002**: 100% of the attachments downloaded in the happy path tests are visible to the owner in the correct session and are not available to another user.
- **SC-003**: 100% of verified data access, file size and type violations are rejected before an attachment appears in the session list.
- **SC-004**: A Portal user can open a session attachment list without knowing the technical file identifier.
- **SC-005**: Upload errors do not reveal internal paths, storage backend secrets, or stack trace in the UI.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: add/update tests to `Portal.Tests` for tariff/size/type validation, ownership checks, attachment metadata persistence and forbidden access.
- **UI checks**: add/update Playwright UI tests in `Portal.UiTests` for client upload control, successful upload, error states, Portal list of attachments, forbidden/empty states, desktop/mobile no overlays.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <filter>`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: If scheduling selects a new storage backend or secret/config variables, check `.env.example` with canonical variable names and secure placeholders; otherwise, "Not applicable."
- **Database checks**: schema compare/sync for the Database project, FK/indexes/constraints validation and smoke test creating metadata for the session.

## Assumptions

- Attachments are allowed for all current Free, Basic, and Gold plans; checking blocked upload is done through the disabled capability/config override, not through the default Free.
- The maximum size of the attachment is taken from the existing business settings of the MS SQL model, and the specific value is determined by the tariff / setting data.
- The client upload is part of the normal chat flow and does not require the end customer registration.
- MVP does not require removal of attachments by the user of the platform.
- The binary content of the file is not stored in the tracked source tree and does not fall into the logs.
