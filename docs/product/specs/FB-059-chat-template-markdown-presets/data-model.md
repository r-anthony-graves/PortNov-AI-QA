# Data Model: Markdown editor and prompt templates for Chat Templates

## Existing Entity: ChatTemplate

**Source**: `Portal.Models.Chats.ChatTemplate`, SQL table `dbo.ChatTemplates`.

**Fields used by FB-059**:

| Field | Type | Notes |
|-------|------|-------|
| `Title` | `nvarchar(160)` | Existing editable field; displayed in first row `col-8`. |
| `SystemPrompt` | `nvarchar(max)` | Existing source of truth for runtime AI prompt; edited through Markdown editor but saved as text. |
| `DialogInitiator` | `tinyint` | Existing enum selector; displayed in first row `col-4`. |
| `OpeningMessage` | `nvarchar(max)` nullable | Existing field; required when `DialogInitiator = Bot`; displayed as `col-6`. |
| `CompletionMessage` | `nvarchar(max)` nullable | Existing field; displayed as `col-6`. |

**Rules preserved**:
- Owner-scoped access through existing `OwnerUserId` checks.
- `SystemPrompt` is required and trimmed by existing validation.
- `OpeningMessage` remains required when bot starts the dialog.
- Runtime uses the saved `SystemPrompt`; selected preset id is not a runtime dependency.
- Applying a preset replaces only the editor text in the current browser state until user saves the chat template.

## New Entity: SystemPromptTemplate

**Purpose**: global read-only business catalog of Markdown prompt presets shown in `Chat Templates -> Template -> Template settings`.

**SQL table**: `dbo.SystemPromptTemplates`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `Id` | `uniqueidentifier` | yes | PK, default `newid()`. |
| `Domain` | `nvarchar(80)` | yes | Business area/category, e.g. `Leasing`. |
| `Description` | `nvarchar(200)` | yes | Short scenario label, e.g. `Schedule viewing`. |
| `Body` | `nvarchar(max)` | yes | Markdown prompt body copied into `ChatTemplate.SystemPrompt` on confirmed selection. |
| `IsActive` | `bit` | yes | Only active rows appear in dropdown; default `1`. |
| `DisplayOrder` | `int` | yes | Stable catalog ordering; default `1000`. |
| `CreatedUtc` | `datetime2(7)` | yes | Default `sysutcdatetime()`. |
| `UpdatedUtc` | `datetime2(7)` | yes | Updated by seed/catalog maintenance. |
| `RowVersion` | `rowversion` | yes | Optimistic concurrency for future catalog maintenance. |

**Relationships**:
- No FK to `AspNetUsers` or `ChatTemplates` in FB-059.
- No owner/user relationship; catalog is global read-only for authenticated Portal users.
- No selected preset relationship from `ChatTemplate`.

**Constraints and indexes**:
- `PK_SystemPromptTemplates` on `Id`.
- `CK_SystemPromptTemplates_Domain_NotBlank`.
- `CK_SystemPromptTemplates_Description_NotBlank`.
- `CK_SystemPromptTemplates_Body_NotBlank`.
- `IX_SystemPromptTemplates_Active_DisplayOrder` on `(IsActive, DisplayOrder, Domain, Description)`.
- Optional unique filtered index `UX_SystemPromptTemplates_Active_Domain_Description` on `(Domain, Description)` where `IsActive = 1` to avoid duplicate active labels.

**Validation rules**:
- `Domain`: trim required, max 80.
- `Description`: trim required, max 200.
- `Body`: trim required, max length not hard-limited beyond SQL `nvarchar(max)` and existing request/form limits.
- Active dropdown label: `Domain - Description`.
- Inactive rows are not shown or applicable.

**Lifecycle**:
- `Seeded/Active`: row is visible in dropdown.
- `Inactive`: row remains in DB for audit/history but is hidden from dropdown and cannot be applied from stale UI.
- `Updated`: seed/maintenance updates body/metadata; existing chat templates are not rewritten.

## View Model: SystemPromptTemplateOptionViewModel

| Field | Type | Purpose |
|-------|------|---------|
| `Id` | `Guid` | Stable option key. |
| `Domain` | `string` | Display category. |
| `Description` | `string` | Display scenario. |
| `Label` | `string` | User-facing `Domain - Description`. |
| `Body` | `string` | Markdown body to apply after confirmation. |

**Rendering rules**:
- Options are ordered by `DisplayOrder`, then `Domain`, then `Description`.
- Body is emitted as encoded JSON or equivalent safe payload, not as raw executable markup.
- Empty catalog renders a disabled/empty selector state and does not block manual editing.

## View Model: ChatTemplateEditorViewModel additions

| Field | Type | Purpose |
|-------|------|---------|
| `PromptTemplateOptions` | `IReadOnlyList<SystemPromptTemplateOptionViewModel>` | Active global presets available on Create/Edit. |
| `PromptTemplateCatalogLoadFailed` | `bool` | Lets UI show recoverable warning/notification without blocking edit. |

**Hydration rules**:
- `Create` GET and invalid POST rehydrate prompt template options.
- `Edit` GET and invalid POST rehydrate prompt template options.
- Catalog read failure logs safe metadata and leaves options empty; template save validation remains focused on chat template fields.

## Service: SystemPromptTemplateCatalogService

**Responsibilities**:
- Query active catalog rows with `AsNoTracking`.
- Apply deterministic ordering.
- Return option view models with body for client-side replacement.
- Log load failures with counts/reason codes, never full Markdown body.

**Non-responsibilities**:
- No create/edit/delete UI in FB-059.
- No per-user filtering.
- No runtime prompt construction.
- No selected preset persistence on `ChatTemplate`.

## Client-side Editor State

**States**:
- `View`: default on page load; Markdown preview shown.
- `Edit`: textarea/editor is active.
- `PendingReplacementConfirmation`: user selected a preset and shared confirmation dialog is open.
- `ReplacedUnsaved`: confirmed preset body has replaced editor text, but template is not saved yet.
- `Saved`: normal POST saves current `SystemPrompt`.

**Transitions**:
- `View -> Edit`: user clicks `View/Edit`.
- `Edit -> View`: user clicks `View/Edit`.
- `View/Edit -> PendingReplacementConfirmation`: user chooses a prompt template option.
- `PendingReplacementConfirmation -> View/Edit`: Cancel/close/Esc/backdrop leaves text unchanged.
- `PendingReplacementConfirmation -> ReplacedUnsaved`: OK replaces current editor text with selected body and updates plugin/textarea state.
- `ReplacedUnsaved -> Saved`: user submits form and server validation succeeds.
- `ReplacedUnsaved -> Edit/View`: validation failure re-renders current posted text and rehydrates catalog options.

## Data Migration / Backfill

- Existing `ChatTemplates` rows are not changed.
- Existing saved `SystemPrompt` text is not overwritten.
- New table is additive.
- Initial seed data may include `Domain = Leasing`, `Description = Schedule viewing`.
- `.md` files may be used as source material during development, but runtime reads from MS SQL only.
