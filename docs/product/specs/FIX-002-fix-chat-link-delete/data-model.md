# Data Model: Correction of deleting the chat link

## Entity: ChatLink

**Purpose**: A public chat template link managed by the owner in Portal and used by the public resolver/client flow.

### Existing Fields

- `Id: Guid` - primary key.
- `ChatTemplateId: Guid` - owner template relation.
- `OwnerUserId: string` - Identity user owner.
- `ChatLinkServerId: int` - server/base URL relation.
- `DisplayName: string?` - optional owner label.
- `Identifier: string` - public URL segment.
- `IdentifierNormalized: string` - normalized unique URL segment.
- `IdentifierType: ChatLinkIdentifierType` - Random or Custom.
- `UsageMode: ChatLinkUsageMode` - Reusable or SingleUse.
- `OpenLimit: int?`, `OpenCount: int` - access counters.
- `PasswordProtected: bool`, `PasswordHash: string?` - password gate state.
- `IsActive: bool`, `DeactivatedUtc: DateTime?` - manual availability state.
- `CreatedUtc: DateTime`, `UpdatedUtc: DateTime`.

### New Field

- `DeletedUtc: DateTime?` - `NULL` means visible/manageable/not deleted; non-null means removed from owner management and unavailable for public new sessions.

### Relationships

- `ChatLink` -> `ChatTemplate` via `ChatTemplateId`.
- `ChatLink` -> `IdentityUser` via `OwnerUserId`.
- `ChatLink` -> `ChatLinkServer` via `ChatLinkServerId`.
- `ChatSession` -> `ChatLink` via required `ChatLinkId`; no cascade delete from `ChatLink` to `ChatSessions`.

### Validation and Constraints

- Pair `(ChatLinkServerId, IdentifierNormalized)` remains unique across active, inactive and deleted links.
- `DeletedUtc` does not relax identifier uniqueness.
- Existing `OpenLimit`, `OpenCount`, identifier and password constraints remain unchanged.
- Existing rows receive `DeletedUtc = NULL` by default/backfill.

### State Transitions

```text
Active (IsActive=true, DeletedUtc=null)
  -> Inactive (IsActive=false, DeactivatedUtc set)
  -> Deleted (DeletedUtc set, unavailable publicly, hidden in management)

Inactive (IsActive=false, DeletedUtc=null)
  -> Active (if limit permits)
  -> Deleted (DeletedUtc set)

Deleted (DeletedUtc set)
  -> terminal for owner UI operations in FIX-002
```

Deleted links cannot be activated, updated, regenerated or returned in the owner `Chat links` list. Repeated delete acts as controlled missing/not found result.

## Entity: ChatSession

**Purpose**: Historical client interaction started through a chat link.

### Relevant Fields

- `Id: Guid`.
- `ChatLinkId: Guid` - required relation to original `ChatLink`.
- `ChatTemplateId: Guid`.
- `OwnerUserId: string`.
- Session token, status, password gate, activity and AI state fields.

### FIX-002 Rule

Existing sessions and dependent messages/field values/AI runs are preserved when their link is soft-deleted. Their `ChatLinkId` remains valid because the `ChatLinks` row remains present.

## Entity: ChatLinkListItemViewModel

**Purpose**: Row shown in Portal `Chat links` tab.

### FIX-002 Rule

Deleted links are not mapped to list items. No visible deleted state is required in the owner UI for this bugfix.

## Entity: LinkResolutionResponse

**Purpose**: Public resolver result used by `ChatWebApp`/public URL flow.

### FIX-002 Rule

Deleted links resolve to a safe unavailable public status (`Inactive` unless implementation explicitly standardizes on `NotFound`) and never to `Ready` or `PasswordRequired`.
