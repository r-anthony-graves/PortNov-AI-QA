# Feature: Chat Template Markdown highlight

**Feature Branch**: `FIX-052-chat-template-markdown-highlight`
**Created.**: 2026-06-29
**Status**: Draft
**Input description**: "Add highlight.js syntax highlighting for JSON fenced code blocks in Chat Template System Prompt View mode and add 5px inner spacing so editor text does not touch borders."

## Purpose and boundaries

- **Purpose of the user script**: The owner of Portal edits `System Prompt` in Chat Templates, watches View mode and sees the readable JSON/code block with syntax highlighting, and the text of editor/preview does not stick to the boundaries of the 300px editor area.
- Outside the region**: new Markdown editor, new frontend build pipeline, npm/node runtime integration, CDN runtimedependency, server-side Markdown rendering, change saved `ChatTemplate.SystemPrompt`, change prompt template catalog schema,Change of toolbar restrictions from ZZXPH1ZZ/ZZXPH2ZZ.
- **User roles affected**: Authorized owner of the Portal account.
- **BRD compliance**: `docs/Product.Name-BRD.md`, set up AI chat and prompt authoring for the business owner.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-059: Markdown editor and prompt templates for Chat Templates'.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, `FIX-052`, source of the report - owner follow-up after FIX-051.
- **Git workflow**: dedicated branch `FIX-052-chat-template-markdown-highlight` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory with `fix(FIX-052): chat template markdown highlight` message.
- **MVP/US market/out-of-scope check**: The fix improves the MVP prompt editing flow already completed; the US-facing Portal must give readable Markdown authoring UX for prompt examples.

## Current defect

- **Observable behavior**: fenced JSON in `System Prompt` View mode after FIX-051 appears multi-line, but as plain code without syntax highlighting; editor/preview text begins close to the border.
- **Expected behaviour**: fenced JSON/code blocks use local browser `highlight.js` classes/styles in preview; editor textarea and preview content have 5px inner spacing so text is visually separated from borders.
- **Reproducibility**: always on `Chat Templates -> Template -> Template settings -> System Prompt` if you enter fenced code block with `json` language and switch to View.
- **Influence on the user/business**: prompt examples with JSON are harder to scan, and cramped text makes prompt drafting feel unfinished.
- **Probable area of failure**: `Portal/wwwroot/js/chat-template-editor.js` markdown-it renderer currently has no `highlight` callback; `Portal/wwwroot/css/style.css` System Prompt editor block has no inner padding for textarea/preview.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-052-chat-template-markdown-highlight.cs`, filter `FullyQualifiedName~FIX_052_chat_template_markdown_highlight`, expected pre-fix failure on missing `window.hljs`/`hljs-*` token spans and missing 5px padding.

## UI, navigation and coordination

- **Pages affected**: `Portal/Views/Chats/Create.cshtml`, `Portal/Views/Chats/Edit.cshtml`, shared editor scripts/styles.
- **Shapes affected**: Chat Template `Template settings` form, `System Prompt` Markdown editor only.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: owner explicitly requested `highlight.js` and 5px spacing.
- **Selected and agreed decision**: keep Bootstrap-Markdown editor shell and markdown-it renderer from FIX-051; vendor local `highlight.js` browser asset and CSS theme under `Portal/wwwroot/lib`, load it on Chat Template editor pages, add a renderer `highlight` callback and 5px padding in existing editor CSS.
- **UILib reference examples**: `UILib/form_markdown.html`, `UILib/form_basic.html`, `UILib/notifications.html`.
- **Component style**: existing `_Layout`, Chat editor partials, Bootstrap/INSPINIA, Font Awesome toolbar, `View/Edit` button, 300px editor height retained.
- **Portal UI Conventions**: no new confirmation/navigation pattern; existing notification/fallback pattern remains.

## User scenarios and verification

### User Story 1 - Highlighted JSON preview (Priority: P1)

The owner enters fenced JSON block in System Prompt, switches to View, and sees syntax-highlighted JSON instead of plain monochrome code.

**Why is this a priority?**: This is a direct follow-up to the owner-reported Markdown preview issue.

**Independent verification**: UI test opens Chat Template editor, fills `System Prompt` with fenced `json`, switches to View and asserts `highlight.js` is loaded and `hljs-*` token spans are rendered inside `pre code.language-json`.

**Acceptance scenarios**:

1. **Dano.** Open System Prompt editor, ** when** the user enters fenced JSON block and switches to View, ** then** preview contains visible `pre code.language-json` with highlight token spans.
2. **Dano.** Markdown source with multiple JSON lines, ** when** preview is shown, ** then** line breaks remain preserved and code is not collapsed to one visual line.

### User Story 2 - Comfortable editor spacing (Priority: P2)

System Prompt and sees a small inner spacing between text and editor borders.

**Why is this a priority?**: This is a low-risk polish that removes the cramped text issue reported with the same editor.

**Independent verification**: UI test checks computed padding for System Prompt textarea and preview content is `5px`.

**Acceptance scenarios**:

1. **Dano.** Edit mode, ** when ** textarea is visible, ** then ** its text has 5px inner spacing from the border.
2. **Dano.** preview content has 5px internal spacing from the border while total editor height remains 300px.

### Border cases

- If `highlight.js` fails to load, Markdown preview remains safe/readable without executing unsafe content.
- Unknown language labels must fall back to escaped code without throwing.
- Existing sanitizer must preserve safe `hljs-*` CSS classes but continue removing scripts, images, iframes, event attributes and unsafe URLs.
- Padding must not change saved Markdown source or editor height contract.

## Requirements

### Functional requirements

- **FR-001**: System Prompt preview MUST load a local browser `highlight.js` asset and CSS theme with no runtime CDN dependency and no npm/frontend build pipeline.
- **FR-002**: Markdown-it renderer MUST apply `highlight.js` to fenced code blocks when the declared language is supported, including `json`.
- **FR-003**: Renderer MUST safely escape code if `highlight.js` is unavailable, the language is unknown or highlighting throws.
- **FR-004**: System Prompt textarea and preview MUST have 5px inner spacing while retaining the 300px editor height.
- **FR-005**: Preview sanitizer MUST keep safe highlight token classes and continue neutralizing unsafe HTML/attributes from FIX-051.
- **FR-006**: Save/POST behavior, template selector replacement, default View mode and toolbar restrictions MUST remain unchanged.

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
- **SQL security bindings**: not applicable; FIX-052 does not owe stage/include `Database/Security/*` or SQL users/logins/role memberships.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: No need.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: server logging does not change; no prompt body is logged.
- **Runtime service debug panel**: not used.
- **User errors**: if highlighting asset is unavailable, preview remains escaped/readable; existing parser-load warning behavior remains.
- **Developer/operational errors**: UI tests cover asset load, token classes, padding and existing code-line preservation.

## Criteria for success

- **SC-001**: Pre-fix UI test fails on current missing highlighting/padding; post-fix same test passes.
- **SC-002**: Existing FIX-051 and FB-059 UI regressions continue passing.
- **SC-003**: `dotnet build Portal/Portal.csproj --no-restore` passes; no Database/env changes are staged for FIX-052.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: no backend logic change; `Portal.Tests` not applicable unless build/test impact appears.
- **UI checks**: `Portal.UiTests/FIX-052-chat-template-markdown-highlight.cs`; adjacent `Portal.UiTests/FIX-051-chat-template-markdown-preview.cs` and `Portal.UiTests/FB-059-chat-template-markdown-presets.cs`.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_052_chat_template_markdown_highlight` before production fix.
- **Post-fix UI Verification for Bugfix**: rerun same filter and adjacent FIX-051/FB-059 filters after production fix.
- **Git branch/commit for bugfix**: commit only FIX-052 files on `FIX-052-chat-template-markdown-highlight`.
- **Launching UI tests**: follow `AGENTS.md` readiness flow for `http://localhost:64921/Chats`; use `UiBrowserLauncher`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema changes; verify no Database files staged for FIX-052.

## Assumptions

- Browser `highlight.js` common build includes JSON grammar.
- Prompt authors expect language-tagged fenced code blocks such as ```json for highlighted examples.
