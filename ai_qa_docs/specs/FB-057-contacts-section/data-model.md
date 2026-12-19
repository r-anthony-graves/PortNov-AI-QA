# Data Model: FB-057 Contacts

## Contact

Owner-scoped active contact aggregate shown in `Contacts`.

| Field | Type | Rules |
|---|---|---|
| `Id` | `Guid` | Primary key. |
| `OwnerUserId` | `string` | Required, max 450, FK to `AspNetUsers.Id`; all queries must filter by this value. |
| `FullName` | `string?` | Max 200; latest confidently extracted full name. |
| `DisplayLabel` | `string` | Required, max 260; uses `FullName`, then email, then phone fallback. |
| `CreatedUtc` | `DateTime` | Required, default `sysutcdatetime()`. |
| `UpdatedUtc` | `DateTime` | Required, updated when values/session links change. |
| `LastExtractedUtc` | `DateTime?` | Last successful create/update from a client message. |

Relationships:

- One `Contact` has many `ContactValue`.
- One `Contact` has many `ContactSession`.
- `Contact` delete removes active values/links only after `DeletedContacts` snapshot is written.

Validation:

- Active `Contact` must have at least one key value: normalized email or normalized phone.
- Contact is never matched across owners.
- Merge is allowed only when multiple contacts under the same `OwnerUserId` match extracted normalized phone/email values.

## ContactValue

Stores active contact values. Phone/email values provide dedupe keys; address values are display-only.

| Field | Type | Rules |
|---|---|---|
| `Id` | `Guid` | Primary key. |
| `ContactId` | `Guid` | Required FK to `Contacts.Id`. |
| `OwnerUserId` | `string` | Required denormalized owner key for unique indexes and owner-scoped queries. |
| `ValueType` | `byte` | Required enum: `1 = Phone`, `2 = Email`, `3 = Address`. |
| `DisplayValue` | `string` | Required, max 500; original human-readable value. |
| `NormalizedValue` | `string?` | Required for phone/email dedupe when normalizable; null for address. |
| `SourceSessionId` | `Guid?` | Session where this value was first observed. |
| `SourceMessageId` | `Guid?` | Client message where this value was first observed when available. |
| `CreatedUtc` | `DateTime` | Required. |
| `UpdatedUtc` | `DateTime` | Required. |

Indexes/constraints:

- Unique filtered index on `(OwnerUserId, ValueType, NormalizedValue)` where `ValueType IN (1, 2)` and `NormalizedValue IS NOT NULL`.
- Nonclustered index on `(ContactId, ValueType)`.
- Check constraint for allowed `ValueType`.
- Address values are stored as full free-text values; no street/city/state/ZIP/country columns.

Normalization:

- Email normalized by trimming and upper-invariant or lower-invariant canonical value consistently across code/tests.
- Phone normalized to E.164 when possible with US default region; original display value is preserved.
- If a phone cannot be normalized and no normalized email exists, it must not become the only dedupe key.

## ContactSession

Many-to-many link between active contact and chat sessions that created or updated it.

| Field | Type | Rules |
|---|---|---|
| `Id` | `Guid` | Primary key. |
| `ContactId` | `Guid` | Required FK to `Contacts.Id`. |
| `OwnerUserId` | `string` | Required owner key. |
| `ChatSessionId` | `Guid` | Required FK to `ChatSessions.Id`. |
| `FirstLinkedUtc` | `DateTime` | Required. |
| `LastUpdatedUtc` | `DateTime` | Required. |
| `LastClientMessageId` | `Guid?` | Latest client message that caused link/update. |

Indexes/constraints:

- Unique index on `(ContactId, ChatSessionId)`.
- Index on `(OwnerUserId, ChatSessionId)` for reverse lookup.
- Index on `(OwnerUserId, ContactId, LastUpdatedUtc DESC)` for owner-scoped filtering.

Behavior:

- Clicking `Sessions` in Contacts redirects to `GET /ChatSessions?ContactId={contactId}`.
- Chat Sessions filter must first validate that the contact belongs to the current user.

## DeletedContact

Internal audit-only snapshot written before contact deletion.

| Field | Type | Rules |
|---|---|---|
| `Id` | `Guid` | Primary key. |
| `OwnerUserId` | `string` | Required owner key. |
| `OriginalContactId` | `Guid` | Active contact id before deletion; no FK to deleted row. |
| `DisplayLabel` | `string` | Required, max 260. |
| `FullName` | `string?` | Max 200. |
| `ValuesJson` | `string` | Required JSON snapshot of deleted phone/email/address values including display and normalized values. |
| `SessionIdsJson` | `string` | Required JSON array of linked session ids. |
| `DeletedUtc` | `DateTime` | Required. |
| `DeletedByUserId` | `string` | Required, max 450. |
| `SnapshotSchemaVersion` | `int` | Required, default `1`. |

Constraints:

- Internal audit storage only; no owner-facing Portal UI, search, restore or export in MVP.
- Logs reference snapshot id/counts only, not raw PII.
- Snapshot is written in the same transaction as the active contact delete.

## ContactExtractionResult

Runtime DTO, not persisted directly.

| Field | Type | Rules |
|---|---|---|
| `FullName` | `string?` | Confidently extracted full name. |
| `Phones` | collection | Display + normalized E.164 when possible. |
| `Emails` | collection | Display + normalized email. |
| `Addresses` | collection | Full free-text address values. |
| `Confidence` | enum/string | Enough for service to skip ambiguous values. |
| `SourceSessionId` | `Guid` | Current session only. |
| `SourceMessageId` | `Guid` | Current client message. |

Rules:

- If no normalized email and no normalized phone is present, do not create or update a contact.
- If only name/address is present, skip contact creation.
- If extraction fails, log safe metadata and leave chat flow unchanged.

## State Transitions

```text
No contact
  -> Contact created
     when a current owner session yields at least one normalized phone/email.

Contact active
  -> Contact updated
     when a later current owner session/message yields new non-empty values.

Contact A + Contact B
  -> Merged contact
     when one extraction maps normalized phone/email values to multiple active contacts under the same owner.

Contact active
  -> DeletedContact snapshot + active contact removed
     when owner confirms Delete.

DeletedContact snapshot
  -> No active state change
     internal audit only; future new client messages may create a new active contact.
```

## View Models

### ContactListViewModel

- `IReadOnlyList<ContactRowViewModel> Contacts`
- `bool HasContacts`

### ContactRowViewModel

- `Guid ContactId`
- `string Name`
- `IReadOnlyList<string> ContactValues`
- `DateTime UpdatedUtc`
- `int SessionCount`
- `string SessionsUrl`

### ChatSessionDashboardFilterViewModel additions

- `Guid? ContactId`
- `string? ContactLabel`
- `HasFilters` includes `ContactId`
- `Normalize()` rejects invalid `ContactId` only after service owner validation; invalid/foreign contact produces a validation warning and empty/cleared filter.
