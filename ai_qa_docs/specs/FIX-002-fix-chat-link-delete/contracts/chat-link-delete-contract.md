# Contract: Chat Link Delete

## MVC POST

```http
POST /Chats/{id}/Links/{linkId}/Delete
```

### Preconditions

- User is authenticated through ASP.NET Core Identity.
- Request includes antiforgery token.
- `{id}` is the owner user's chat template id.
- `{linkId}` is a chat link under that template and owner.

### Success Behavior

- If link is not deleted and has existing `ChatSessions`, service sets `DeletedUtc` and does not remove the row.
- If link has no sessions, service may physically remove it or use the same soft-delete behavior.
- Redirects to `GET /Chats/Edit/{id}?tab=links`.
- Uses standard notification stack with success/status message.
- Link is absent from the `Chat links` tab after redirect.

### Failure Behavior

- Missing, already deleted or not-owned link returns controlled failure result.
- Controller redirects to the same edit page/tab and shows standard error notification.
- No developer exception page is shown.
- No private owner/session details are disclosed.

## Service Contract

```csharp
Task<ChatLinkOperationResult> DeleteAsync(
    Guid chatTemplateId,
    Guid linkId,
    string ownerUserId,
    CancellationToken cancellationToken = default)
```

### Rules

- Query only non-deleted owned links for delete eligibility.
- Determine whether sessions exist for the link.
- Used link: set `DeletedUtc = now`, set `IsActive = false`, update `UpdatedUtc`, preserve row.
- Unused link: physical delete is allowed; soft-delete is also acceptable if tests assert user-visible behavior rather than row removal.
- Log successful delete/soft-delete with `LinkId`, `TemplateId`, `UserId` and used-link fact/count if available.
- Return `Succeeded=false` for missing/not-owned/already-deleted link.

## Public Resolution Contract

### Input

Existing link resolution request with server base URL and identifier.

### Deleted Link Result

- Deleted link must not return `Ready`.
- Deleted link must not create or allow creation of a new `ChatSession`.
- Deleted link returns safe unavailable status. Preferred status: `Inactive`, because the identifier exists but is unavailable.
- Response must not expose owner id, prompt, password hash, session token hash or deleted timestamp.

## Identifier Reservation Contract

- A deleted/soft-deleted link keeps its `(ChatLinkServerId, IdentifierNormalized)` reservation forever.
- Creating a new custom link with the same server and normalized identifier fails with the existing uniqueness/reserved message.
- Random generation must not select deleted identifiers because uniqueness check covers all `ChatLinks` rows.
