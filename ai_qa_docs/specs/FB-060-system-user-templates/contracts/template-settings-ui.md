# Contract: Template Settings UI for FB-060

## Surface

Existing pages:
- `/Chats/Create`
- `/Chats/Edit/{id:guid}`

Existing tab:
- `Chat Templates -> Template`

No new sidebar/topbar/breadcrumb route is introduced.

## Desktop Layout

1. Header row remains:
   - `Title`: `col-md-8`
   - `Dialog initiator`: `col-md-4`
2. Message row moves above templates/prompt block:
   - `Opening message`: `col-md-6`
   - `Completion message`: `col-md-6`
3. Prompt block:
   - Left column: `System Templates` selector, then `User Templates` list and `Delete User Template`.
   - Middle column: transfer actions between `User Templates` and `System Prompt`.
   - Right column: `System Prompt` Markdown editor.

## Mobile Layout

- All controls stack vertically.
- No horizontal overflow.
- Long names/labels wrap or truncate without overlapping adjacent controls.
- Buttons remain reachable and readable.

## System Templates

- Label: `System Templates`.
- Placeholder: `Select system template` or equivalent.
- Data source: active `dbo.SystemPromptTemplates` global system catalog.
- Selecting a system template must not change editor content until shared confirmation returns OK.
- Cancel/close/Esc/backdrop leaves editor content unchanged.
- Confirm fully replaces editor text with selected system template body.

## User Templates

### List

- Label: `User Templates`.
- Single-select list/listbox.
- Shows active non-deleted templates for the current owner only.
- Empty state is visible and does not block manual prompt editing.
- List refreshes after successful create/delete without page navigation.

### Save

- Button label: `Save`.
- Button icon: left arrow, indicating current `System Prompt` saves into `User Templates`.
- Placement: between `User Templates` and `System Prompt`.
- Opens Bootstrap/Portal modal form.
- Required field: `Template name`.
- Modal actions:
  - Confirm: validates and creates user template.
  - Cancel/close/Esc/backdrop: dismiss without creating template.
- Body sent for creation is the current editor value, including unsaved editor changes.
- Validation errors show in modal or notification stack and preserve current editor text.

### Load

- Button label: `Load`.
- Button icon: right arrow, indicating selected `User Templates` item loads into `System Prompt`.
- Placement: between `User Templates` and `System Prompt`.
- Requires selected user template.
- Fetches selected template body by id for current owner.
- Shows shared confirmation dialog warning that current `System Prompt` will be fully replaced.
- Cancel/close/Esc/backdrop leaves editor content unchanged.
- Confirm fully replaces editor text and leaves chat template unsaved until main Save.

### Delete

- Button label: `Delete User Template`.
- Placement: under `User Templates`, left-aligned with the list.
- Requires selected user template.
- Uses shared Portal confirmation dialog and includes selected template name.
- Confirm performs soft delete and refreshes list.
- Cancel/close/Esc/backdrop leaves item visible.
- Soft delete does not alter current editor text or saved chat templates.

## System Prompt Editor

- Existing Bootstrap-Markdown editor remains.
- Initial mode and toolbar behavior from FB-059/FIX-051/FIX-052/FIX-053 remain.
- Working height: `400px`.
- Markdown preview remains sanitized; unsafe active content is not executed.

## Notifications and Errors

- Success: user template saved/deleted, prompt loaded.
- Warning/error: duplicate name, empty prompt, missing selection, stale/deleted template, catalog unavailable, save/delete failure.
- Use `window.Portal.notify`/TempData stack, not page-width banners.
- Messages must not include full prompt/template body.

## UI Tests

Feature-specific tests in `Portal.UiTests/FB-060-system-user-templates.cs` must verify:
- labels `System Templates` and `User Templates`;
- Opening/Completion row above template/prompt block;
- editor height 400px;
- button labels `Save`, `Load`, `Delete User Template` and transfer layout;
- save modal validation and success;
- list refresh after create;
- load Cancel/Confirm replacement behavior;
- delete Cancel/Confirm soft-delete behavior;
- owner scoping where feasible;
- desktop/mobile no overlap and no horizontal overflow;
- all Playwright launches use `UiBrowserLauncher`.
