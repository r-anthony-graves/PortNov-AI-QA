# Specification: Migration inline help in localized resources

**Feature Branch**: `FB-063-inline-help-resources`  
**Created.**: 2026-07-08  
**Status**: Draft  
**Input description**: "ZFB-063: discard DB-backed storage of inline help content and migrate current promptsChat Templates -> Edit -> Template in standard.NET resource/localization mechanism; runtime update, on/off viadata, owner/tenant/role-specific help and management UI are not required; helper/component is not required at this stage; missing resource should behide the button and do not show the resource key; gently saw the current DB-backed implementation with seed, tests and everythingthe rest.

## Purpose and boundaries

- **Purpose of the user script**: Portal user continues to see the same inline help prompts on `Chat Templates -> Create/Edit -> Template`.The product team receives a single path for future UI copy localization through the standard `.NET` ZZXPH2Z mechanismInstead of a separate DB-backed directory.
- **Outside the region**: full localization of the entire Portal, language switch in UI, helper/component/service for all inline helpprompts, runtime-editing help content without redeploy, enabling / disabling prompts through data, tenant/owner/role-specifichelp, management UI, guided tours/onboarding, help search/FAQ, change ChatWebApp UI and new frontend framework/build pipeline.
- **User roles affected**: Authorized Portal user editing chat template; deployment/database sync operator is indirectly affected by the removal of an outdated DB-backed object.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Sections 4 Decision Review, 5.2.1 Basic Parameters, 5.4 AI Dialogue Engine, and 6. 2.US-003/US-004. Ficha saves usability of hints to configure chat template and does not change runtime AI/chat behavior.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-063: Migration from DB to localized resources`; featuresupersedes storage decision from completed 'ZFB-061: Inline help tips for Portal elements' and takes into account `FIX-058`priority inline help additions.
- **Backlog closeout**: After successful implementation of item `FB-063` in `docs/Feature-Backlog.md` should be upgraded from `[ ]` to `[x]`If the blocker is expected, the item remains open and the blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current feature branch `FB-063-inline-help-resources`.
- **MVP/US market/out-of-scope check**: It is included in MVP as technical/product cleanup for localized Portal UI copy; the US market remains basic, English resources are initial/default content. Out-of-scope BRD items are not affected.

## Clarifications

### Session 2026-07-08

- Q: Should resource-backed inline help tips stay on `/Chats/Create` if the current shared editor is there already?rendering? A: Yes, save hints on Create and Edit if they are rendered by the current shared editor.
- Q: How to name resource keys for text tips? A: Use `<HelpKey>.HelpText`, e.g. `ChatTemplate.Title.HelpText`; `data-inline-help-key` remains the canonical help key without the suffix.
- Q: What to do with the current shared partial `_InlineHelpButton.cshtml`? A: Save and adapt the existing `_InlineHelpButton.cshtml` to resource-backed text; do not add the new helper/component/service.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates -> Create -> Template` and `Chat Templates -> Edit -> Template`, as the current shared editor must retain the existing inline help behavior on both flow.
- **Shapes affected**: existing form of `Template settings` / `System Prompt` editor within `Template` tab; fields and validation rules are unchanged.
- **Affected tables/lists**: no user tables/lists; `System Templates` and `User Templates` lists retain current behavior.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope. The owner has already decided to keep the current visible inline help pattern and change only the source of truth for the text.
- **Selected and agreed decision**: five current prompts `Title`, `Dialog initiator`, `System Prompt`, `System Templates`, `User Templates` are displayedNext to the same labels, the same primary circular question button and Bootstrap popover on top. The text is taken fromlocalized resources; if a resource is missing, empty or localizer tells `ResourceNotFound`, the corresponding button does notrendering.
- **UILib reference examples**: verified by `UILib/buttons.html` for ZZXPH1ZZ/icon button style, `UILib/notifications.html` for `Popover on top` and `alert-info` visualtreatment, `UILib/form_basic.html` for label/form-group placement, `UILib/tabs.html` and `UILib/tabs_panels.html` to preserve the existing `Template` tab structure.
- **Component style**: existing `_Layout`, `_Navigation`, `_TopNavbar`, chat template editor partials, existing shared`_InlineHelpButton.cshtml` adapted to resource-backed text, Bootstrap/INSPINIA `row`, `col-*`, `form-group`, `btn`, Font Awesome question iconexisting `.inline-help-label-row`, `.inline-help-button` and `.inline-help-popover` CSS/JS behavior.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` is complied with. New tabs, confirmation dialogs, notifications or navigation entriesnot added; native alert/confirm is not used; existing tab behavior remains in ZZXPH1ZZ/ZZXPH2ZZ.

## User scenarios and verification

### User story 1 - See the same clues after migration (Priority: P1)

An authorized user opens `Chat Templates -> Create -> Template` or `Chat Templates -> Edit -> Template` and sees inline help next to the same five elements as before the migration, without knowing that the text is no longer stored in the database.

**Why is this a priority?**: This is the primary user-visible parity requirement; migration should not degrade the chat template setting.

**Independent verification**: Open create page and edit page for saved chat template and check for five help buttons, their popover text, keyboard/click behavior and no layout overlap without preparing rows in `dbo.InlineHelpItems`.

**Acceptance scenarios**:

1. **Dano.** The user opens create or edit flow for chat template, ** when ** `Template` tab is displayed, ** then ** near `Title`, `Dialog initiator`, `System Prompt`, `System Templates` and `User Templates`Z are displayed inline help buttons.
2. *Dano.** The user clicks or keyboard-activates any of the five help buttons, ** when** popover opens,**The popover shows the appropriate localized plain-text help content and does not change the form value.
3. **Dano.** The target database does not contain `dbo.InlineHelpItems`, ** when** the user opens create or edit `Template` tab, **then** the page loads and help buttons run from resources.

---

### User history 2 - Do not see technical resource keys in case of localization error (Priority: P1)

If one of the resource entries is missing or empty, the user should not see the localization service key instead of the hint text.

**Why is this a priority?**: Missing localization usually manifests as a key leak; it looks unprofessional and confuses the user.

**Independent verification**: Simulate missing/empty/ZZXPH0ZZ for one hint and check that the corresponding button is hidden and the rest of the prompts continue to work.

**Acceptance scenarios**:

1. **Dano.** There is no localized resource for `ChatTemplate.Title.HelpText`, ** when** the page is rendered, **then** the `Title` hint button is not displayed and the user does not see the `ChatTemplate.Title.HelpText` string.
2. **Dano.** The resource value contains only whitespace, ** when** the page is rendered, **then** the corresponding help button is not displayed.
3. **Dano.** One clue is missing, ** when** the user opens the page, **then** the rest of the resource-backed prompts continue to be displayed and opened.

---

### User Story 3 - Remove the outdated DB-backed inline help layer (Priority: P2)

The development and operation team no longer supports a separate table, seed, EF model, download service, and DB-seeding UI test helpers for static localized UI copy.

**Why is this a priority?**: This reduces the number of sources of truth before future localization and removes unnecessary destructive/runtime dependency from the template editing page.

**Independent verification**: Check the Database project, Portal runtime and ZZXPH0ZZ/ZZXPH1ZZ/DB seed dependency tests, then perform build/tests/schema sync checks.

**Acceptance scenarios**:

1. **Dano.** feature implementation is complete, ** when ** scan source tree is executed, ** then ** production runtime is notContains DB-backed inline help entity, DbSet, service registration, controller hydration or seed script references.
2. **Dano.** UI tests run for migrated clues, ** when** the test prepares the test data, **then** it does not create `dbo.InlineHelpItems` and does not upsert-it help rows.
3. **Dano.** Database schema sync is applied to target DB, **when** post-sync verification is performed, **then** `dbo.InlineHelpItems` is missing and `Chat Templates -> Create/Edit -> Template` remains usable.

### Border cases

- Resource value contains HTML/Markdown-like characters: text is displayed literally/encoded and does not run as HTML.
- Localizer returns the resource key as fallback value: the button is hidden, the key is not included in `data-content`, popover or visible text.
- Resource for one hint is missing, but the rest are present: only available hints are rendered, layout does not receive empty / broken placeholders.
- Target database still contains legacy `dbo.InlineHelpItems` to schema cleanup: Portal ignores the table and does not read inline help content from it.
- Target database no longer contains `dbo.InlineHelpItems`: Portal does not drop when you open the Chat Templates create/edit page.
- Desktop/mobile viewport: buttons remain next to labels without overlap, clipping or horizontal overflow.
- Existing ZZXPH0ZZ/ZZXPH1ZZ catalog unavailable states are not associated with inline help resources and must keep current behavior.

## Requirements

### Functional requirements

- **FR-001: The system MUST stop using MS SQL/EF Core as the source of truth for inline help content.
- **FR-002**: The system MUST transfer the current five inline help texts from `Database/Scripts/SeedInlineHelpItems.sql` to the standard `.NET` resource/localization mechanism.
- **FR-003**: The system MUST retain canonical help keys for UI/test diagnostics: `ChatTemplate.Title`, `ChatTemplate.DialogInitiator`, `ChatTemplate.SystemPrompt`, `ChatTemplate.SystemTemplates`, `ChatTemplate.UserTemplates`.
- **FR-003a**: Resource key for hint text MUST be built as `<HelpKey>.HelpText`, e.g. `ChatTemplate.Title.HelpText`; `data-inline-help-key` remains the canonical help key without `.HelpText`.
- **FR-004**: The system MUST display the help button only if localized help text is found, not empty after trim, and is not missing-resource fallback.
- **FR-005**: The system MUST NOT show the user a resource key, missing-resource marker, or an empty popover instead of a prompt.
- **FR-006**: Inline help text MUST render as plain text only; HTML/Markdown-like content must be displayed literally.
- **FR-007: UI pattern MUST remain the same: primary circular question button, Font Awesome question icon, Bootstrap popover with top placement, one-open-pover behavior and existing info styling.
- **FR-008**: The system MUST save and adapt the existing shared `_InlineHelpButton.cshtml` for resource-backed text; the new helper/component/service beyond this existing partial MUST NOT be added.
- **FR-009**: The system MUST delete DB-backed runtime dependencies: `InlineHelpItem` entity/DTO/result, `IInlineHelpCatalogService`, service registration, `ChatsController` hydration and `ChatTemplateEditorViewModel` inline help dictionary/load-failed state.
- **FR-010**: System MUST delete Database project artifacts for inline help: `dbo.InlineHelpItems`, `SeedInlineHelpItems.sql`, post-deploy include and `Database.sqlproj` entries.
- **FR-011**: The system MUST update or replace backend/UI tests so that migrated inline help is verified through resources, not through DB seed/setup.
- **FR-012**: The system MUST NOT add runtime enable/disable flags, owner/tenant/role-specific help rules or management UI for inline help.
- **FR-013**: The system MUST keep the current chat template create/edit/save validation and AI runtime behavior unchanged.

### Authorization and security

- **AUTH-001**: Inline help remains available only within the existing authenticated Portal page flow for a user who has passed the current Chat Templates authorization/owner checks.
- **AUTH-002**: No new POST/state-changing actions are added; the CSRF scope does not change.
- **AUTH-003: User/role operations and custom password handling are not added.
- **AUTH-004**: Resource-backed help text should not disclose secrets, connection strings, end-customer PII or owner-specific data.
- **AUTH-005**: Help text should be HTML-encoded/plain-text rendered to avoid XSS even if resource value contains markup-like characters.

### Data and models

- **Substances**: Persistent business entities for inline help no longer exist. Resource entries are localized UI copy, not business-managed data.
- **Changes to ApplicationDbContext/EF Core models**: remove inline help DbSet/configuration/model; no new EF models are added.
- **Source of business data**: Not applicable to inline help text. Existing chat template/page data continues to use MS SQL through existing models.
- **Business settings/tariffs/limits**: Nope. Inline help copy is not business-managed setting/tariff/limit; owner explicitly rejected runtime updates and ZZXPH1Z behavior.
- **File configuration**: Add only tracked resource files and standard localization setup needed for Portal resources; new secrets, external integrations, connection strings or `.env.example` variables are not required.

### Database and Database Project

- **Affected Database Project Objects**: delete `Database/dbo/Tables/InlineHelpItems.sql`; delete `Database/Scripts/SeedInlineHelpItems.sql`; delete include entries from `Database/Database.sqlproj`; delete include from `Database/dbo/PostDeployment/SeedSettings.sql`.
- **SQL security bindings**: SQL users/logins/server principals/role memberships are environment-specific and are not included in `Database.sqlproj`, DACPAC or schema sync.
- **Expected schema diff**: destructive removal of `dbo.InlineHelpItems` table, filtered unique index `UX_InlineHelpItems_Active_HelpKey`, lookup index `IX_InlineHelpItems_Active_Page_Element`, constraints and seed data.
- **Transfer/backfill/cleanup of data**: no transfer of user/operational data is required. Five current help texts migrate fromSeed in resources. Legacy DB rows are discarded by design because runtime editing/enablement is no longer required.
- **Risks of deleting/changing existing data**: only legacy inline help rows are deleted. Risk of custom rows accepted by ownerdecision to completely abandon DB storage; before remote schema sync, the operator must confirm that target DB does not needto preserve inline help rows.
- **Remote target database for sync**: standard development/test/release target DB used by Portal Database project schema sync; exact environment is selected by deployment owner at release time.
- **Checking plan after schema sync**: verify `OBJECT_ID(N'dbo.InlineHelpItems', N'U') IS NULL`; verify `SeedSettings.sql` no longer includes inline help seed; open `Chat Templates -> Create/Edit -> Template` and verify resource-backed help buttons; confirm environment-specific SQL users/logins/role memberships are absent from sync.

## Observations and errors

- **Logated events**: no routine logs required for successful inline help resource rendering. Optional safe warning/diagnostic for aggregate missing resource count is acceptable, but logs must not include arbitrary full help text.
- **Runtime service debug panel**: not used.
- **User errors**: missing resource fails closed by hiding that help button; no modal, banner or notification is shown for missing optional inline help.
- **Developer/operational errors**: build/test failures identify missing required resource coverage; optional structured diagnostics can include help key and culture, not full help text or PII.

## Criteria for success

### Measurable results

- **SC-001**: In 100% verified `Chat Templates -> Create/Edit -> Template` scenarios, five migrated help buttons are displayed and open the expected plain-text clues from resources.
- **SC-002**: In 100% checked missing-resource scenarios, the user does not see the resource key, empty popover or broken button; the affected button is hidden.
- **SC-003**: `Chat Templates -> Create/Edit -> Template` pages are loaded and stored in the current form without a `dbo.InlineHelpItems` table.
- **SC-004**: Deployment can remove legacy inline help storage without preserving inline help rows, while users still receive the same five help hints on the Create/Edit Template tab.
- **SC-005**: Inline help verification completes without any preloaded help records in the application database.
- **SC-006**: Desktop and mobile UI checks pass without overlapping labels/buttons/popovers or horizontal overflow.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`; because the Database project changes destructively, full solution/DB validation must use Visual Studio MSBuild with SSDT, for example `MSBuild.exe Portal.sln /restore:false`.
- **Backend checks**: delete/replace DB-backed `Portal.Tests/InlineHelp` coverage; add focused resource/missing-resource tests where practical forfive canonical keys, `<HelpKey>.HelpText` resource key mapping, plain-text/HTML-like values and no key leak behavior; perform source scan,production runtime references to `InlineHelpItems`, `InlineHelpCatalogService`, `SeedInlineHelpItems` and DB-backed inline helphydration.
- Playwright tests in `Portal.UiTests` for `Chat Templates -> Create/Edit -> Template`: five help buttons, exact resource-backedpopover texts, click/keyboard activation, form value preservation, desktop/mobile no-overlap, no DB seed/setup for inline help, andno creation/mutation of inline help DB schema/data. Tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
**Run UI tests**: check `GET http://localhost:64921/Chats`; if Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, run the dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB063"|Feature=FB063|InlineHelp, then stop the compose stack if it was raised just for the test.
- **Testing `.env.example`**: No new connections/integrations/secrets are added.
- **Database checks**: Visual Studio MSBuild/SSDT build for `Database.sqlproj` or full solution; schema compare/sync plan for dropping `dbo.InlineHelpItems`; post-sync `OBJECT_ID` check; confirm `Database.sqlproj` contains no environment-specific SQL users/logins/role memberships.
- **Feature Backlog closeout**: After successful checks, update only item `FB-063` to `docs/Feature-Backlog.md` on `[x]` and enablethis change to the final commit; if the item remains `[ ]`, specify the blocker and do not call the feature completed.

## Assumptions

- Initial/default resources use current English help texts because Portal UI copy is currently English and product targets the US market for MVP.
- The only current inline help targets are the five controls on `Chat Templates -> Create/Edit -> Template`: `Title`, `Dialog initiator`, `System Prompt`, `System Templates`, `User Templates`.
- Runtime DB editing, enable/disable flags and owner/tenant/role-specific help are intentionally not needed.
- Existing `_InlineHelpButton.cshtml` remains the only shared inline help rendering partial for this feature; broader helper/service abstraction can be introduced later if more pages adopt resource-backed help.
- Legacy `dbo.InlineHelpItems` data does not need to be preserved during schema sync.
- Resource-backed inline help should preserve existing visibility on both create and edit flows when rendered by the shared Chat Template editor partial.
