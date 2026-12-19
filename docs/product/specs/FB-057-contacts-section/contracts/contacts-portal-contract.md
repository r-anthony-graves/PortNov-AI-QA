# Contacts Portal Contract: FB-057

## Navigation Contract

- Add sidebar item `Contacts` immediately after `Chat Templates`.
- Link target: `GET /Contacts`.
- Active state uses existing `Html.IsSelected(controller: "Contacts")`.
- Suggested icon: Font Awesome contact/address-book icon already available in the project.
- No topbar, profile dropdown, global search or breadcrumb behavior changes except `Home / Contacts` on the new page.

## `GET /Contacts`

Purpose: Show owner-scoped active contacts.

Authorization:

- Requires authenticated Portal user.
- Returns only contacts where `Contact.OwnerUserId == currentUserId`.

UI contract:

- Page title: `Contacts`.
- Main content uses `wrapper wrapper-content`, `ibox`, `ibox-title`, `ibox-content`, `table-responsive`.
- Table columns:
  - 'Name'
  - 'Contacts (all found)'
  - 'Update'
  - `Sessions`
  - `Delete`
- Empty state:
  - No demo data.
  - Clear text indicating contacts appear after chat sessions collect phone or email.
- Row actions:
  - `Sessions` is a link/button to `GET /ChatSessions?ContactId={contactId}`.
  - `Delete` is a POST form button using shared confirmation dialog.

Error behavior:

- Load failure shows shared notification/error and an empty safe model.
- No `DeletedContacts` UI, search, restore or export link is present.

## `POST /Contacts/{contactId}/Delete`

Purpose: Delete an active contact after writing internal audit snapshot.

Authorization:

- Requires authenticated Portal user.
- Requires `Contact.OwnerUserId == currentUserId`.
- Requires antiforgery token.

Behavior:

1. Validate contact belongs to current user.
2. Load active contact, values and session links.
3. In one transaction, create `DeletedContacts` snapshot.
4. Delete active `Contact`, `ContactValue` and `ContactSession` records.
5. Do not delete `ChatSessions`, `ChatMessages`, attachments, structured data, debug logs or summaries.
6. Do not create suppression/tombstone records.
7. Future new client messages may recreate a contact with the same phone/email.

Success result:

- Redirect to `GET /Contacts`.
- Set `TempData["StatusMessage"]` or `TempData["InfoMessage"]` with success.

Failure result:

- Foreign/missing contact returns `NotFound` or redirects with safe error, without revealing whether a foreign contact exists.
- Audit snapshot failure aborts delete and shows error notification.

## `GET /ChatSessions?ContactId={contactId}`

Purpose: Reuse existing Chat Sessions list with an owner-scoped contact filter.

Authorization:

- Requires authenticated Portal user.
- Contact filter is valid only if contact belongs to current user.

Behavior:

- Existing filters remain available: `Status`, `ChatTemplateId`, `DateFrom`, `DateTo`, `Page`, `PageSize`.
- `ContactId` filter joins through active `ContactSessions`.
- If `ContactId` is valid, show only sessions linked to that contact and display a clear active-filter label.
- If `ContactId` is invalid or belongs to another owner, do not reveal foreign contact details; show safe validation notification and no foreign sessions.
- Pagination keeps `ContactId` in generated page URLs.
- Clear filters removes `ContactId` and all other filters.

## Internal Service Contract

### `IContactExtractionService.UpdateFromClientMessageAsync`

Inputs:

- `ChatSession session`
- `ChatMessage clientMessage`
- `DateTime utcNow`
- `CancellationToken`

Behavior:

- Runs after accepted client message persistence.
- Uses only the current session owner scope.
- Extracts full name, phone, email and address from latest client message plus bounded session context.
- Creates/updates/merges contacts only if normalized email or normalized phone is available.
- Links the contact to the current session.
- Does not alter `ChatSessionStructuredDataState.BusinessDataJson`.
- Best-effort: logs safe metadata and does not fail the chat turn on extraction errors.

Output:

- Result with status: `Skipped`, `Created`, `Updated`, `Merged`, `Failed`.
- Counts and ids only; no raw PII in logs.

### `IContactDeletionService.DeleteAsync`

Inputs:

- `Guid contactId`
- `string ownerUserId`
- `string deletedByUserId`
- `CancellationToken`

Behavior:

- Owner-validates before loading PII.
- Writes `DeletedContacts` snapshot before active delete.
- Deletes only contact aggregate records.
- Returns safe result message for UI notifications.

## Non-Contracts

- No public API for contacts.
- No ChatWebApp UI/API change.
- No `DeletedContacts` owner/admin UI in MVP.
- No contact import/export.
- No campaign integration.
