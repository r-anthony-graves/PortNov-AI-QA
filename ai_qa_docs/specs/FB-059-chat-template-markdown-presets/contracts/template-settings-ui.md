# Contract: Chat Template Settings UI

## Surface

Existing pages:
- `/Chats/Create`
- `/Chats/Edit/{id:guid}`

Existing tab:
- `Chat Templates -> Template`

No new sidebar/topbar/breadcrumb route is introduced.

## Layout Contract

Desktop:
- First row:
  - `Title`: `col-md-8`
  - `Dialog initiator`: `col-md-4`
- `System Prompt` row:
  - Prompt template selector on the left, planned as `col-md-3`
  - Markdown editor on the right, planned as `col-md-9`
- Message row:
  - `Opening message`: `col-md-6`
  - `Completion message`: `col-md-6`

Mobile/narrow viewport:
- All fields stack vertically.
- No horizontal overflow.
- Long prompt template labels do not overlap adjacent controls.

## Markdown Editor Contract

Reference:
- `UILib/form_markdown.html`

Initialization:
- Uses local Bootstrap-Markdown assets under `Portal/wwwroot/lib/bootstrap-markdown`.
- Applies to `SystemPrompt` textarea only.
- Height: `300px`.
- Initial state: View/preview mode.
- Toggle label/title: `View/Edit`.
- Font Awesome icon library where the plugin needs icons.

Disabled/hidden commands:
- `cmdUrl`
- `cmdImage`
- `cmdCode`
- `cmdQuote`

Behavior:
- Removed command buttons are not visible.
- Removed command keyboard shortcuts do not insert those snippets.
- User can still type free text manually.
- Current textarea value is the value posted by the existing template save form.

Preview safety:
- View mode must not execute scripts, event handlers, unsafe links or active embeds.
- Preview safety failures are logged without prompt body.

## Prompt Preset Replacement Contract

Trigger:
- User changes/selects a prompt template option.

Before replacement:
- No editor text changes immediately.
- UI calls `window.Portal.confirm`.
- Message clearly says current `System Prompt` will be fully replaced.

Cancel semantics:
- Cancel, close button, Esc or backdrop dismiss leaves editor text unchanged.
- Selector may return to placeholder/current state without data loss.

Confirm semantics:
- Current editor text is fully replaced by selected preset `Body`.
- Editor plugin state and underlying textarea value are both updated.
- Form remains unsaved until user clicks `Save`.
- User can freely edit the inserted body before save.

Stale/inactive option:
- If implementation performs stale validation and selected preset is no longer active, replacement is skipped and user sees recoverable error.
- If catalog is preloaded and stale validation is deferred to next page load, the final saved prompt still remains plain text and no selected preset id is saved.

## Save Contract

POST actions remain existing:
- `POST /Chats/Create`
- `POST /Chats/Edit/{id:guid}`

Rules:
- Save posts `Title`, `DialogInitiator`, `SystemPrompt`, `OpeningMessage`, `CompletionMessage`.
- Existing antiforgery token and owner checks stay in place.
- Existing validation remains:
  - `Title` required.
  - `SystemPrompt` required.
  - `OpeningMessage` required when bot initiates dialog.
- Selected preset id is not posted as required runtime state.

## UI Test Contract

Feature-specific tests in `Portal.UiTests/FB-059-chat-template-markdown-presets.cs` must verify:
- first-row `Title`/`Dialog initiator` layout on desktop;
- `Opening message`/`Completion message` same row on desktop;
- mobile stack without horizontal overflow;
- default View mode and `View/Edit` label;
- 300px editor height;
- link/image/code/quote commands absent and unusable via keyboard shortcuts;
- prompt template dropdown shows `Leasing - Schedule viewing` or seeded equivalent;
- Cancel leaves existing prompt unchanged;
- Confirm fully replaces prompt;
- manual edit after replacement is persisted after Save;
- validation failure preserves current prompt text.

All tests must launch browser through `Portal.UiTests/UiBrowserLauncher.cs`.
