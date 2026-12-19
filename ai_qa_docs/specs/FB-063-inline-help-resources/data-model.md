# FB-063 inline helps localized resources

## Review

Inline help no longer has a permanent business entity. Source: `.resx` resource entries in`Portal/Resources`, and runtime model is only needed to link a specific label/control to canonical help key and popover placement.

## Removable persistent entity: `InlineHelpItem`

**Status**: remove.

**Current responsibility**: DB-backed catalog row for help key, page/section/element keys, label, text, placement, active flag, display order, timestamps and row version.

**Removal rationale**: runtime editing, enable/disable, ordering, DB availability and tenant/role customization are out of scope and explicitly not needed. Keeping the entity would leave a second source of truth for localized UI copy.

**Fields removed with no replacement**:

- `Id`
- `PageKey`
- `SectionKey`
- `ElementKey`
- `HelpText`
- `IsActive`
- `DisplayOrder`
- `CreatedUtc`
- `UpdatedUtc`
- `DeletedUtc`
- `RowVersion`

**Fields replaced by UI/resource contract**:

- `HelpKey` remains as canonical UI target key.
- `ElementLabel` remains as button aria-label input.
- `Placement` remains as UI popover placement, default `top`.

## UI-only model: `InlineHelpButtonDefinition`

**Status**: new minimal model or equivalent inline object acceptable.

**Purpose**: pass canonical help key and label metadata from `_Editor.cshtml` to existing `_InlineHelpButton.cshtml` without DB catalog state.

| Field | Type | Required | Rules |
|-------|------|----------|-------|
| `HelpKey` | string | yes | One of the five canonical keys; must not include `.HelpText` suffix. |
| `TextResourceKey` | computed string | yes | Always `{HelpKey}.HelpText`; not stored independently unless implementation needs a readonly property. |
| `ElementLabel` | string | yes | Human label used for `aria-label`; should match visible label text. |
| `Placement` | string | no | Defaults to `top`; allowed values remain `top`, `right`, `bottom`, `left` if validation is implemented. |

**Validation/rendering rules**:

- If `HelpKey` is blank, render no button.
- Resolve `TextResourceKey` through `IStringLocalizer<InlineHelpResources>`.
- If localized value is missing, whitespace, `ResourceNotFound`, or equal to `TextResourceKey`, render no button.
- Render localized value as encoded plain text in `data-content` and `data-inline-help-text`.
- Preserve `data-inline-help-key="{HelpKey}"` for diagnostics and UI tests.

## Resource aggregate: `InlineHelpResources`

**Status**: new default resource file.

**Marker class**: `Portal.InlineHelpResources`.

**Default resource file**: `Portal/Resources/InlineHelpResources.resx`.

**Initial entries**:

| Name | Value |
|------|-------|
| `ChatTemplate.Title.HelpText` | `This title will be shown to the client at the top of chat window.` |
| `ChatTemplate.DialogInitiator.HelpText` | `Choose who starts the conversation. If Bot is selected, an opening message is required.` |
| `ChatTemplate.SystemPrompt.HelpText` | `Instructions that define how the assistant should behave in this chat. Clients do not see this text directly.` |
| `ChatTemplate.SystemTemplates.HelpText` | `Select a shared prompt template to replace the current System Prompt with a prepared version.` |
| `ChatTemplate.UserTemplates.HelpText` | `Saved personal prompt versions for reuse. Select one, then load it into System Prompt when needed.` |

**Future localization shape**:

- Additional culture files may be added using standard `.resx` naming, for example `InlineHelpResources.es.resx`, when broader localization is introduced.
- This feature does not add language switcher UI or culture-selection behavior.

## Links

- `ChatTemplateEditorViewModel` no longer owns `InlineHelpItems`, `InlineHelpCatalogLoadFailed` or `GetInlineHelp`.
- `_Editor.cshtml` declares the five UI-only definitions and renders `_InlineHelpButton.cshtml`.
- `_InlineHelpButton.cshtml` resolves resource text and either renders a button or renders nothing.
- `ChatsController` no longer loads inline help catalog and no longer depends on `IInlineHelpCatalogService`.
- `ApplicationDbContext` no longer exposes `InlineHelpItems`.
- `Database` no longer contains `dbo.InlineHelpItems`.

## State of render-time

No user-managed state transitions remain. Resource-backed help has only render-time states:

| State | Condition | UI result |
|-------|-----------|-----------|
| Available | Resource exists and value has non-whitespace content | Help button renders and opens popover. |
| Missing | Localizer reports `ResourceNotFound` or returns key fallback | Help button does not render. |
| Empty | Resource exists but value is whitespace | Help button does not render. |
| Legacy DB table exists | Target DB still has old table before sync | Portal ignores it. |
| Legacy DB table absent | Target DB already dropped old table | Portal continues rendering from resources. |

## Removable database object

**Object**: `dbo.InlineHelpItems`.

**Removal includes**:

- table
- primary key
- check constraints
- defaults
- rowversion column
- `UX_InlineHelpItems_Active_HelpKey`
- `IX_InlineHelpItems_Active_Page_Element`
- seed script and post-deploy include

**Post-sync invariant**:

```sql
SELECT OBJECT_ID(N'dbo.InlineHelpItems', N'U') AS InlineHelpItemsObjectId;
```

Expected value: `NULL`.
