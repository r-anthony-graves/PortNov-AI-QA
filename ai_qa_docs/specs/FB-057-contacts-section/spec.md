# Feature specification: Contacts

**Feature Branch**: `FB-057-contacts-section`
**Created.**: 2026-06-25
**Status**: Draft
**Input description**: Implement a new Contacts section, add a link to the left menu after Chat Templates,automatically extract the full name, phone, email and address from the current dialog, do not create a record without being detectedcontact details, deduplication only by phone/email within the current account, keeping in touch with the session,show a list of related sessions through the Chat Sessions filter, add Delete.

## Purpose and boundaries

- **Purpose of the user script**: A Portal user sees end-customer contacts automatically collected from chat sessions and can quickly navigate to related sessions for context.
- **Outside the region**: Manual contact creation/editing, import/export contacts, campaigns, mass mediamailings, scoring, CRM integration, consolidation of contacts between accounts, global system-wide contact index,Change ChatWebApp UI.
- **User roles affected**: Authorized user Portal, owner of chat templates and sessions. Admin-only behavior is not added.
- **BRD compliance**: implements `docs/Product.Name-BRD.md` sections 1, 4, 5.2.3, 5.4 and user histories of `US-011`, `US-018`, asExpands the value of AI data collection and viewing session results. It also supports future campaign/contact context from5.8 without implementing the campaign itself.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `FB-057: Contacts`.
- **Backlog closeout**: After successful implementation of item `FB-057` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current branch `FB-057-contacts-section`.
- **ZMVP/US market/out-of-scope check**: the feature is included in the MVP as the owner-facing representation of contact information already collected throughdialogs, for US SMB rental, HR, auto, services and real estate scenarios. Out-of-scope elements of BRD, includingMultiplayer accounts, direct CRM integrations and campaigns are not affected.

## Clarifications

### Session 2026-06-25

- Q: When should contact extraction be performed for the current session? A: Incrementally after each customer message.
- Q: What happens if the user deletes the contact and the same phone/email meets again in a future dialog? A: Deletedeletes current contact and links, saves audit snapshot to `DeletedContacts` before deleting; future new client messagesThey can create contact again.
- Q: How to store address values for MVP? A: Each address is stored as one full free-text contact value.
- Q: How to Normalize Phone Values for Dedupe A: Normalize phone to E.164 when possible with default region US and save original display value.
- Q: Who can see or restore `DeletedContacts` in MVP? `DeletedContacts` is internal audit only; Portal UI, search, restore and export are not included in the MVP.

## UI, navigation and coordination

- **Pages affected**: a new `Contacts` page; an existing `Chat Sessions` page gets a contact filter.
- **Shapes affected**: POST contact deletion action via an existing confirmation dialog; no new contact input forms; no UI is added to view or restore `DeletedContacts`.
- **Affected tables/lists**: new Contacts table; the existing Chat Sessions list should only be able to show sessions associated with the selected contact.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: in left sidebar add `Contacts` immediately after `Chat Templates`; topbar, profile dropdown and search do not change; new page breadcrumbs use `Home / Contacts`.
- **UI alternatives that require harmonization**: Nope. The user clearly selected a separate section in the left menu, order after `Chat Templates`, table composition of columns and transition `Sessions` to the existing session section with a filter.
- **Selected and agreed decision**: separate owner-scoped page `Contacts` with column table 'Name', 'Contacts (all)found)`, `Update`, `Sessions`, `Delete`; `Sessions` is a link/button on `Chat Sessions` with a query filter oncontact; `Delete` is executed via POST with confirmation.
- **UILib reference examples**: checked by `UILib/table_data_tables.html` for dense table in ZZXPH1ZZ/ZZXPH2ZZ, `UILib/contacts.html` and `UILib/contacts_2.html` for grouping`UILib/sweetalert.html` as reference destructive confirmation, `UILib/notifications.html` and `UILib/toast_notifications.html` as reference operationfeedback For Portal, the existing shared confirmation/notification pattern from `docs/Portal-UI-Conventions.md` is applied, not the UILib demo dependency.
- **Component style**: use existing `_Layout.cshtml`, `_Navigation.cshtml`, `_TopNavbar.cshtml`, `wrapper wrapper-content`, `ibox`, Bootstrap `table table-striped`,`table-responsive`, Font Awesome icons for `Contacts`, `Sessions`, `Delete`; new frontend framework, icon package or pipelineadded.
- **Portal UI Conventions**: destructive `Delete` uses shared confirmation dialog (`data-confirm-*`) and POST form withantiforgery token; successful deletion/errors are shown via shared notification stack (ZZXPH2ZZ/ZZXPH3ZZ). Tabs don'tThis is because Contacts is a separate section.

## User scenarios and verification

### User history 1 - Automatic contact appearance (Priority: P1)

As a Portal user, I want the end-customer contact to appear in Contacts after a dialog where the client provided a phone or email so as not to search for contact information manually in transcript.

**Why is this a priority?**: This is the core business value of the feature; without automatic creation, the Contacts section remains an empty showcase.

**Independent verification**: conduct a chat session for the current account, where the client provides name, phone, email and address; make sure that Contacts has one entry with the found fields and a link to the session.

**Acceptance scenarios**:

1. **Dano.** The current user has no contact with the specified phone or email, ** when** the current session contains the name,phone, email and client address, **then** a new contact of the current user is created containing the values foundand the connection to this session.
2. **Dano.** The current session does not contain a phone or email, ** when** the dialogue is completed or updated, **then** no new Contacts record is created, even if the transcript has a name or address.

---

### User history 2 - Deduplication and addition of contact (Priority: P1)

As a Portal user, I want the same client’s repeat dialogs to complement an existing phone or email contact so that contacts don’t duplicate and keep the history of related sessions alive.

**Why is this a priority?**: dedupe protects data from clogging and makes the `Sessions` button useful.

**Independent verification**: Create two sessions of a current account with the same email or phone and different additional fields; make sure Contacts shows one post, updated information, and both sessions.

**Acceptance scenarios**:

1. **Dano.** The current user already has contact with the email client, ** when** the new session retrieves the same email anda new phone or address, **then** the existing contact is updated with new values and associated with the new session.
2. **Dano.** In another account, there is a contact with the same phone/email, ** when** the current user receives a session withwith this phone/email, **then** only the current user's contact is created or updated, without access to the data of another user.account.
3. **Dano.** The retrieved phone and email individually match two different contacts of the current user, ** when**One session confidently associates these values with one person, then the system combines the contact records of the current one.a user in one record, retaining all unique meanings and links to sessions.

---

### User Story 3 - View Contacts and transition to sessions (Priority: P2)

As a Portal user, I want to see the Contacts table and open a list of related sessions to quickly return to the original dialogues.

**Why is this a priority?**: The user must have a clear owner-facing UI for the automatic collection result.

**Independent verification**: open `Contacts`, check the columns, press `Sessions` for contact with several related sessions and make sure that `Chat Sessions` is filtered by this contact.

**Acceptance scenarios**:

1. **Dano.** The user has contacts, ** when** he opens `Contacts`, ** then** the table shows "Name", "Contacts (all found)", "Update", `Sessions`, `Delete` with owner-scoped data.
2. **Dano.** contact is associated with two sessions, ** when** the user presses `Sessions`, ** then** he enters `Chat Sessions` and sees only sessions associated with the selected contact, with an understandable active filter.
3. **Dano.** The user has no contacts, ** when** he opens `Contacts`, ** then** he sees an empty state without demo data and without error.

---

### User History 4 - Contact Deletion (Priority: P3)

As a Portal user, I want to remove the erroneously created contact to manage my contact list without deleting the original chat sessions.

**Why is this a priority?**: Deletion is necessary to control the quality of data, but does not block the main value of collection and viewing.

**Independent verification**: delete contact via `Delete`, confirm action, see notification, make sure contact has disappeared and associated chat sessions remain available in `Chat Sessions`.

**Acceptance scenarios**:

1. **Dano.** contact is displayed in Contacts, ** when** the user clicks `Delete` and confirms the action, **then**Contact and sessions are deleted for the current account and sessions are not deleted.
2. **Dano.** contact is deleted after confirmation, ** when ** delete is successful, ** then ** before deletion nThe audit is recorded in `DeletedContacts` with snapshot contact data, its values and session links without deleting the original chat.sessions.
3. **Dano.** The user cancels the confirmation dialog, ** when** he presses cancel, close, Esc or background, ** then** contact remains unchanged and no entry is created in `DeletedContacts`.
4. **Dano.** The user deleted the contact ** when ** the future new client message of the current account appears again.phone or email, then the system can create a new contact without using suppression/tombstone.

### Border cases

- The dialogue contains only a name or only an address without a phone/email: contact is not created because dedupe is only allowed by phone/email.
- Phone/email in transcript occur as part of someone else's example, signature, instruction, or operator message without communication.end customer: contact is not created or updated without sufficient assurance that the data relates to the customercurrent session.
- One dialog contains multiple phones, emails, or addresses of a single customer: all unique values are stored in ‘Contacts (all found)’.
- Each address found is stored and displayed as one full free-text value; parsing on street/city/state/ZIP/country is not required for an MVP.
- One dialog clearly contains different contacts of different people: the system retains only the contact related to the end client of the current session; ambiguous additional contacts are not created.
- phone/email values differ in formatting, register or spaces: dedupe uses normalized values, and UIIt shows a human-readable version. Phone normalizes to E.164 when possible with default region US; original displayThe value is stored for UI.
- Remote contact must not delete transcript, attachments, collected fields, debug log or the chat session itself.
- The contact Chat Sessions filter must be owner-scoped and not accept another user's contact id.

## Requirements

### Functional requirements

- **FR-001: The system MUST incrementally analyze the current chat session after each client message.account and retrieve only the following contact fields: full name, phone, email, address.
- **FR-002**: The system MUST create or update contact only if at least one phone or email related to the end customer is detected in the current session.
- **FR-003**: The system MUST NOT create contact if no contact fields are found in the current session or only a name/address is found without a phone/email.
- **FR-004**: The system MUST execute dedupe only within the current account and only at normalized values nPhone normalizes to E.164 when possible with default region US and original display value is savedfor display.
- **FR-005**: If the phone or email found matches the existing contact of the current account, the system MUSTSupplement this contact with new non-empty values, update the date of change and link the contact to the current session.
- **FR-006**: If the phone or email found does not match the existing contact of the current account, the system MUST create a new contact of the current account and link it to the current session.
- **FR-007**: If the phone/email found links multiple contacts of the current account, the system MUST combine them into one contact without losing the unique contact values and session links.
- **FR-008: The system MUST maintain a link between the contact and each session that created or updated the contact for subsequent reference.
- **FR-009**: The User MUST see the `Contacts` section in the left sidebar immediately after `Chat Templates`.
- **FR-010**: The Contacts page MUST show the owner-scoped table with the columns "Name", "Contacts (all found)", "Update", `Sessions`, `Delete`.
- **FR-011**: Column 'Contacts (all found)' Must show all known phone, email and address values of the contact inReadable format, no hidden system-wide data; each address is displayed as one full free-text value.
- **FR-012**: The `Sessions` button MUST redirect the user to `Chat Sessions` with an active filter over the selected contact.
- **FR-013**: `Chat Sessions` MUST maintain a contact filter and display only the sessions of the current account associated with that contact.
- **FR-014**: The ZZXPH0Z button MUST delete the contact and its contact-session links only after the confirmation dialog.Original chat sessions and transcript data are not deleted, suppression/tombstone is not created for future extraction.
- **FR-015**: Prior to successful deletion of contact, the system MUST retain an audit snapshot in ZZXPH0Z, including the owner,contact display label, deleted by phone/email/address values, associated session ids, timestamps delete and user,who performed the removal.
- **FR-016**: After create/update/delete, the system MUST show clear success/error notifications without page-wide banners.
- **FR-017**: The system MUST log contact create/update/merge/delete and rejected cross-owner/filter attempts without secrets, transcript bodies and excess PII.
- **FR-018**: `DeletedContacts` MUST be internal audit storage only; Portal UI, search, restore action and export of remote contacts are not included in the MVP.

### Authorization and security

- **AUTH-001**: Access to Contacts and the Chat Sessions filter by contact is only allowed to an authorized Portal user for contacts/sessions of his own account.
- **AUTH-002**: `Delete` is a state-changing POST action and requires antiforgery token, server-side owner validation and shared confirmation dialog.
- **AUTH-003**: Admin role does not receive system-wide contact browsing within this feature; any admin/audit screens remain outside scope.
- **AUTH-004**: Phone/email/address end customers are considered PII; they must not fall into metrics payloads, debug panel messages or logs in raw form.
- **AUTH-005**: `DeletedContacts` contains deleted PII snapshot and must not be accessed through owner-facing Portal UI, public routes, export or restore flows under the MVP.

### Data and models

- **Substances**: `Contact` (owner, display name, timestamps), `ContactValue` or equivalent storage of multiple phone/email/addressvalues where phone has normalized E.164 key when possible plus original display value and address is stored as fullfree-text value, `ContactSession` link between contact and chat session, `DeletedContacts` audit snapshot for deleted contact datalinks, extraction provenance for session/update confidence where needed.
- **Changes to ApplicationDbContext/EF Core models**: New owner-scoped contact models and session links are required; EF Core runtime data access is used for reading/write, but the scheme is managed through a Database project, not EF migrations.
- **Source of business data**: Common MS SQL database Portal/ChatWebApp via EF Core runtime access.
- **Business settings/tariffs/limits**: There are no new business-managed settings, tariffs or limits.
- **File configuration**: No new connections, secrets or `.env.example` variables are required.

### Database and Database Project

- **Affected Database Project Objects**: add tables/objects for contacts, contact values, contact-session links and`DeletedContacts`; add owner-scoped foreign keys to user/account and chat sessions; add unique/searchindexes for normalized phone/email within the owner; add constraints for value type; audit snapshot before deletion ncan be implemented via Database trigger or server-side delete flow by plan, but the presence of `DeletedContacts`Of course.
- **Expected schema diff**: new tables contacts/contact values/contact-session links/ZZXPH0ZZ, indexes `(OwnerUserId, NormalizedEmail)`, `(OwnerUserId, NormalizedPhone)`, index/constraintfor `(ContactId, SessionId)`, timestamps ZZXPH4ZZ/ZZXPH5ZZ, audit field ZZXPH6ZZ/ZZXPH7ZZ; phone values store original display value and normalized E.164key when possible with US default region; address values are stored as full free-text values without structured addresscolumns; existing chat session tables should not lose data.
- **Transfer/backfill/cleanup of data**: backfill existing historical sessions are not included in the MVP; contacts are created/updated forSessions processed after implementation. If the implementation decides to add a secure one-time historical scanSessions require separate owner approval prior to planning.
- **Risks of deleting/changing existing data**: low when adding new tables; risk of destructive delete limited to contactrecords and links, not chat sessions, and mitigated by mandatory snapshot recording in `DeletedContacts` before deletion. `DeletedContacts`ZZZstores PII for internal audit and must not be opened by owner-facing UI/export/restore. Schema Syncexisting session/message/attachment data.
- **Remote target database for sync**: Existing shared MS SQL database Portal/ChatWebApp of the selected implementation environment; connection details are not fixed in spec and are taken from the standard Database project sync process.
- **Checking plan after schema sync**: check for new tables, indices, foreign keys/constraints; create contact viatest flow; check owner isolation, dedupe by normalized phone/email, E.164 phone normalization with US default regionfree-text address storage, link with session, delete contact creates `DeletedContacts` snapshot without deleting session.

## Observations and errors

- **Logated events**: contact extraction ZZXPH0Z key, contact created, contact updated, contacts merged, contact-sessionlinked, contact delete audit snapshot saved, contact deleted, contact filter applied, owner validation rejected. Logs.use contact/session ids, owner id and counts/status, but not raw phone/email/address/transcript.
- **Runtime service debug panel**: not used to display contact PII; debug entries shouldbe sanitized and session-scoped, without persistence of the new raw PII beyond contact tables and `DeletedContacts`.
- **User errors**: Contacts empty state, delete failure, contact not found, forbidden/cross-owner contact filter and invalid filter are displayed via standard notifications or inline validation for Sessions filter.
- **Developer/operational errors**: extraction/normalization/schema/data access failures are logged through Serilog with safe metadata; failed extraction must not break the end client's chat flow.

## Criteria for success

### Measurable results

- **SC-001**: In 95% of test sessions, where the end client explicitly communicates a phone or email, a contact appears, oris updated in Contacts after processing this client message and no later than the next update of the Portal UI / page.
- **SC-002**: In 100% of test duplicate cases with the same normalized phone or email within the same account, the system shows one contact and several related sessions.
- **SC-003**: In 100% cross-account duplicate cases, the same phone/email does not disclose or update the contacts of another account.
- **SC-004**: The user can open Contacts, go through `Sessions` to the filtered list and open the original session from this list.
- **SC-005**: Delete contact removes contact and links, stores 100% of related chat sessions, transcripts and attachments, and creates `DeletedContacts` audit snapshot in 100% successful delete scripts.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore`.
- **Backend checks**: add/update Portal.Tests tests for extraction gate, E.164 phone normalization with US defaultregion and display value preservation, email normalization, owner-scoped dedupe, merge conflict, free-text addressvalue, session linking, delete audit snapshot in `DeletedContacts`, delete-without-session-delete and Chat Sessions contact filter.
- **UI checks**: add/update feature-specific Playwright tests in `Portal.UiTests` for sidebar order after `Chat Templates`,Contacts empty state/table/actions, Sessions redirect/filter, Delete confirmation cancel/confirm, no owner-facing UI for `DeletedContacts`desktop/mobile has no overlays. UI reference: `UILib/table_data_tables.html`, `UILib/contacts.html`, `UILib/contacts_2.html`, `UILib/sweetalert.html`, `UILib/notifications.html`, `UILib/toast_notifications.html`. Tests shouldUse `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB057`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: No new connections/integrations/secrets.
- **Database checks**: schema compare/sync through Database project, verification of new contact tables/indexes/constraints, `DeletedContacts` audit table and delete audit behavior, no EF migrations, no destructive changes to ZZXPH3Z
- **Feature Backlog closeout**: After successful checks, update `docs/Feature-Backlog.md` item `FB-057` to `[x]` and enable itchange to final commit; if item remains `[ ]`, specify blocker and do not call feature completed.

## Assumptions

- Contact is created only if you have a phone or email, because dedupe is only allowed for these fields; a name/address without phone/email does not give a reliable key and does not create a record.
- Automatic contact collection is a platform-managed contact extraction over the current session.incrementally after each client message and does not require the user to explicitly add these fields to ZZXPH0Z;You must not change the clean business JSON unless prompt has requested these fields.
- In MVP, contacts are created/updated for new or updated sessions after implementation; mass backfill historical sessions require a separate solution.
- `Delete` means deletion of contact record and contact-session associations after saving audit snapshot to `DeletedContacts`, butNot the original chat sessions; future new client messages with the same phone/email can create contact again.
- The contact name displayed is taken from the last confidently extracted full name; if no name is present, the UI shows the email or phone as a fallback label.
