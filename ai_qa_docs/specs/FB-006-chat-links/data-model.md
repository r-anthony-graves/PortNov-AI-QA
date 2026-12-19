# Data Model: Chat link management

## ChatLinkServer

Represents a selectable server base URL used as the first component of a public chat link.

| Field | Type | Rules |
|-------|------|-------|
| Id | int | Primary key |
| DisplayName | nvarchar(120) | Required; shown in dropdown, e.g. `Product.Name` |
| BaseUrl | nvarchar(300) | Required; absolute HTTPS URL without trailing slash; default row `https://chatby.link` |
| IsDefault | bit | Exactly one default active server for FB-006 deployment |
| IsActive | bit | Only active servers are shown in dropdown |
| CreatedUtc | datetime2 | Required |
| UpdatedUtc | datetime2 | Required |

Relationships:

- `ChatLinkServer` has many `ChatLink`.

Indexes and constraints:

- Unique active `BaseUrl`.
- Check `BaseUrl` starts with `https://`.
- Check no trailing slash after normalization.
- Seed/default data includes `https://chatby.link`.

## ChatLink

Represents one public link belonging to one chat template.

| Field | Type | Rules |
|-------|------|-------|
| Id | uniqueidentifier | Primary key |
| ChatTemplateId | uniqueidentifier | Required, FK to `ChatTemplates.Id` |
| OwnerUserId | nvarchar(450) | Required, denormalized for ownership checks; FK to `AspNetUsers.Id` |
| ChatLinkServerId | int | Required, FK to `ChatLinkServers.Id` |
| DisplayName | nvarchar(160), null | Optional owner-facing label for distinguishing multiple links |
| Identifier | nvarchar(120) | Required, URL-safe public identifier as displayed |
| IdentifierNormalized | nvarchar(120) | Required uppercase/lowercase canonical value for uniqueness |
| IdentifierType | tinyint | Required: 1=Random, 2=Custom |
| UsageMode | tinyint | Required: 1=Reusable, 2=SingleUse |
| OpenLimit | int, null | Optional positive limit; null = no numeric limit |
| OpenCount | int | Required, default 0 |
| PasswordProtected | bit | Required |
| PasswordHash | nvarchar(max), null | Required only when password protection enabled; never displayed/logged |
| IsActive | bit | Required; default true |
| DeactivatedUtc | datetime2, null | Set when owner deactivates link |
| CreatedUtc | datetime2 | Required |
| UpdatedUtc | datetime2 | Required |

Relationships:

- `ChatLink.ChatTemplateId` references `ChatTemplates.Id`.
- `ChatLink.OwnerUserId` references `AspNetUsers.Id`.
- `ChatLink.ChatLinkServerId` references `ChatLinkServer.Id`.

Indexes and constraints:

- Unique `(ChatLinkServerId, IdentifierNormalized)`.
- Index `(OwnerUserId, ChatTemplateId, UpdatedUtc DESC)`.
- Check `IdentifierType IN (1,2)`.
- Check `UsageMode IN (1,2)`.
- Check `OpenLimit IS NULL OR OpenLimit > 0`.
- Check `OpenCount >= 0`.

## LinkGenerationRule

Existing settings table from FB-002/FB-004 reused for random identifiers.

| Field | Type | Rules |
|-------|------|-------|
| RuleKey | nvarchar(100) | Use a dedicated active rule for chat link identifiers |
| SlugLength | int | Interpreted as identifier length for FB-006 |
| AllowedCharacters | nvarchar(256) | URL-safe allowed characters |
| MaxUniquenessAttempts | int | Upper bound for collision retry |
| IsActive | bit | Active rule used at runtime |

## API Contracts

### LinkResolutionRequest

| Field | Type | Rules |
|-------|------|-------|
| ServerBaseUrl | string | Required; normalized to match `ChatLinkServer.BaseUrl` |
| Identifier | string | Required; normalized for lookup |

### LinkResolutionResponse

| Field | Type | Rules |
|-------|------|-------|
| Status | string | `ready`, `passwordRequired`, `inactive`, `limitReached`, `notFound`, `error` |
| PublicUrl | string, null | Returned only for known links where safe |
| TemplateTitle | string, null | Optional safe display label for ready/passwordRequired; no prompt or fields |
| PasswordRequired | bool | True only when protected link exists and is otherwise reachable |
| OpenCount | int, null | Optional for owner/debug? Public API should omit unless approved; default omit |

## Enums

- `ChatLinkIdentifierType`: Random=1, Custom=2.
- `ChatLinkUsageMode`: Reusable=1, SingleUse=2.
- `ChatLinkResolutionStatus`: Ready, PasswordRequired, Inactive, LimitReached, NotFound, Error.

## State transitions

```text
Draft/Created -> Active
Active -> Inactive (owner deactivates)
Active -> LimitReached (open count reaches OpenLimit or SingleUse first ready open)
Inactive -> Active (owner reactivates if limit not reached)
```

Rules:

- `SingleUse` is equivalent to reusable with effective limit 1 for public ready-state opens.
- `PasswordRequired`, `Inactive`, `NotFound` and `LimitReached` resolution results do not increment `OpenCount`.
- `Ready` resolution increments `OpenCount` in FB-006 because no chat session exists yet.
- A limit-reached link remains visible in Portal but is unavailable for new public opens.

## Validation

- Server dropdown requires an active `ChatLinkServer`.
- Custom identifier is trimmed, URL-safe, within length bounds and not reserved.
- Random identifier uses active `LinkGenerationRule` and retries collision only up to configured maximum.
- Password is required only when enabling password protection; existing password hash is not displayed.
- Owner can manage only links where `ChatLink.OwnerUserId` matches current Identity user id.
- Public API never returns owner id, system prompt, required fields, password hash/secret or private settings.
