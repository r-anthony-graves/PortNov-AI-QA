# FIX-058: Priority inline help items for Template tab

**Feature Branch**: `FIX-058-template-inline-help-items`  
**Created.**: 2026-07-06  
**Status**: Draft  
**Input description**: "Priority do in the same style as now done for the title, do in the fix process"

## Purpose and boundaries

- **Purpose of the user script**: Portal user sees short inline help tips from key controls tabs `Edit Chat -> Template` without leaving the form and without reading the constant explanatory text.
- **Outside the region**: New hint management pages, new UI framework, changing popover/button visual pattern, changing ChatWebApp/runtime prompt behavior, new tables or EF migrations.
- **User roles affected**: Authorized Portal user editing Chat Templates.
- **BRD compliance**: `docs/Product.Name-BRD.md`, sections 5.2.1 and 6.2 US-003; hints reduce friction settings chat template.
- **backlog correspondence**: associated with `docs/Feature-Backlog.md` item `FB-061` and adjacent `FB-060`.
- **Backlog closeout: not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-058`, status open; source - owner review `Edit Chat -> Template`.
- **Git workflow**: Dedicated branch `FIX-058-template-inline-help-items` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: It is included in MVP as usability polish for setting up AI chat in the US market; out-of-scope BRD items are not affected.

## Current defect

- **Observable behavior**: After FB-061 inline help button is available only in `Title`; priority elements `Dialog initiator`, `System Prompt`, `System Templates` and `User Templates` do not have inline prompts.
- **Expected behaviour**: These four elements receive the same DB-backed inline help buttons/popovers as the current `Title`.
- **Reproducibility**: always on `/Chats/Create` and `/Chats/Edit/{id}` with active DB rows for new help keys only.
- **Influence on the user/business**: The user is less aware of key behavior settings and prompt templates.
- **Probable area of failure**: `Database/Scripts/SeedInlineHelpItems.sql`, `Portal/Models/InlineHelp/InlineHelpModels.cs`, `Portal/Views/Chats/_Editor.cshtml`, UI test coverage.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-058-template-inline-help-items.cs`, filter `FullyQualifiedName~FIX_058_template_inline_help_items`; expected fail to production change without `[data-inline-help-key='ChatTemplate.DialogInitiator']`, `ChatTemplate.SystemPrompt`, `ChatTemplate.SystemTemplates`, `ChatTemplate.UserTemplates`.

## UI, navigation and coordination

- **Pages affected**: `/Chats/Create`, `/Chats/Edit/{id}`, tab `Template`.
- **Shapes affected**: `Template settings` and System Prompt/templates area.
- **Affected tables/lists**: The `User Templates` list receives a help button near the label, the list itself does not change.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the owner explicitly requested the same style as the `Title`.
- **Selected and agreed decision**: reuse `_InlineHelpButton`, `.inline-help-label-row`, `btn btn-primary btn-circle inline-help-button`, top info popover.
- **UILib reference examples**: already agreed FB-061 references: `UILib/buttons.html`, `UILib/notifications.html`, `UILib/form_basic.html`, `UILib/tabs.html`, `UILib/tabs_panels.html`.
- **Component style**: existing Razor partial, Bootstrap/INSPINIA classes and Font Awesome question icon; no new dependency.
- **Portal UI Conventions**: tabs remain current chat template pattern; confirmation dialog/notifications not applicable.

## User scenarios and verification

### User history 1 - See help on priority Template controls (Priority: P1)

The user opens Template tab and sees small question buttons next to `Dialog initiator`, `System Prompt`, `System Templates` and `User Templates`.

**Why is this a priority?**: These controls set the start of the dialogue, AI behavior and prompt reuse workflow.

**Independent verification**: Open `/Chats/Edit/{id}` and assert four new help buttons exist with primary/circle styling and accessible labels.

**Acceptance scenarios**:

1. **Dano.** active DB rows for four priority help keys, ** when ** Template tab is loaded, ** then ***** next to each target label, a help button is displayed.
2. **Dano.** mobile/desktop viewport, **When ** Template tab is loaded, **then ** new buttons do not cause horizontal overflow or label/control overlap.

### User Story 2 - Read DB-backed texts (Priority: P1)

User clicks each priority help button and reads a concise plain-text popover.

**Why is this a priority?**: The value of inline help appears only when you open the hint.

**Independent verification**: click each new button and assert exact text from DB seed.

**Acceptance scenarios**:

1. **Dano.** help button visible, ** when** user clicks it, ** then** opens the same top info popover pattern.
2. **Dano.** stored text contains plain text, ** when * popover opens, ** then * text is shown from DB and does not modify form values.

### Border cases

- Missing/inactive item hides that specific button without blocking the form.
- Long labels/buttons wrap without horizontal overflow.
- Multiple inline help buttons do not leave overlapping popovers open.
- Help text remains plain text only.

## Requirements

### Functional requirements

- **FR-001**: System MUST add active DB seed rows for `ChatTemplate.DialogInitiator`, `ChatTemplate.SystemPrompt`, `ChatTemplate.SystemTemplates` and `ChatTemplate.UserTemplates`.
- **FR-002**: System MUST render those items through existing `_InlineHelpButton` and existing popover JavaScript/CSS.
- **FR-003**: Help texts MUST be stored in `Database/Scripts/SeedInlineHelpItems.sql`, not hardcoded in Razor/JS.
- **FR-004**: Existing `ChatTemplate.Title` inline help behavior MUST remain unchanged.
- **FR-005**: Form values, selected tab and prompt template actions MUST NOT change when a help popover opens/closes.

### Authorization and security

- **AUTH-001**: Help buttons remain visible only on authenticated Portal pages through existing page authorization.
- **AUTH-002**: No new POST/state-changing action is added.
- **AUTH-003**: Help text is plain text; no HTML/Markdown execution.

### Data and models

- **Substances**: existing `InlineHelpItem`.
- **Changes to ApplicationDbContext/EF Core models**: No schema mapping changes; add constants only.
- **Source of business data**: MS SQL via existing `dbo.InlineHelpItems`.
- **Business settings/tariffs/limits**: inline help content remains DB-backed business-managed UI content.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: `Database/Scripts/SeedInlineHelpItems.sql` only; no table/index/constraint changes.
- **SQL security bindings**: SQL users/logins/server principals/role memberships are not added.
- **Expected schema diff**: no schema diff; seed data adds/updates four rows.
- **Transfer/backfill/cleanup of data**: MERGE seed updates by `HelpKey`.
- **Risks of deleting/changing existing data**: low; no delete; existing title row remains.
- **Remote target database for sync**: same development/test target as FB-061.
- **Checking plan after schema sync**: verify five active rows for `PageKey='Chats.Template'`, including existing title and four FIX-058 keys.

## Observations and errors

- **Logated events**: existing `InlineHelpCatalogService` logs page key and count; no full help text logging.
- **Runtime service debug panel**: not used.
- **User errors**: missing catalog item fails closed by hiding a button.
- **Developer/operational errors**: invalid/blank items skipped by existing service diagnostics.

## Criteria for success

### Measurable results

- **SC-001**: All four priority help buttons render on checked Template edit scenario when active DB rows exist.
- **SC-002**: Each popover opens with exact DB seed text and existing info styling.
- **SC-003**: Existing `Title` inline help UI still works.
- **SC-004**: Relevant backend tests, app build and post-fix UI trace pass or blockers are recorded.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB061"|FIX058|InlineHelp"`.
- **UI checks**: `Portal.UiTests/FIX-058-template-inline-help-items.cs` via `UiBrowserLauncher`; desktop create/edit coverage and popover text checks.
- **Pre-fix UI Verification for Bugfix**: run same FIX-058 UI filter before production changes and record fail/diagnostic in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: rerun same filter after implementation and record pass in `quickstart.md`.
- **Git branch/commit for bugfix**: final commit on `FIX-058-template-inline-help-items`, message `fix(FIX-058): template-inline-help-items`.
- **Launching UI tests**: check `http://localhost:64921/Chats`, start compose if needed, run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_058_template_inline_help_items`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema change; verify seed rows and no SQL security bindings. SSDT build recommended if validating Database project.
- **Feature Backlog Closeout: Not applicable.

## Assumptions

- “Priority” means the four items proposed and accepted by the owner: `Dialog initiator`, `System Prompt`, `System Templates`, `User Templates`.
- The existing `Title` help item stays as-is.
- Create/Edit share the same `_Editor.cshtml`, so one implementation covers both.
