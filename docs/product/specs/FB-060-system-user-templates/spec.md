# System Templates and User Templates for System Prompt

**Feature Branch**: `FB-060-system-user-templates`
**Created.**: 2026-06-29
**Status**: Draft
**Input description**: "Current implementation of the query template engine in Chat Templates -> Edit chat -> Template ->Select template should be renamed System Templates. This system will only be used as a general system.template catalog. In addition, you need to implement a catalog of user templates. In part UI under the current selectorYou need a list of User Templates that displays saved user prompts. To keep the currentThe user will have to press the Save current prompt button, after which a window with thespecify the name for the template and the confirmation button. To download the template from the user list the template is necessaryClick on the Load to System prompt button. After clicking, the user confirms the download of the template withReplace current System Prompt content. And also remove the button with confirmation upon deletion. lineOpening Message and Completion Message must be placed above Template and System Prompt. Editor window in SystemPrompt needs to be made higher by 100px.

## Purpose and boundaries

- **Purpose of the user script**: the chat template owner can use the common system directory prompt templates asStart source and separately store your own frequently used `System Prompt` texts in a personal directory to make it fasterRe-use them in `Chat Templates -> Template`.
- **Outside the region**: change AI runtime prompt contract, separate template management pagecommand/tenant-shared user templates, import/export of `.md` files, version history for custom promptTemplates, change ChatWebApp UI, new frontend framework or build pipeline.
- **User roles affected**: Authorized Portal user owning chat template; the common system directory remains business/system-managed without user CRUD UI within FB-060.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Sections 5.2.1 "Basic parameters", 5.2.3 "Data extraction rules", 5.4 "AI engine"dialogue”, 6.2 US-003 and US-004. Ficha improves the setting of `System Prompt`, which remains supported by MVP`Dialog instructions` and `Extraction rules`.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-060: System Templates and User Templates for System Prompt'.
- **Backlog closeout**: After successful implementation and validation, item `FB-060` in `docs/Feature-Backlog.md` should be updated from `[ ]` on`[x]` until final commit; if the implementation is blocked, the item remains open and the blocker is recorded in the final report.
- **Bug Backlog Compliance**: Not applicable, it's a backlog feature.
- **Git workflow**: current feature branch `FB-060-system-user-templates`.
- **MVP/US market/out-of-scope check**: The feature enters MVP and the US market because it reduces friction of creating AI-chat templates andHelps users re-use English business-facing prompts without complicating runtime. Out-of-scope BRDItems unaffected.

## Clarifications

### Session 2026-06-29

- Q: How should delete be performed for user templates? A: Soft delete: the record receives `DeletedUtc` and is hidden from `User Templates`; the current and stored `System Prompt` are unchanged.

## UI, navigation and coordination

- **Pages affected**: existing `Chat Templates -> Template` on `/Chats/Create` and `/Chats/Edit/{id}`.
- **Shapes affected**: `Template settings` form, `System Prompt` Markdown editor, save-user-template modal form with mandatory field `Template name`.
- **Affected tables/lists**: A new compact single-select list of `User Templates` under the existing selector, which is renamed `System Templates`.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope. Ficha remains inside the existing `Chat Templates` editor and the existing tab pattern.
- **UI alternatives that require harmonization**: no; the owner explicitly specified the placement under the current selector, transferactions ZZXPH0ZZ/ZZXPH1ZZ between `User Templates` and `System Prompt` and `Delete User Template` under the list with confirmation. Selected for the listsingle-select list/listbox pattern because a custom script requires you to select one template and then pressaction.
- **Selected and agreed decision**: in the left template column, the current selector receives a label `System Templates` and a placeholder like`Select system template`; it continues to use the general system catalog after confirmation replacement. There's a section underneath.`User Templates` with a list of personal templates of the current user and action `Delete User Template`, aligned to the left below the list. Between`User Templates` and `System Prompt` are placed transfer actions `Save` with right-to-left arrow and `Load` with left arrow.right. `Opening message` and `Completion message` are placed in a separate row above the ZZXPH10ZZ/ZZXPH11ZZ and ZZXPH10Z block. Working height `System Prompt`Markdown editor increases from 300px to 400px. On mobile, all controls are stacked without horizontal overflow.
- **UILib reference examples**: verified by `UILib/form_markdown.html` for Bootstrap-Markdown editor, `UILib/form_basic.html` for form grouping, select/listcontrols and modal form pattern, `UILib/table_basic.html` for compact list/table density, `UILib/buttons.html` for action buttons with Font Awesomeicons, `UILib/modal_window.html` and `UILib/sweetalert.html` as reference for modal/confirmation behavior, `UILib/notifications.html` and `UILib/toast_notifications.html` for operation feedback, ZZXPH8ZZ/ZZXPH9ZZPreserve existing editor tab behavior.
- **Component style**: use existing `_Layout.cshtml`, `_Navigation.cshtml`, `_TopNavbar.cshtml`, chat template editor tabs/partials, Bootstrap/INSPINIA`row`, `col-*`, `form-group`, `form-control`, `btn`, `ibox`, ZZXPH9ZZ/list styling where needed, Font Awesome icons foractions.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` is complied with. Replacement and delete use shared confirmation dialog, not native`confirm`; save-user-template modal follows Portal/Bootstrap modal form pattern; operation results use notification stack/TempData;state-changing save/delete actions require antiforgery and server-side validation.

## User scenarios and verification

### User History 1 - Separate System and User Templates (Priority: P1)

The authorized chat template owner opens the `Template` tab and understands that the top selector works with the common system directory, and below is his personal directory `User Templates`.

**Why is this a priority?**: Without a clear separation, the user can perceive system presets as their templates and expect CRUD where the directory is shared.

**Independent verification**: Open the create/edit screen and check for labels, empty states, current catalog replacement flow and no new navigation.

**Acceptance scenarios**:

1. **Dano.** the user opens `Chat Templates -> Template`, ** when** the page is displayed, **then** the current global prompt template selector is signed as `System Templates`, not ZZXPH2ZZ/ZZXPH3ZZ.
2. **Dano.** The system catalog has an active template, ** when ** the user selects it, ** then ** the system showsconfirmation of the complete replacement of `System Prompt` and after OK copies the system template body to the editor without saving the selected systemTemplate id as runtime dependency.
3. **Dano.** The user has no personal templates, ** when** he opens the page, ** then** the `User Templates` section shows the empty state and does not block manual editing of `System Prompt`.

---

### User Story 2 - Save the current System Prompt as a personal template (Priority: P1)

The user edits `System Prompt`, presses `Save`, enters the name in the modal form and saves the current text to the personal directory.

**Why is this a priority?**: FB-060 - reusable user-authored prompts without a separate management page.

**Independent verification**: change `System Prompt`, save it with a new name, see template in `User Templates`, open another chat template/create page and see the same personal template for the current user.

**Acceptance scenarios**:

1. **Dano.** In `System Prompt` there is a non-empty text, ** when** the user presses `Save`, **then** the modal form opens with the obligatory `Template name` field and confirm action.
2. **Dano.** modal is open ** when** the user leaves the name blank or enters the name only from spaces, **then** the template is not saved and the user sees validation error without losing the current `System Prompt`.
3. **Dano.** The user has entered a valid unique name, ** when** it confirms the saving, ** then** the current `System Prompt` is saved as a user-owned prompt template and appears in the `User Templates` list.
4. **Dano.** The personal template is saved ** when the user opens another chat template or create screen under the same account, **then** this template is available in `User Templates`.

---

### User Story 3 - Upload a personal template to System Prompt (Priority: P1)

The user selects one item in `User Templates`, presses `Load`, confirms the replacement and receives the text of the personal template in the editor.

**Why is this a priority?**: User templates should work as a reusable source for the current prompt, but should not accidentally rub unsaved changes.

**Independent verification**: Select user template, cancel confirmation and make sure prompt has not changed; repeat and confirm replacement; save chat template and check final prompt persistence.

**Acceptance scenarios**:

1. **Dano.** The user template is selected and the `System Prompt` already has text, ** when** the user clicks `Load`, **then** the system shows the shared confirmation dialog about the complete replacement of the current prompt.
2. **Dano.** confirmation is open, ** when** the user selects Cancel, close, Esc or background dismiss, **then** the current `System Prompt` remains unchanged.
3. **Dano.** confirmation is open, ** when** user confirms load, **then** current editor text is fullyreplaced by the body of the selected user template and remains available for manual editing before saving the chattemplate.

---

### User Story 4 - Delete Personal Template (Priority: P2)

The user selects a personal template in the `User Templates` list, clicks delete, confirms deletion and no longer sees the template in the list.

**Why is this a priority?**: The directory should remain user-managed and not accumulate outdated prompts.

**Independent verification**: delete the selected user template and check that it has disappeared from the list only for the owner, and the current `System Prompt` and saved chat templates have not changed.

**Acceptance scenarios**:

1. **Dano.** The user template is selected, ** when** the user clicks delete, **then** the system shows a confirmation dialog with the name of the deleted template.
2. **Dano.** confirmation is open, ** when ** the user cancels the action, ** then ** the template remains in the list.
3. **Dano.** confirmation is open, ** when** the user confirms delete, **then** the soft-deleted template and is hidden from `User Templates`, but the current `System Prompt` and the chat templates already saved do not change.

---

### User Story 5 - Work with the new layout without losing prompt editing flow (Priority: P2)

The user sees `Opening message` and `Completion message` above the template/system prompt block, and the enlarged `System Prompt` editor gives more room to read and edit prompt.

**Why is this a priority?**: layout change reduces scrolling between conversational messages and prompt editor and continues improvements to FB-059.

**Independent verification**: check desktop/mobile layout, editor height 400px, no overlap, existing validation for opening message and template save.

**Acceptance scenarios**:

1. **Dano.** desktop viewport, ** when ** `Template` tab opens, ** then ** row ZZXPH1ZZ/ZZXPH2ZZ is above the ZZXPH3ZZ/ZZXPH4ZZ and `System Prompt` block.
2. **Dano.** The editor is displayed, **when** page loaded, **then** the working height of the `System Prompt` editor is 400px.
3. **Dano.** mobile viewport, **when** page loaded, **then** fields, selectors, user template list and buttons stack are without horizontal overflow and text does not overlap neighboring controls.

### Border cases

- System catalog unavailable: `System Templates` shows the recoverable unavailable state, and user templates and manual `System Prompt` editing remain available if their data is downloaded.
- User templates unavailable: `User Templates` shows recoverable warning/empty unavailable state, and system templates and manual editing remain available.
- The current `System Prompt` is empty or whitespace-only with `Save`: no user template is created, the user sees validation error.
- Duplicate active user name template within one owner: saving is rejected by understandable validation error; other users' templates do not affect uniqueness.
- The user selects the user template, then it is deleted / becomes unavailable in another tab to load/delete: the action ends with a recoverable error, the current prompt does not change.
- Validation failure while saving chat template does not clear current editor text or delete newly saved user templates.
- Delete user template performs as soft delete via `DeletedUtc`: the item is hidden from `User Templates`, but does not change `ChatTemplate.SystemPrompt`, even if this prompt was once downloaded from a remote user template.
- Prompt/template bodies are not written entirely in structured logs, notifications or TempData.

## Requirements

### Functional requirements

- **FR-001: The system MUST rename the current global prompt template selector to `System Templates`.
- **FR-002**: `System Templates` MUST use the existing global `SystemPromptTemplates` catalog as a general system-managed directory visible to authenticated Portal users.
- **FR-003**: System template selection MUST retain existing confirmation replacement behavior: the current `System Prompt` is replaced only after confirmation.
- **FR-004**: The system MUST add a `User Templates` section under `System Templates` in the current template column.
- **FR-005**: `User Templates` MUST show only active/non-deleted personal prompt templates of the current authenticated user.
- **FR-006**: User template list MUST support single selection of exactly one template for `Load` and `Delete User Template`.
- **FR-007**: The system MUST provide action `Save`, located between `User Templates` and `System Prompt`, with an arrow from right to left.
- **FR-008**: With `Save`, the system MUST open the modal form with the mandatory `Template name` field and confirm action.
- **FR-009**: When user template is saved, the system MUST retain the current value of `System Prompt` editor as template body, including unsaved changes to the editor.
- **FR-010**: User template name MUST be trimmed, required, limited in length and unique among active/non-deleted templates of one owner.
- **FR-011**: User template body MUST be non-empty after trim; whitespace-only prompt is not saved.
- **FR-012**: A successfully saved user template MUST appear in `User Templates` without having to leave the Chat Templates editor.
- **FR-013**: User templates MUST be available on `/Chats/Create` and `/Chats/Edit/{id}` for the same owner.
- **FR-014**: Action `Load`, located between `User Templates` and `System Prompt` with left-to-right arrow, MUST be disabled or show validation error if the user template is not selected.
- **FR-015**: Before downloading the selected user template, the system MUST show shared confirmation dialog about the complete replacement of the current `System Prompt`.
- **FR-016**: Once `Load` is confirmed, the system MUST completely replace the current text body editor of the selected user template.
- **FR-017**: After downloading the user template, the user MUST be able to edit `System Prompt` before saving the chat template.
- **FR-018**: Save chat template MUST save the final current `System Prompt` text, not the reference to ZZXPH1Z template as runtime dependency.
- **FR-019**: Action `Delete User Template` for user template MUST be listed below, aligned to the left, require selected template and shared confirmation dialog.
- **FR-020**: After confirming delete user template MUST get `DeletedUtc`, disappear from the list for the owner and do not change the current `System Prompt` or saved chat templates.
- **FR-021**: `Opening message` and `Completion message` MUST be displayed above block ZZXPH2ZZ/ZZXPH3ZZ and `System Prompt`.
- **FR-022**: The working height of the `System Prompt` Markdown editor MUST increase by 100px relative to the FB-059, that is, to 400px.
- **FR-023**: Mobile and desktop layout MUST display labels, list, buttons and editor without overlap, clipping or horizontal overflow.
- **FR-024**: Empty/error states for system/user catalogs MUST NOT block manual editing and saving of `System Prompt` if the main chat template validation passes.
- **FR-025**: Runtime AI chat behavior MUST NOT change other than using final saved `ChatTemplate.SystemPrompt`.

### Authorization and security

- **AUTH-001**: Only authenticated Portal users have access to `System Templates` and `User Templates` in the Chat Templates editor.
- **AUTH-002**: User template create/read/delete operations MUST check `OwnerUserId` of the current Identity user; the user cannot see, download or delete user templates of another owner.
- **AUTH-003**: State-changing create/delete operations for user templates MUST use antiforgery validation and server-side validation.
- **AUTH-004**: Existing chat template create/edit/delete ownership checks remain unchanged.
- **AUTH-005**: Markdown preview/view must remain sanitized/contained so prompt content cannot execute scripts, unsafe HTML or active embeds inside Portal.
- **AUTH-006**: Logs, notifications and validation messages must not contain full `System Prompt`, full system template body or full user template body.

### Data and models

- **Substances**: existing `ChatTemplate` with `SystemPrompt`; existing global `SystemPromptTemplate` renamed in UI to `System Templates`; new owner-scoped user prompt template entity with owner id, name, Markdown body, active/deleted state and audit timestamps.
- **Changes to ApplicationDbContext/EF Core models**: add model/DbSet/configuration for user prompt templates; existing `ChatTemplate.SystemPrompt` remains the source of truth for runtime.
- **Source of business data**: MS SQL via EF Core Runtime Access.
- **Business settings/tariffs/limits**: system catalog remains DB-backed business-managed catalog; user prompt templates are user-authored persisted data in shared MS SQL database.
- **File configuration**: No new environment variables, secrets or `.env.example` entries are required.

### Database and Database Project

- **Affected Database Project Objects**: add a user prompt templates table, working name `dbo.UserPromptTemplates`, with `Id`,`OwnerUserId`, `Name`, `Body`, `IsActive`, `CreatedUtc`, `UpdatedUtc`, nullable `DeletedUtc` for soft delete, `RowVersion`; FK to`dbo.AspNetUsers`; constraints for non-blank name/body; filtered unique index for active non-deleted owner/name; ordered lookupindex for owner list.
- **SQL security bindings**: SQL users/logins/server principals/role memberships are environment-specific and are not included in `Database.sqlproj`, DACPAC or schema sync.
- **Expected schema diff**: additive table/index/constraint/FK changes for user prompt templates; existing `dbo.SystemPromptTemplates` and `dbo.ChatTemplates` do not need destructive schema changes.
- **Transfer/backfill/cleanup of data**: Backfill existing chat templates are not required. Existing system prompt templates remain in `dbo.SystemPromptTemplates` and only UI labels/scope wording change.
- **Risks of deleting/changing existing data**: Low; delete user template removes/hides only selected user template record and does not rewrite saved chat prompts.
- **Remote target database for sync**: development/test MS SQL target the current Portal/compose environment; for release, the agreed remote target database of the project.
- Checking plan after schema sync: check presence of new table, FK, constraints and indexes; owner-scoped SELECTreturns only current user's active non-deleted templates; soft-deleted/inactive rows are hidden; environment-specific SQL users/logins/roleMemberships are absent from Database Sync.

## Observations and errors

- **Logated events**: system catalog hydration with counts, user template list loaded with counts, user template ZZXPH0Zby id/name metadata, load replacement confirmed by selected template id/name metadata, validation failures, ownerauthorization failures, DB lookup failures; no prompt body, PII, secrets or provider keys.
- **Runtime service debug panel**: not used.
- **User errors**: name/body validation errors appear in the modal or notification stack without losing current editor text; load/delete with no selection shows clear recoverable feedback; catalog load failures show non-blocking warning.
- **Developer/operational errors**: DB lookup/save/delete failures and stale/missing template actions are logged through Serilog with safe identifiers and correlation context.

## Criteria for success

### Measurable results

- **SC-001**: In 100% tested desktop/mobile scenarios global selector displays as `System Templates` and user-owned list displays as `User Templates`.
- **SC-002**: The user can save current prompt as a user template in under 30 seconds after editing text, including entering a valid name.
- **SC-003**: In 100% of checked replacement scenarios Cancel leaves `System Prompt` unchanged and Confirm fully replaces it with selected system/user template body.
- **SC-004**: In 100% of checked owner-scope scenarios user templates created by one account are not visible or actionable by another account.
- **SC-005**: In 100% of checked delete scenarios soft-deleted user templates disappear from the list and do not alter current or saved chat template prompts.
- **SC-006**: Desktop and mobile UI checks pass without overlapping controls, horizontal overflow or clipped button/list text.
- **SC-007**: Existing chat template save flow still persists final `System Prompt` text and runtime behavior remains based on saved prompt text only.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`; if a full solution or `Database.sqlproj` is tested, use Visual Studio MSBuild with an SSDT, such as `MSBuild.exe Portal.sln /restore:false`, because `dotnet build Portal.sln` is not a valid full-solution `.sqlproj`.
- **Backend checks**: add/update `Portal.Tests` with filter `FB060` for user template create validation, duplicate name,owner-scoped read/delete, stale missing template handling, system catalog label contract where testable, loggingredaction, no selected template persistence on `ChatTemplate`.
- **UI checks**: add feature-specific Playwright tests in `Portal.UiTests/FB-060-system-user-templates.cs`: labels ZZXPH1ZZ/ZZXPH2ZZ, save modal validation/success, listrefresh, load Cancel/ConfirmZ replacement, delete Cancel/Confirm, owner scoping if test harness supports second user, opening/completion rowabove template/prompt block, editor height 400px, desktop/mobile no overlap. Tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
- **Pre-fix UI Verification for Bugfix**: It doesn't apply.
- **Post-fix UI Verification for Bugfix**: It doesn't apply.
- **Git branch/commit for bugfix**: It doesn't apply.
- **Running UI tests**: check `GET http://localhost:64921/Chats`; if Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, run the dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettingsZ --filter "FullyQualifiedName~FB060"|Feature=FB060′′, then stop the compose stack if it was raised just for the test.
- **Testing `.env.example`**: No new connections/integrations/secrets are added.
- **Database checks**: Visual Studio MSBuild/SSDT build for `Database.sqlproj` or full solution, schema compare/sync plan for additiveuser prompt template table, post-sync SELECT/constraints/index checks, confirmation that environment-specific SQL users/logins/role membershipsare not included.
- **Feature Backlog closeout**: After successful checks, update only item `FB-060` to `docs/Feature-Backlog.md` on `[x]` and enablethis change to the final commit; if the item remains `[ ]`, specify the blocker and do not call the feature completed.

## Assumptions

- User templates are account-level personal prompt templates, shared across that user's `/Chats/Create` and `/Chats/Edit/{id}` screens, not tied to a single chat template.
- User template names are unique only within the current owner account; different users may use the same name.
- Loading a system or user template copies body text into `ChatTemplate.SystemPrompt`; the selected template id is not a runtime dependency and does not need to be saved on `ChatTemplate`.
- Delete user template means soft delete: set `DeletedUtc`, make the template no longer visible/actionable in `User Templates`, and retain the row to avoid unintended destructive loss.
- Existing Markdown editor safety, toolbar behavior from FB-059/FIX-051/FIX-052/FIX-053 and validation for `Opening message` when bot initiates remain in force.
