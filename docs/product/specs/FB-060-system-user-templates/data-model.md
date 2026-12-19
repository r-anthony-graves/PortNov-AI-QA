# Data Model: FB-060 System Templates and User Templates

## Existing Entity: ChatTemplate

**Source**: `Portal.Models.Chats.ChatTemplate`, SQL table `dbo.ChatTemplates`.

| Field | Type | Rule |
|-------|------|------|
| `Id` | `uniqueidentifier` | Existing PK. |
| `OwnerUserId` | `nvarchar(450)` | Existing owner scope. |
| `SystemPrompt` | `nvarchar(max)` | Existing runtime source of truth. Loading a system/user template copies body text here only when the user later saves chat template. |
| `OpeningMessage` | `nvarchar(max)` nullable | Existing field; remains required when `DialogInitiator = Bot`. |
| `CompletionMessage` | `nvarchar(max)` nullable | Existing field. |

**Rules preserved**:
- No FK from `ChatTemplate` to system or user prompt templates.
- Selected system/user template id is not persisted as runtime dependency.
- Existing owner checks, validation and archive behavior remain.

## Existing Entity: SystemPromptTemplate

**Source**: `Portal.Models.Chats.SystemPromptTemplate`, SQL table `dbo.SystemPromptTemplates`.

**FB-060 rule**:
- UI label becomes `System Templates`.
- Catalog remains global, active-only, read-only for authenticated Portal users in this feature.
- No user CRUD and no owner relationship is added to this table.

## New Entity: UserPromptTemplate

**Purpose**: personal reusable prompt template authored by an authenticated Portal user from the current `System Prompt`.

**SQL table**: `dbo.UserPromptTemplates`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `Id` | `uniqueidentifier` | yes | PK, default `newid()`. |
| `OwnerUserId` | `nvarchar(450)` | yes | FK to `dbo.AspNetUsers(Id)`. |
| `Name` | `nvarchar(160)` | yes | User-facing name, trimmed, unique per owner for active non-deleted rows. |
| `Body` | `nvarchar(max)` | yes | Markdown/system prompt text copied from current editor. |
| `IsActive` | `bit` | yes | Defaults to `1`; inactive rows hidden. |
| `CreatedUtc` | `datetime2(7)` | yes | Default `sysutcdatetime()`. |
| `UpdatedUtc` | `datetime2(7)` | yes | Updated on create/delete. |
| `DeletedUtc` | `datetime2(7)` | no | Set on soft delete. Active list excludes non-null values. |
| `RowVersion` | `rowversion` | yes | Optimistic concurrency token. |

### Relationships

- `UserPromptTemplate.OwnerUserId -> AspNetUsers.Id`.
- No relationship to `ChatTemplates`; templates are account-level, not chat-template-scoped.
- No relationship to `SystemPromptTemplates`; system and user catalogs are separate.

### Constraints and Indexes

- `PK_UserPromptTemplates` on `Id`.
- `CK_UserPromptTemplates_Name_NotBlank`.
- `CK_UserPromptTemplates_Body_NotBlank`.
- `FK_UserPromptTemplates_AspNetUsers_OwnerUserId`.
- `UX_UserPromptTemplates_Active_Owner_Name` on `(OwnerUserId, Name)` where `IsActive = 1 AND DeletedUtc IS NULL`.
- `IX_UserPromptTemplates_Owner_Updated` on `(OwnerUserId, IsActive, DeletedUtc, UpdatedUtc DESC, Name ASC)` or equivalent owner list index.

### Validation Rules

- `Name`: trim required, max 160, unique among current owner's active non-deleted templates.
- `Body`: trim required; whitespace-only current prompt is rejected.
- Create/delete always use current Identity user as owner; posted owner id is ignored/not accepted.
- Full `Body` is never written to logs, TempData or notifications.

### State Transitions

```text
Created/Active -> SoftDeleted
Created/Active -> Inactive
SoftDeleted -> Hidden from UI
Inactive -> Hidden from UI
```

- FB-060 only exposes create and soft delete in UI.
- Soft delete sets `DeletedUtc` and updates `UpdatedUtc`; it does not modify any `ChatTemplate.SystemPrompt`.

## View Models / DTOs

### UserPromptTemplateOptionViewModel

| Field | Type | Purpose |
|-------|------|---------|
| `Id` | `Guid` | Selected option key. |
| `Name` | `string` | User-facing list label. |
| `UpdatedUtc` | `DateTime` | Stable ordering/detail text if shown. |

The list payload should avoid including `Body` unless needed for a load response.

### UserPromptTemplateDetailViewModel

| Field | Type | Purpose |
|-------|------|---------|
| `Id` | `Guid` | Template key. |
| `Name` | `string` | Label used in confirmation/error messages. |
| `Body` | `string` | Markdown prompt body returned only for the current owner. |

### SaveUserPromptTemplateRequest

| Field | Type | Validation |
|-------|------|------------|
| `Name` | `string` | Required, trimmed, max 160, unique per owner active non-deleted. |
| `Body` | `string` | Required after trim; taken from current editor value. |

### UserPromptTemplateOperationResult

| Field | Type | Purpose |
|-------|------|---------|
| `Succeeded` | `bool` | Operation status. |
| `Message` | `string` | Safe user message. |
| `FailureReason` | `string?` | Safe reason code for diagnostics. |
| `TemplateId` | `Guid?` | Created/deleted/loaded template id where applicable. |
| `Templates` | `IReadOnlyList<UserPromptTemplateOptionViewModel>` | Updated list after create/delete. |

## Service: UserPromptTemplateService

**Responsibilities**:
- Build owner-scoped active non-deleted list for Create/Edit.
- Validate and create user prompt template from current editor body.
- Fetch selected template body by id with owner check for load.
- Soft-delete selected template by id with owner check.
- Return safe operation messages and reason codes.
- Log safe metadata only: user id, template id, name, reason/counts.

**Non-responsibilities**:
- No AI runtime prompt construction.
- No system catalog management.
- No import/export or version history.
- No cross-user sharing.
