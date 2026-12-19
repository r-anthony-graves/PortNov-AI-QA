# Research: Markdown editor and prompt templates for Chat Templates

## Decision: Use local Bootstrap-Markdown assets copied from UILib

**Decision**: Copy `UILib/js/plugins/bootstrap-markdown/bootstrap-markdown.js`, `UILib/js/plugins/bootstrap-markdown/markdown.js` and `UILib/css/plugins/bootstrap-markdown/bootstrap-markdown.min.css` into `Portal/wwwroot/lib/bootstrap-markdown/`, then load them only for Chat Template Create/Edit pages.

**Rationale**: The owner explicitly requested the Markdown editor from `UILib -> Home -> Forms -> Markdown`. The current Portal layout has no Bootstrap-Markdown package, but it already supports page-specific styles/scripts. Local static assets preserve the INSPINIA/Bootstrap look and avoid npm/libman/network dependency or a new frontend pipeline.

**Alternatives considered**:
- Use plain textarea with custom preview: rejected because it would not satisfy the requested UILib Markdown editor.
- Add a new Markdown package via package manager: rejected because the project conventions avoid new frontend pipeline/dependencies for this feature.
- Load assets globally in `_Layout`: rejected because only Chat Templates need this editor and global loading increases regression surface.

## Decision: Hide and disable link/image/code/quote commands

**Decision**: Initialize the editor with both `hiddenButtons` and `disabledButtons` for `cmdUrl`, `cmdImage`, `cmdCode`, and `cmdQuote`; feature JS must also prevent removed command hotkeys from inserting these snippets.

**Rationale**: The user asked to remove the ability to add links, images, code and quote from the editor. Hiding toolbar buttons alone may not cover keyboard shortcuts or programmatic button command paths. Disabling the command names and adding UI regression coverage gives a testable contract.

**Alternatives considered**:
- Hide only the toolbar buttons: rejected because it can leave keyboard paths ambiguous.
- Server-side reject all Markdown links/images/code/quotes typed manually: rejected because spec clarifies the feature removes dedicated insert actions, not free text authoring.
- Remove all Markdown formatting controls: rejected because the request is limited to four insert categories.

## Decision: Default View mode with `View/Edit` toggle

**Decision**: Use Bootstrap-Markdown initial preview state for default `View` mode and a local wrapper to set the preview/edit button text/title to `View/Edit`.

**Rationale**: The plugin exposes an initial preview state and a `cmdPreview` command, but the user-facing label must be changed. A small local wrapper keeps vendor files close to UILib and avoids broad modifications to third-party code.

**Alternatives considered**:
- Modify vendor `bootstrap-markdown.js` directly: rejected unless unavoidable; local wrapper is easier to maintain.
- Add a second custom preview button outside the plugin: rejected because it risks confusing editor state and accessibility.
- Leave label as `Preview`: rejected by explicit requirement.

## Decision: Preload global read-only catalog into the editor page

**Decision**: Query active `SystemPromptTemplates` during `Create`/`Edit` hydration and render the read-only options/bodies in the page model or JSON payload. The dropdown applies the selected body client-side after confirmation; no separate apply endpoint is required.

**Rationale**: The catalog is global read-only and expected to be small in MVP. Preloading avoids an extra AJAX endpoint, simplifies authorization, and keeps prompt replacement responsive. The final saved value remains `ChatTemplate.SystemPrompt`, so runtime has no dependency on the selected preset.

**Alternatives considered**:
- Add `/Chats/PromptTemplates/{id}` JSON endpoint: rejected for MVP because it adds route/security/test surface without clear benefit for a small catalog.
- Store only preset id on `ChatTemplate`: rejected because presets are starting examples, not runtime dependencies.
- Per-user/hybrid catalog: rejected by clarification; FB-059 scope is global read-only system/business presets.

## Decision: Store prompt templates in `dbo.SystemPromptTemplates`

**Decision**: Add additive Database table `dbo.SystemPromptTemplates` with required `Domain`, `Description`, `Body`, active flag, display order, timestamps and rowversion. Seed baseline system/business rows through a post-deploy seed script.

**Rationale**: The spec says `.md` templates must live in the database and store domain/area plus description. A dedicated table keeps the business catalog independent from user-authored `ChatTemplate.SystemPrompt` and existing link message templates.

**Alternatives considered**:
- Reuse `LinkMessageTemplates`: rejected because that entity is scoped to sending email/SMS links and enforces `{{link_url}}`/transport shape.
- Store Markdown files in repository and load at runtime: rejected by explicit requirement and constitution rule that business-managed settings live in MS SQL.
- Add columns to `ChatTemplates`: rejected because prompt presets are shared catalog rows, not per-template state.

## Decision: Sanitize/contain Markdown preview

**Decision**: The View mode must render preview output through a safe path that strips or encodes scripts, event-handler attributes, unsafe links and active embeds. Saved prompt remains plain text; preview safety is only for Portal display.

**Rationale**: Prompt bodies can be edited by a trusted owner but are still user-authored text. The preview is rendered inside authenticated Portal, so it must not execute arbitrary HTML or scripts. The feature should not introduce a new sanitization package unless planning implementation finds an existing project-approved sanitizer unavailable.

**Alternatives considered**:
- Trust editor content because only authenticated users edit it: rejected because XSS in authenticated admin UI is still a security risk.
- Disable View mode HTML rendering entirely: rejected because the requirement asks for a Markdown editor with View mode.
- Server-render preview endpoint: rejected for MVP because it adds a route and more state, while client-side contained preview is sufficient.

## Decision: Use existing Portal confirmation and notification stack

**Decision**: Prompt replacement uses `window.Portal.confirm` from `Portal/wwwroot/js/script.js`. Catalog load/apply failures use the existing notification stack; native browser `confirm`/`alert` are forbidden.

**Rationale**: This matches `docs/Portal-UI-Conventions.md`, preserves visual style, and gives deterministic Cancel/close/Esc/backdrop semantics.

**Alternatives considered**:
- Native `window.confirm`: rejected by Portal UI conventions.
- Custom modal only for this editor: rejected because shared confirmation already exists and avoids duplicate behavior.

## Decision: Use Database project and SSDT workflow for schema validation

**Decision**: Add the SQL table file and seed script to `Database.sqlproj` and validate DB/full solution with Visual Studio MSBuild + SSDT; no EF migrations.

**Rationale**: The constitution and AGENTS instructions make Database project the source of truth and explicitly reject `dotnet build Portal.sln` as full-solution validation for `.sqlproj`.

**Alternatives considered**:
- EF migration: rejected by project architecture.
- Ad-hoc SQL only: rejected because schema changes must be tracked in Database project.
- App-only build as full verification: rejected because Database project is in scope.
