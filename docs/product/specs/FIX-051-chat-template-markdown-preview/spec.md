# Fix specification: Chat Template Markdown preview

**Feature Branch**: `FIX-051-chat-template-markdown-preview`  
**Created.**: 2026-06-29  
**Status**: Draft  
**Input description**: "Replace the Chat Template System Prompt preview parser with markdown-it plus DOMPurify so fenced code blocks and single-line breaks render as expected."

## Purpose and boundaries

- **Purpose of the user script**: Portal owner edits `System Prompt` in Chat Templates and sees the usual view modeMarkdown preview: triple backticks create multi-line code block, single line transfer is displayed as a portThe unsafe content remains defused.
- Outside the region**: new editor, new frontend build pipeline, npm restore/build step, server-side Markdownrendering, changing stored `ChatTemplate.SystemPrompt`, changing prompt template catalog schema, changing toolbar restrictions fromFB-059.
- **User roles affected**: Authorized owner of the Portal account.
- **BRD compliance**: `docs/Product.Name-BRD.md`, set up AI chat and prompt authoring for the business owner.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-059: Markdown editor and prompt templates for Chat Templates'.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, `FIX-051`.
- **Git workflow**: dedicated branch `FIX-051-chat-template-markdown-preview` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory with `fix(FIX-051): chat template markdown preview` message.
- **MVP/US market/out-of-scope check**: The patch supports an already completed MVP prompt editing flow; the US-facing Portal must provide predictable Markdown authoring UX.

## Current defect

- **Observable behavior**: in the FB-059 editor preview, the current `markdown.js` treats backticks as inline code.Multiline fenced code fragment is displayed with or without a `<pre><code>` block; single newline in normalThe text collapses in View.
- **Expected behavior**: fenced code blocks with triple backticks render as `<pre><code>` and save line transfersSingle newline in normal prompt text is displayed as line break in View; unsafe scripts, event handlers, unsafeLinks, images and active embeds are not executed and do not remain active.
- **Reproducibility**: always on `Chat Templates -> Template -> Template settings -> System Prompt` if you enter fenced code block or two-line prompt without blank paragraph.
- **Influence on the user/business**: prompt authoring becomes unexpected: examples of JSON/code and transfer steps are difficult to check in View mode, which increases the risk of maintaining a poorly readable system prompt.
- **Probable area of failure**: `Portal/wwwroot/lib/bootstrap-markdown/markdown.js` is old Gruber-style parser; `Portal/wwwroot/js/chat-template-editor.js` currently delegates preview to it before custom sanitization.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-051-chat-template-markdown-preview.cs`, filter `FullyQualifiedName~FIX_051_chat_template_markdown_preview`, expected pre-fix failure on missing `<pre><code>` fenced block and missing `<br>` for soft line break.

## UI, navigation and coordination

- **Pages affected**: `Portal/Views/Chats/Create.cshtml`, `Portal/Views/Chats/Edit.cshtml` through shared editor scripts.
- **Shapes affected**: Chat Template `Template settings` form, `System Prompt` Markdown editor only.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Owner selected option 1, `markdown-it` + DOMPurify as local browser assets.
- **Selected and agreed decision**: keep Bootstrap-Markdown editor UI from `UILib/form_markdown.html`; replace preview conversion/sanitization internals with local `markdown-it` browser build and DOMPurify, no CDN at runtime.
- **UILib reference examples**: `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/notifications.html`.
- **Component style**: existing `_Layout`, Chat editor partials, Bootstrap/INSPINIA, Font Awesome toolbar, `View/Edit` button, 300px editor height retained.
- **Portal UI Conventions**: no new confirmation/navigation pattern; recoverable parser-load failure uses `window.Portal.notify`.

## User scenarios and verification

### User Story 1 - Predictable Markdown preview (Priority: P1)

The owner enters prompt text with line breaks and fenced code, switches to View, and sees readable formatted preview.

**Why is this a priority?**: Direct owner-reported defect in the newly shipped FB-059 editor.

**Independent verification**: UI test opens Chat Template editor, fills `System Prompt`, switches to View and asserts `<br>`, `<pre><code>` and preserved code newlines.

**Acceptance scenarios**:

1. **Dano.** System Prompt editor: When you type two plain lines separated by one newline and switches to View, preview contains visible line break between the lines.
2. **Dano.** Open System Prompt editor, ** when ** user enters fenced code block with triple backticks andmultiple code lines, preview renders one `<pre><code>` block and preserves code line breaks.

### User history 2 - Sanitized preview remains safe (Priority: P1)

The owner is viewing the Markdown preview, and unsafe HTML does not run despite changing parser.

**Why is this a priority?**: parser replacement must not regress FB-059 XSS protections.

**Independent verification**: UI test fills unsafe Markdown/HTML payload and asserts scripts, event handlers, images, iframes and unsafe links are absent/inactive in preview.

**Acceptance scenarios**:

1. **Dano.** unsafe Markdown payload with script, event handler, image, iframe and `javascript:` link, ** when** userpreview does not execute content and does not expose active unsafe nodes/links.

### Border cases

- If `markdown-it` fails to load, preview must fall back to safe escaped text and show a warning without blocking editing/saving.
- DOMPurify must be used when available; existing defensive sanitizer remains as fallback.
- Links/images/code/quote insertion toolbar buttons remain absent/unusable.
- Markdown source text is saved unchanged; only preview HTML changes.

## Requirements

### Functional requirements

- **FR-001**: System Prompt preview MUST use local browser static assets for `markdown-it` and DOMPurify, without adding npm, Node runtime or a frontend build pipeline.
- **FR-002**: Preview MUST render fenced code blocks with triple backticks as `<pre><code>` and preserve code line breaks.
- **FR-003**: Preview MUST render soft line breaks as visible `<br>` line breaks.
- **FR-004**: Preview MUST continue to remove/neutralize scripts, event handlers, unsafe URI attributes, images and active embeds.
- **FR-005**: Preview parser replacement MUST NOT change POST/save behavior or require selected prompt template persistence.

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
- **SQL security bindings**: not applicable; FIX-051 does not owe stage/include `Database/Security/*` or SQL users/logins/role memberships.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: No need.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: client-side parser fallback may use existing notification only, without prompt body.
- **Runtime service debug panel**: not used.
- **User errors**: if parser/sanitizer assets are unavailable, show recoverable Portal warning and keep editing/saving available.
- **Developer/operational errors**: UI tests cover renderer asset load and sanitized preview behavior.

## Criteria for success

- **SC-001**: Pre-fix UI test fails on current parser behavior; post-fix same test passes.
- **SC-002**: Existing FB-059 UI tests continue passing.
- **SC-003**: `dotnet build Portal/Portal.csproj --no-restore` passes; no Database/env changes are staged for FIX-051.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: no backend logic change; run focused `Portal.Tests` filter if build/test impact appears, otherwise document not applicable.
- **UI checks**: `Portal.UiTests/FIX-051-chat-template-markdown-preview.cs`; adjacent `Portal.UiTests/FB-059-chat-template-markdown-presets.cs`.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_051_chat_template_markdown_preview` before production fix.
- **Post-fix UI Verification for Bugfix**: rerun same filter and adjacent FB-059 filter after production fix.
- **Git branch/commit for bugfix**: commit only FIX-051 files on `FIX-051-chat-template-markdown-preview`.
- **Launching UI tests**: follow `AGENTS.md` readiness flow for `http://localhost:64921/Chats`; use `UiBrowserLauncher`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema changes; verify no Database files staged for FIX-051.

## Assumptions

- Browser static builds of `markdown-it` and DOMPurify can be vendored under `Portal/wwwroot/lib` with no runtime network dependency.
- Prompt authors prefer chat-style soft line breaks in preview for System Prompt editing.
