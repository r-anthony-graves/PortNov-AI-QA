# Research: Correction of deleting the chat link

## Decision: Soft-delete for used ChatLink

**Rationale**: `ChatSessions.ChatLinkId` is a mandatory FK communication with `ChatLinks`; physical deletion of used link breaks referentialintegrity. Soft-delete saves historical link, transcript/session data and user expectation to remove link fromfurther use.”

**Alternatives considered**:

- Cascade delete sessions: Rejected because it results in loss of history and contradicts BRD storage requirements.
- Set null on `ChatSessions.ChatLinkId`: Rejected because the current model requires the `ChatLinkId` and will lose the exact historical attribution.
- Prohibit deletion of used link: Rejected to clarify; the owner has chosen hiding via soft-delete.

## Decision: `DeletedUtc` as Lifecycle Marker

**Rationale**: Nullable timestamp provides a simple default for existing rows (Z`NULL`), stores the moment of deletion forDiagnostics and does not conflict with the current ZZXPH1ZZ/ZZXPH2ZZ, which already describe the temporary disabling of the link.

**Alternatives considered**:

- `IsDeleted BIT`: Simpler, but worse for audits and logs.
- Enum status: broader than bugfix and may require rewriting existing active/inactive. logic
- `IsActive = false` only: Not enough because the inactive link remains manageable/visible, and the requirement requires you to hide the deleted link.

## Decision: Deleted identifiers remain reserved

**Rationale**: Old public URLs could be sent to customers. Reuse of the identifier can sendOld URL to new chat and create privacy/security confusion. Existing unique index on server + normalized identifierSupports this rule if deleted rows are not excluded from uniqueness.

**Alternatives considered**:

- Reuse after deletion: Rejected due to the risk of reviving old URLs.
- Reuse only the same owner/template: More complex, worse explained and does not eliminate the risk to the recipients of the old link.

## Decision: Public resolver returns existing unavailable status

**Rationale: The contract already supports secure unavailable statuses. For deleted link it is enough to return `Inactive`or similar unavailable status without disclosure of owner/template internals and without running session creation.

**Alternatives considered**:

- New public status `Deleted`: Not necessary for the client and can reveal lifecycle detail.
- Treat as `NotFound`: Safe, but with the current API, it can be difficult to distinguish diagnostics; the final selection of `Inactive` vs `NotFound` can be fixed in tasks if the tests use one status.

## Decision: UI without new navigation

**Rationale**: User flow already exists: delete button in `Chat links` tab with confirmation dialog. Bugfix shouldReplace backend behavior and notification result without creating a new page or modal.

**Alternatives considered**:

- Separate archive UI: redundant for bugfix.
- Warning-only flow: Rejected to clarify because owner chose delete/soft-delete.
