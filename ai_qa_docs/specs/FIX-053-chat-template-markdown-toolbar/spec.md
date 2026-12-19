# Feature: Chat Template Markdown Toolbar

**Feature Branch**: `FIX-053-chat-template-markdown-toolbar`
**Created.**: 2026-06-29
**Status**: Draft
**Input description**: "Add Code button back to the System Prompt Markdown editor toolbar and align formatting buttons left with View/Edit right."

## Purpose and boundaries

- **Purpose of the user script**: The owner of Portal edits `System Prompt` and can insert inline/fenced code through the toolbar button `Code`, with the main formatting buttons remaining on the left, and `View/Edit` is located on the right.
- **Outside the region**: new editor, change Markdown parser/highlight/sanitizer, links/images/quote toolbar actions, change saved `ChatTemplate.SystemPrompt`, backend/runtime prompt contract, Database schema, frontend build pipeline.
- **User roles affected**: Authorized owner of the Portal account.
- **BRD compliance**: `docs/Product.Name-BRD.md`, setting up AI chat and prompt authoring.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-059: Markdown editor and prompt templates for Chat Templates'.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, `FIX-053`, source of report - owner follow-up after ZZXPH2ZZ/ZZXPH3ZZ.
- **Git workflow**: dedicated branch `FIX-053-chat-template-markdown-toolbar` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory with `fix(FIX-053): chat template markdown toolbar` message.
- **MVP/US market/out-of-scope check**: MVP prompt authoring UX for JSON/code examples.

## Current defect

- **Observable behavior**: toolbar hides the standard `Code` button; `View/Edit` is in the general left group along with formatting buttons.
- **Expected behaviour**: `Code` visible/enabled in edit mode and inserts Markdown backticks; `View/Edit` is visually right-aligned, while other formatting buttons remain left-aligned.
- **Reproducibility**: Always on `Chat Templates -> Template -> Template settings -> System Prompt`.
- **Influence on the user/business**: prompt authors manually type code fences/backticks and toolbar scanning is less clear because mode toggle is mixed with formatting actions.
- **Probable area of failure**: `Portal/wwwroot/js/chat-template-editor.js` blocks `cmdCode` and `Ctrl+K`; `Portal/wwwroot/css/style.css` does not separate preview toolbar group.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-053-chat-template-markdown-toolbar.cs`, filter `FullyQualifiedName~FIX_053_chat_template_markdown_toolbar`, expected failure on missing code button and View/Edit not right-aligned.

## UI, navigation and coordination

- **Pages affected**: `Portal/Views/Chats/Create.cshtml`, `Portal/Views/Chats/Edit.cshtml` through shared editor script/style.
- **Shapes affected**: Chat Template `Template settings` form, `System Prompt` Markdown editor only.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: owner explicitly requested `Code` button and toolbar left/right alignment.
- **Selected and agreed decision**: allow existing Bootstrap-Markdown `cmdCode` button/shortcut, keep `cmdUrl`, `cmdImage` and `cmdQuote` blocked, add a class to the preview button group and right-align it with CSS.
- **UILib reference examples**: `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/notifications.html`.
- **Component style**: existing Bootstrap-Markdown toolbar, Font Awesome `fa-code`, Bootstrap btn-group and Portal scoped CSS under `.system-prompt-editor-root`.
- **Portal UI Conventions**: no new navigation, confirmation or notification pattern.

## User scenarios and verification

### User history 1 - Code toolbar action (Priority: P1)

The owner clicks `Code` in System Prompt editor and the editor inserts Markdown code markup without needing manual backticks.

**Why is this a priority?**: owner explicitly requested the missing button for prompt code/JSON authoring.

**Independent verification**: UI test opens Chat Template editor, switches to Edit mode, asserts `cmdCode` is visible/enabled and clicking it inserts backtick markup.

**Acceptance scenarios**:

1. **Dano.** System Prompt editor in Edit mode, ** when ** the user clicks `Code`, ** then ** textarea receives Markdown code markup.
2. **Dano.** System Prompt editor, ** when** the user watches the toolbar, **then** links/images/quote buttons remain unavailable.

### User history 2 - Split toolbar layout (Priority: P1)

The owner sees formatting actions on the left and mode toggle `View/Edit` on the right.

**Why is this a priority?**: separates content-formatting commands from the mode toggle and makes toolbar easier to scan.

**Independent verification**: UI test compares toolbar/button bounding boxes and asserts `View/Edit` is right-aligned while formatting buttons remain left of it.

**Acceptance scenarios**:

1. **Dano.** System Prompt editor toolbar, ** when** page renders, ** then** `View/Edit` is at the right side of the toolbar.

### Border cases

- Code button must stay available after switching View/Edit back to Edit.
- `Ctrl+K` must not be blocked by the editor restriction handler.
- Links/images/quote commands remain hidden and shortcuts remain blocked.
- Toolbar layout must not overlap on normal desktop width.

## Requirements

### Functional requirements

- **FR-001**: Toolbar MUST show and enable Bootstrap-Markdown `cmdCode`.
- **FR-002**: `cmdCode` MUST insert standard Bootstrap-Markdown code markup into the textarea.
- **FR-003**: `cmdUrl`, `cmdImage` and `cmdQuote` MUST remain hidden/disabled.
- **FR-004**: `Ctrl+K` MUST no longer be blocked by the custom shortcut blocker; blocked link/image/quote shortcuts remain blocked.
- **FR-005**: `View/Edit` MUST be visually right-aligned in the System Prompt toolbar.
- **FR-006**: Markdown preview, highlight.js, sanitizer, default View mode and save behavior MUST remain unchanged.

### Authorization and security

- **AUTH-001**: Existing Chat Templates owner authorization remains unchanged.
- **AUTH-002**: Existing POST/CSRF behavior remains unchanged.
- **AUTH-003**: No Identity APIs are changed.

### Data and models

- **Substances**: existing `ChatTemplate` and `SystemPromptTemplate`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL via EF Core.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: not applicable; FIX-053 does not owe stage/include `Database/Security/*` or SQL users/logins/role memberships.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: No need.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: server logging does not change; no prompt body is logged.
- **Runtime service debug panel**: not used.
- **User errors**: It doesn't apply.
- **Developer/operational errors**: UI tests cover toolbar visibility, code insertion and alignment.

## Criteria for success

- **SC-001**: Pre-fix UI test fails on current missing code/right-alignment behavior; post-fix same test passes.
- **SC-002**: Existing FIX-051, FIX-052 and FB-059 UI regressions continue passing.
- **SC-003**: `dotnet build Portal/Portal.csproj --no-restore` passes; no Database/env changes are staged for FIX-053.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: no backend logic change.
- **UI checks**: `Portal.UiTests/FIX-053-chat-template-markdown-toolbar.cs`; adjacent FIX-051, FIX-052 and FB-059 UI regressions.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_053_chat_template_markdown_toolbar` before production fix.
- **Post-fix UI Verification for Bugfix**: rerun same filter and adjacent filters after production fix.
- **Git branch/commit for bugfix**: commit only FIX-053 files on `FIX-053-chat-template-markdown-toolbar`.
- **Launching UI tests**: follow `AGENTS.md` readiness flow for `http://localhost:64921/Chats`; use `UiBrowserLauncher`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema changes; verify no Database files staged for FIX-053.

## Assumptions

- Owner's current request supersedes the earlier FB-059 toolbar restriction for code, but not for links/images/quote.
