# Feature specification: Markdown editor and prompt templates for Chat Templates

**Feature Branch**: `FB-059-chat-template-markdown-presets`  
**Created.**: 2026-06-29  
**Status**: Draft  
**Input description**: "Change to Chat Templates -> Template -> Template settings: dialog field"Initiator (col-4) with selector should be on the first line along with title (col-8); for System Prompt you needUse Markdown editor from UILib -> Home -> Forms -> Markdown; remove the option to addlinks, images, code and quote and rename the Preview button to View/Edit; editor height 300px; default modeshould be View when you open the page; to the left of the editor you need to add drop down with a template selectionwhich would fill the editor based on the selected template, the template is just a sample that the user can chooseas an initial but free editing is also possible; templates.md should be stored in the database and for them you needalso store a domain (e.g. Leasing) and a description (e.g. Schedule viewing) when selecting a templaterequest user confirmation after which the text in the editor is completely replaced by the text from the template; sectionsopening message and completion message should also be placed on the same line with col-6 for each of the sections.

## Purpose and boundaries

- **Purpose of the user script**: the owner of the chat template quickly configures `System Prompt` in `Chat Templates -> Template -> Template settings`: gets a compactform, Markdown View/Edit editor and DB-backed prompt template presets as a starting sample, without losing the opportunityFree manual editing.
- **Outside the region**: change AI runtime prompt contract, add advanced/required-field builder, change ChatWebApp UI,new sidebar/topbar navigation, separate admin UI to manage prompt template presets, import `.md` files fromRuntime source of truth, new AI provider integrations, new frontend framework or buildpipeline.
- **User roles affected**: Authorized Portal user owning chat template; administrator/operator only for DB-backed seed/catalog maintenance without a separate UI within FB-059.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Sections 5.2.1 "Basic parameters", 5.2.3 "Data extraction rules", 5.4 "AI engine"dialogue”, 6.2 US-003 and US-004. Ficha improves system prompt setting, which remains supported by MVP`Dialog instructions` and `Extraction rules`.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-059: Markdown editor and prompt templates for Chat Templates'.
- **Backlog closeout**: After successful implementation and validation, item `FB-059` in `docs/Feature-Backlog.md` should be updated from `[ ]` on`[x]` until final commit; if the implementation is blocked, the item remains open and the blocker is recorded in the final report.
- **Bug Backlog Compliance**: Not applicable, it's a backlog feature.
- **Git workflow**: current feature branch `FB-059-chat-template-markdown-presets`.
- **MVP/US market/out-of-scope check**: The feature enters MVP and the U.S. market because it reduces friction of creating AI-chat templatesbusiness users. UI copy new editor toggle uses requested English label `View/Edit`; sample prompt templatedomains/descriptions can be English business labels like `Leasing` / `Schedule viewing`. Out-of-scope BRD items are not affected.

## Clarifications

### Session 2026-06-29

- Q: What is the scope of the prompt template catalog for FB-059? A: Global read-only catalog: system/business presets in the database, visible to all authenticated users, without UI management in FB-059.

## UI, navigation and coordination

- **Pages affected**: existing `Chat Templates -> Template -> Template settings` for create/edit chat template.
- **Shapes affected**: template settings: `Title`, `Dialog initiator`, `System Prompt`, `Opening message`, `Completion message`, prompt template preset selector.
- **Affected tables/lists**: No custom tables/lists; dropdown catalog for prompt template presets is added.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope. Ficha remains inside the existing `Chat Templates` editor.
- **UI alternatives that require harmonization**: No; the owner explicitly specified the placement: `Dialog initiator` on the first line next to `Title`, Markdown editor for `System Prompt`, selector to the left of the editor, ZZXPH3ZZ/ZZXPH4ZZ in one line.
- **Selected and agreed decision**: on desktop, the first line of template settings uses Bootstrap grid `Title``col-8` and `Dialog initiator` selector `col-4`; `Opening message` and `Completion message` are placed in the same line ZZXPH6ZZ/ZZXPH7ZZ. `System Prompt` receivesMarkdown editor by reference `UILib/form_markdown.html`, 300px height, default `View` mode, toggle label `View/Edit`, no toolbar actionsFor links/images/code/quote. Prompt template dropdown is located to the left of the editor on the desktop and stack-it above the editor on the narrow viewport.Preset opens shared confirmation dialog; only after confirmation is the current editor text completely replaced.Markdown body selected preset.
- **UILib reference examples**: verified by `UILib/form_markdown.html` for Bootstrap-Markdown editor, `UILib/form_basic.html` and `UILib/grid_options.html` for form/gridlayout, `UILib/buttons.html` for action style, ZZXPH4ZZ/ZZXPH5ZZ as reference for confirmation behavior, `UILib/notifications.html` for operation feedbackZZXPH7ZZ/ZZXPH8ZZ to save the existing editor tab pattern.
- **Component style**: use existing `_Layout.cshtml`, `_Navigation.cshtml`, `_TopNavbar.cshtml`, chat template editor tabs/partials, Bootstrap/INSPINIA`row`, `col-*`, `form-group`, `form-control`, `btn`, `ibox` where already used, Font Awesome icons for actions whereapplicable.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` is complied with. Tabs remain current chat template editor pattern; confirmationreplace prompt text uses shared confirmation dialog, not native `confirm`; save/success/error feedback uses notification stack;State-changing template save remains POST with antiforgery and server-side validation.

## User scenarios and verification

### User Story 1 - Edit Template settings in compact Markdown UI (Priority: P1)

An authorized chat template owner opens `Template settings`, sees a denser grouping of main fields, and works with `System Prompt` through the Markdown View/Edit editor instead of the usual multi-line field.

**Why is this a priority?**: This is the main UX request of the owner: less vertical noise in the form and more convenient reading / editing prompt sections.

**Independent verification**: open create/edit template settings and check layout, default View mode, editor height, toggle label, no prohibited toolbar actions and save the entered prompt.

**Acceptance scenarios**:

1. **Dano.** The user opens `Chat Templates -> Template -> Template settings`, ** when** the page is displayed on desktop viewport, **then** `Title` is on the first line as `col-8`, and `Dialog initiator` selector is on the same line as `col-4`Z.
2. **Dano.** The template settings page is open, ** when** the user watches `System Prompt`, **then** the editor is displayed in default `View` mode, has a height of 300px and toggle/action label `View/Edit`.
3. **Dano.** The user switches the editor to the edit state, ** when ** he watches the toolbar, ** then ** toolbar does not contain the actions of adding links, images, code and quote.
4. **Dano.** The user looks at the bottom message fields, ** when** page layout desktop, ** then ** `Opening message` and `Completion message` are in the same line with `col-6` for each partition.

---

### User History 2 - Apply the prompt template preset as a starting sample (Priority: P1)

The user selects the DB-backed prompt template preset to the left of the editor, confirms the replacement and receives the Markdown body.preset in `System Prompt`, then can freely change the text before saving the chat template.

**Why is this a priority?**: Sample templates speed up the creation of AI chat, but should not turn into rigid binding or interfere with manual prompt authoring.

**Independent verification**: select preset with domain `Leasing` and description `Schedule viewing`, confirm replacement, make sure that the editor text is completely replaced and that subsequent manual editing is possible.

**Acceptance scenarios**:

1. **Dano.** has an active prompt template preset with domain `Leasing`, description `Schedule viewing` and Markdown body, ** when**the user opens template settings, **then** dropdown to the left of the editor shows this preset understandable optionlabel.
2. **Dano.** `System Prompt` already has text, ** when** the user selects another preset, **then** the system shows the shared confirmation dialog about the complete replacement of the current prompt text.
3. **Dano.** The confirmation dialog is open, ** when** the user selects Cancel, close, Esc or click by background, **then** the current editor text does not change.
4. **Dano.** Confirmation dialog is open, ** when** user confirms replacement, **then** current editor textIt is completely replaced by the Markdown body of the selected preset and remains available for manual editing.

---

### User Story 3 - Save the final prompt without changing the runtime contract (Priority: P2)

The user saves the chat template after manual editing Markdown prompt. Runtime uses the final versionstored `System Prompt` in the same way as before FB-059, without hidden dependence on the selected preset.

**Why is this a priority?**: Presets should help start text, but the source of truth for a particular chat template remains its own saved system prompt.

**Independent verification**: apply preset, change text, save template, reopen template, and check that the edited prompt is saved; public chat runtime receives final prompt text as before.

**Acceptance scenarios**:

1. **Dano.** The user has applied the preset and changed the prompt, ** when** it saves template, **then** the current editor text is saved, not the original preset body.
2. **Dano.** The user reopens template, ** when** page loads, ** then** `System Prompt` contains the saved prompt text and the editor starts again in `View` mode.
3. **Dano.** chat template is used for a new chat session, ** when** runtime builds AI prompt, **then** it uses saved `System Prompt` template without the requirement to store selected preset id.

### Border cases

- Prompt template catalog is empty: dropdown shows disabled/empty state, editor remains fully available for manual input.
- Preloaded preset becomes inactive or unavailable between page load and confirmation: FB-059 does not require replaylive checks before client-side replacement; if already-loaded body is applied after confirmation, selected preset idThe final prompt remains the usual editable `SystemPrompt`, and the next page load hides the inactive/missing catalog.Rows or shows a recoverable catalog warning.
- The user changes `Dialog initiator` to `Bot` and leaves `Opening message` empty: the existing validation rule is maintained.
- Validation failure while retaining template should not clear the current Markdown editor text or reset an already selected/used prompt body.
- On mobile viewport, `Title`, `Dialog initiator`, prompt preset selector/editor, `Opening message` and `Completion message` stack-free and horizontal overflow.
- Long domain/description labels in dropdown must not break layout; full text must be available via option label/title or equivalent accessible text.
- Markdown preview/view should remain secure for display inside the Portal: do not execute scripts/unsafe HTML and do not log prompt body.
- Removing toolbar actions for links/images/code/quote is not a ban on all free prompt text; user promptThe UI does not offer dedicated insert actions for these elements.

## Requirements

### Functional requirements

- **FR-001**: The system MUST place `Title` and `Dialog initiator` in the first line of `Template settings` as `col-8` and `col-4` on the desktop layout.
- **FR-002**: `Dialog initiator` MUST remain selector control with existing initiator values and existing validation/behavior.
- **FR-003**: System MUST replace plain `System Prompt` textarea with Markdown editor adapted from `UILib/form_markdown.html` to existing Portal Razor/Bootstrap conventions.
- **FR-004**: Markdown editor for `System Prompt` MUST have a working height of 300px.
- **FR-005**: When you open create/edit page, Markdown editor MUST start in `View` mode.
- **FR-006**: Editor action/toolbar label ZZXPH0Z must be renamed `View/Edit`.
- **FR-007**: Editor toolbar MUST NOT show or allow dedicated insert actions for links, images, code and quote.
- **FR-008**: Dropdown prompt template presets must be displayed on the left of Markdown editor on desktop layout; mobile layout selector must be stacked without horizontal overflow.
- **FR-009**: Dropdown MUST download active prompt template presets from the MS SQL database and show the user the domain/area and description of each preset.
- **FR-010**: Each prompt template preset MUST store Markdown body, domain/area and description in a database; `.md` files are not runtime source of truth.
- **FR-011**: Select preset MUST NOT change editor text before user confirmation.
- **FR-012**: Before applying the preset, the system MUST show a shared confirmation dialog warning that the current `System Prompt` will be completely replaced.
- **FR-013**: After confirmation of replacement, the system MUST completely replace the current editor text with the Markdown body of the selected preset.
- **FR-014**: After using the preset, the user must be able to freely edit the resulting prompt before saving it.
- **FR-015**: `Opening message` and `Completion message` MUST be placed in the same row as ZZXPH2ZZ/ZZXPH3ZZ on desktop layout.
- **FR-016**: Save chat template MUST save the final current `System Prompt` text, rather than referring to prompt template preset as a mandatory runtime dependency.
- **FR-017**: Runtime AI chat behavior MUST NOT change other than the natural use of the updated saved `System Prompt`.
- **FR-018**: Empty/error states prompt template dropdown MUST NOT block manual editing and saving `System Prompt`.
- **FR-019**: Prompt template preset catalog within FB-059 MUST be global read-only catalog: active system/businesspresets from the database are visible to all authenticated Portal users, and user-owned custom presets and catalog UI management are not included.scope.

### Authorization and security

- **AUTH-001**: Only authenticated owner chat template can create/edit template settings through existing ASP.NET Core Identity ownership checks.
- **AUTH-002**: All state-changing save actions require antiforgery validation and server-side ownership validation.
- **AUTH-003**: Active prompt template presets are available to read authenticated Portal users as general global read-onlycatalog; per-user visibility, owner-specific presets and separate management UI/role policy for presets are not includedFB-059.
- **AUTH-004**: Markdown preview/view must be sanitized/contained so that prompt content does not run scripts, unsafe HTML or external active embeds inside the Portal.
- **AUTH-005**: Logs and notifications must not contain full `System Prompt` or full Markdown body preset.

### Data and models

- **Substances**: existing `ChatTemplate` with `Title`, `DialogInitiator`, `SystemPrompt`, `OpeningMessage`, `CompletionMessage`; new global prompt template presetcatalog entity (working name `SystemPromptTemplate`) with domain/area, description, Markdown body, active state, display order and audittimestamps, without owner/user relationship under FB-059.
- **Changes to ApplicationDbContext/EF Core models**: add DB-backed model/DbSet/configuration for prompt template presets; existing `ChatTemplate.SystemPrompt` remains the source of truth for stored template prompt.
- **Source of business data**: MS SQL via EF Core Runtime Access.
- **Business settings/tariffs/limits**: prompt template presets are business-managed catalog data and must be stored in a shared MS SQL database, not in YAML/JSON/static config.
- **File configuration**: No new environment variables, secrets or `.env.example` entries are required.

### Database and Database Project

- **Affected Database Project Objects**: new prompt template presets table in the `Database` project (working name `dbo.SystemPromptTemplates`)with columns for domain/area, description, Markdown body, active flag, display order and timestamps; constraints for requiredIndexes for active ordered lookup.
- **SQL security bindings**: SQL users/logins/server principals/role memberships are environment-specific and are not included in `Database.sqlproj`, DACPAC or schema sync.
- **Expected schema diff**: additive table/index/constraint changes for prompt template presets; existing `ChatTemplates` schema should not be disruptive to layout/editor-only changes.
- **Transfer/backfill/cleanup of data**: backfill existing chat templates is not required. Initial prompt template seed/business data may includea verification row such as domain `Leasing` description `Schedule viewing`; exact content is defined during planning/implementation.
- **Risks of deleting/changing existing data**: The feature adds a catalog table and changes the UI editing surface, but must not change the existing saved system prompts without user action.
- **Remote target database for sync**: development/test MS SQL target current Portal/compose environment or coordinated remote target project when executing schema compare/sync.
- **Checking plan after schema sync**: check presence of new table/indexes/constraints, active ordered lookup, seed row visibility in Portal dropdown, no EF migrations, no environment-specific SQL users/logins/role memberships in sync.

## Observations and errors

- **Logated events**: prompt template catalog load failed/succeeded with counts, prompt preset applied to editor by id/domain/descriptionmetadata only, template settings saved, owner authorization failures, validation failures; no prompt body, full presetMarkdown, PII, secrets or provider keys.
- **Runtime service debug panel**: not used.
- **User errors**: Validation errors remain inline/summary by existing form behavior; catalog load/apply failures are shown via Portal notification stack; confirmation replacement uses shared modal semantics.
- **Developer/operational errors**: DB lookup failures, inactive/missing preset apply attempts, Markdown editor initialization errors and sanitization failures are logged through Serilog with safe identifiers and correlation context.

## Criteria for success

### Measurable results

- **SC-001**: The user can open template settings, switch from default `View` mode to edit state.`System Prompt` and save template in less than 2 minutes with ready prompt text.
- **SC-002**: In 100% verified desktop scripts, ZZXPH0ZZ/ZZXPH1ZZ and ZZXPH2ZZ/ZZXPH3ZZ appear in consistent lines without overlap or horizontal overflow.
- **SC-003**: In 100% verified prompt preset scenarios, Cancel keeps the current prompt unchanged, and Confirm completely replaces the prompt with the selected preset body.
- **SC-004**: In 100% verified scenarios, after applying preset, the user can change the text before saving, and reopening template shows the final saved prompt.
- **SC-005**: 100% of the reviewed editor toolbar states do not have dedicated insert actions for links, images, code and quote, and the toggle label appears as `View/Edit`.
- **SC-006**: Active prompt template catalog with domain/description is available in dropdown at normal base operation; empty catalog state does not block manual template creation.
- **SC-007**: Mobile and desktop UI template settings are checked without text overlays/controls and without loss of form values in validation errors.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`; if a full solution or `Database.sqlproj` is tested, use Visual Studio MSBuild with an SSDT, such as `MSBuild.exe Portal.sln /restore:false`, because `dotnet build Portal.sln` is not a valid full-solution `.sqlproj`.
- **Backend checks**: add/update `Portal.Tests` with filter `FB059` for owner-scoped template settings authorization/save, promptpreset active lookup/order, empty catalog, inactive/missing catalog behavior, replacement semantics, Markdown body persistence andlogging redaction.
- **UI checks**: add/update feature-specific Playwright tests in `Portal.UiTests/FB-059-chat-template-markdown-presets.cs`: create/edit Template settings layout,default View mode, `View/Edit` label, 300px editor, absence of link/image/code/quote toolbar actions, sanitized/contained preview for unsafeMarkdown payload, prompt preset dropdown, confirmation Cancel/Confirm replacement, manual edit after preset, validationpreserve failures text, desktop/mobile no overlap. Tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
- **Pre-fix UI Verification for Bugfix**: It doesn't apply.
- **Post-fix UI Verification for Bugfix**: It doesn't apply.
- **Git branch/commit for bugfix**: It doesn't apply.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB059"`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: No new connections/integrations/secrets are added.
- **Database checks**: Visual Studio MSBuild/SSDT build for Database project or full solution, schema compare/sync plan foradditive prompt template table, post-sync SELECT for active catalog row, confirmation that environment-specific SQLusers/logins/role memberships are not included.
- **Feature Backlog closeout**: After successful checks, update only item `FB-059` to `docs/Feature-Backlog.md` on `[x]` and enablethis change to the final commit; if the item remains `[ ]`, specify the blocker and do not call the feature completed.

## Assumptions

- Prompt template presets are a global read-only catalog for authenticated Portal users; user-owned custom presets, tenant-specific visibility and UI management of this catalog are not included in FB-059.
- The preset application copies the Markdown body to `ChatTemplate.SystemPrompt`; the selected preset id does not have to be stored in the chat template and does not affect runtime after saving.
- Removing links/images/code/quote means removing dedicated editor insertion controls; FB-059 does not add server-side ban on free text prompt beyond existing validation/security handling.
- Existing `Dialog initiator`, `Opening message` required-if-bot and `Completion message` behavior are retained.
- Initial prompt template content may be delivered as Database seed/business data; `.md` files can be used only as development source material before being stored in DB, not as runtime storage.
