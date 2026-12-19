# Feature specification: Inline help for Portal elements

> **DEPRECATED/superseded**: The DB-backed approach of this specification is outdated after `FB-063`.
> Do not use `dbo.InlineHelpItems`, seed, EF entity, catalog service or controller hydration as the basis for new tasks.
> The current canonical approach is described in `specs/inline-help.md` and `specs/FB-063-inline-help-resources/`.
> Only historical UI contexts can be used in this folder; storage/runtime contract is replaced by resource-backed implementation.

**Feature Branch**: `FB-061-inline-help`
**Created.**: 2026-07-04
**Status**: Draft
**Input description**: You need to implement an inline help system that shows small hintsWhen the user presses the button in the interface, the button should be implemented as a circle button, take an example from UILib/buttons.html->.btn-circle but you need to make it less by 30% icon - question mark, color - primary when pressed you need to showpopover example - UILib/notifications.html -> Popover on top and style make as alert info on the same page text hints shouldstored in the database together with information about the element to which it refers as the first element with the prompt you needTitle - This title will be shown to the client at the top of chat window.

## Purpose and boundaries

- **Purpose of the user script**: A Portal user receives a short contextual prompt right next to the field or control without leaving the current page or overloading the form with constant explanatory text.
- **Outside the region**: separate help content management page, role-based editor for hints, multi-language/localization UI,guided tours/onboarding overlays, help search/FAQ, tips in ChatWebApp client UI, change AI runtime prompt contract, newfrontend framework or build pipeline.
- **User roles affected**: Authorized Portal user working with `Chat Templates`; help content is a shared DB-backed catalog data and is not edited by the user within FB-061.
- **BRD compliance**: `docs/Product.Name-BRD.md`, sections 5.2.1 "Basic parameters" and 6.2 US-003. The feature helps the user understand the purpose of the `Title` field when setting up a chat without changing the business behavior of creating a chat.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-061: Inline help tips for Portal elements'.
- **Backlog closeout**: After successful implementation and validation, item `FB-061` in `docs/Feature-Backlog.md` should be updated from `[ ]` on`[x]` until final commit; if the implementation is blocked, the item remains open and the blocker is recorded in the final report.
- **Bug Backlog Compliance**: Not applicable, it's a backlog feature.
- **Git workflow**: current feature branch `FB-061-inline-help`.
- **MVP/US market/out-of-scope check**: The feature enters MVP and the U.S. market because it reduces friction of AI chat settings for business users. Out-of-scope BRD items are not affected.

## Clarifications

### Session 2026-07-04

- Q: In what format should inline help prompts be stored and displayed? A: Plain text only; DB text renders as text content without HTML or Markdown formatting.

## UI, navigation and coordination

- **Pages affected**: existing `Chat Templates -> Template` on `/Chats/Create` and `/Chats/Edit/{id}`.
- **Shapes affected**: `Template settings`, first connection to the `Title` field.
- **Affected tables/lists**: There are no user tables/lists.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope. Ficha stays inside the existing Portal pages and forms.
- **UI alternatives that require harmonization: no; the owner explicitly specified control style, icon, color, popover ZZXPH0Zand the first target element. Inline placement is fixed next to the label/control target element to promptIt was seen as a help for this field.
- **Selected and agreed decision**: Active prompt elements display a small primary circle buttonQuestion icon. Basic reference - `UILib/buttons.html` -> `.btn-circle`; button should be 30% smaller than standard `.btn-circle`width/height. When click/focus activation opens clickable popover at reference `UILib/notifications.html` -> `Popover on top`, placedon top of the button and stylized as `alert alert-info` from the same page. For the first release, the button appears next to the label.`Title` in `Chat Templates -> Template settings`; popover text: `This title will be shown to the client at the top of chat window.`
- **UILib reference examples**: verified by `UILib/buttons.html` for `.btn-circle` and primary button styling, `UILib/notifications.html` for `Popover on top` and`alert alert-info`, `UILib/form_basic.html` for label/control grouping, ZZXPH6ZZ/ZZXPH7ZZ for preserving existing Chat Template tab behavior.
- **Component style**: use existing `_Layout.cshtml`, `_Navigation.cshtml`, `_TopNavbar.cshtml`, chat template editor partials, Bootstrap/INSPINIA`form-group`, `label`, `btn`, `popover`, `alert-info`, and Font Awesome question icon. Do not add a new icon package orfrontend pipeline.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` is complied with. Tabs remain current template editor pattern; confirmationdialog and operation notifications are not applicable to read-only help popovers; no native ZZXPH1ZZ/ZZXPH2ZZ is introduced.

## User scenarios and verification

### User Story 1 - See available inline prompt next to the field (Priority: P1)

The authorized user opens the `Chat Templates -> Template settings` and sees the compact help button next to the `Title` without losing the current form layout.

**Why is this a priority?**: Without an explicit button, the user will not know that the field has contextual help.

**Independent verification**: open the create/edit screen, search for `Title`, check for a small primary circle question button next to label/control and no layout overlap.

**Acceptance scenarios**:

1. **Dano.** The user opened `/Chats/Create` or `/Chats/Edit/{id}`, ** when ** `Template settings` is displayed, ** then ** next to `Title` there is a primary circle help button with the question icon.
2. **Dano.** The standard `.btn-circle` from `UILib/buttons.html`, ** when** the help button is displayed, **then** its visual size is 30% smaller in width/height than the standard circle button and it retains the circular shape.
3. **Dano.** desktop or mobile viewport, ** when ** page is loaded, ** then ** `Title`, validation area and help button do not overlap adjacent elements and do not cause horizontal overflow.

---

### User Story 2 - Open the tap prompt (Priority: P1)

The user presses the help button and receives a short hint from the top of the button in the style of info alert.

**Why is this a priority?**: The main value of the feature is to show an explanation only at the request of the user, keeping the form compact.

**Independent verification**: click help button from `Title`, check text, placement and info styling; close popover and verify form values remain unchanged.

**Acceptance scenarios**:

1. **Dano.** The `Title` help button is visible, ** when** the user presses the button, **then** popover appears on top of the button in the style of `alert alert-info`.
2. **Dano.** popover is open, ** when ** the user reads the text ** then ** he sees exactly: `This title will be shown to the client at the top of chat window.`
3. **Dano.** popover is open, ** when the user re-presses the button, clicks off popover or uses keyboard dismissal where supported, **then** popover closes without changing the shape values.
4. **Dano.** **When ** help button gets focus and is activated with Enter/Space, **then ** popover opens with the same text and remains reachable/readable.

---

### User Story 3 - Get clues from the database (Priority: P1)

Portal displays help buttons only for active DB-backed help items, where target element metadata and help text are saved.

**Why is this a priority?**: Help content should be managed as application data, not hardcode text in Razor.

**Independent verification**: Check that initial DB seed/row for `ChatTemplate.Title` produces the button/text, inactive/missing row hides the button, and text changes through DB data are reflected without code text changes.

**Acceptance scenarios**:

1. **Dano.** In the database there is an active help item for `ChatTemplate.Title`, ** when** the `Chat Templates -> Template settings` page loads, ** then** the system displays the help button and popover text from DB.
2. **Dano.** help item for an item is missing or inactive, ** when** the page loads, **then** for that item the help button does not appear and the form remains usable.
3. **Dano.** help item contains target metadata for page, form and element, ** when** backend hydrates inline help,**The item is linked only to the relevant item and does not appear on unrelated controls.

### Border cases

- Inline help catalog unavailable: the page remains usable, and help buttons for unloaded prompts are hidden or show non-blocking unavailable state without blocking chat template saving.
- Help text blank/whitespace-only in database seed or management data: item is ignored or rejected by validation; empty popover is not shown.
- Popover remains readable, wraps text inside bounded width and does not clip outside mobile viewport.
- Multiple help items on one page in future: only one popover should be open at a time, or opening a new one should not create overlapping unreadable popovers.
- Repeated click/open/close cycles do not duplicate DOM popover instances or change form values.
- Help text is rendered only as safe plain text; scripts, HTML and Markdown formatting must not execute or render as markup.

## Requirements

### Functional requirements

- **FR-001: The system MUST support DB-backed inline help catalog with active help items tied to specific Portal UI elements.
- **FR-002**: Each help item MUST include stable element metadata sufficient to identify the target page/form/element, a display label or element key, help text, active state and audit timestamps.
- **FR-003**: SHOULD render help button only for elements that have an active help item available for the current page/context.
- **FR-004**: Help button MUST use circle button pattern from `UILib/buttons.html` -> `.btn-circle`, be primary color, contain Font Awesome question icon, and be 30% smaller than standard `.btn-circle`.
- **FR-005**: Help button MUST have available name/label that identifies it as help for the target element.
- **FR-006: Clicking or keyboard-activating help button MUST show a popover above the button using the `Popover on top` behavior from `UILib/notifications.html`.
- **FR-007**: Popover body MUST use visual styling equivalent to `alert alert-info` from `UILib/notifications.html`.
- **FR-008**: Help popover MUST display help text stored in the database, not hardcoded copy in Razor/JavaScript.
- **FR-009**: For FB-061 initial scope, system MUST provide help item for `Chat Templates -> Template settings -> Title` with text `This title will be shown to the client at the top of chat window.`
- **FR-010**: If help catalog hydration fails, the target form MUST remain usable and existing chat template create/edit behavior must not be blocked.
- **FR-011**: Help popover open/close behavior DOES NOT modify form field values, validation state, current selected tabs or unsaved chat template edits.
- **FR-012: Inline help MUST work on desktop and mobile viewports without overlap, clipped text or horizontal overflow.
- **FR-013**: Help content MUST render as plain text only; stored HTML or Markdown-like characters are displayed as text and never executed or interpreted as markup.
- **FR-014**: Runtime AI chat behavior and ChatWebApp UI MUST NOT change as part of FB-061.

### Authorization and security

- **AUTH-001**: Inline help in authenticated Portal pages is visible only to users who can access those pages through existing ASP.NET Core Identity authorization.
- **AUTH-002**: FB-061 does not add user state-changing actions; if a future management UI is added, it must use Identity roles/policies, antiforgery and server-side validation in a separate feature.
- **AUTH-003**: Help catalog read operations must not expose hidden pages or authorization-protected feature metadata to users who cannot access the corresponding Portal page.
- **AUTH-004**: Help text and element metadata must not include secrets, credentials or unnecessary personal data.
- **AUTH-005**: Logs must not include full arbitrary help text if that text may later become business-managed content; log stable identifiers and counts instead.

### Data and models

- **Substances**: new inline help item entity with stable key, page/context key, form/section key, element key, element label, plain-text help text, placement, active state, display order and audit timestamps.
- **Changes to ApplicationDbContext/EF Core models**: add model/DbSet/configuration for inline help items; no changes to `ChatTemplate` persistence are required.
- **Source of business data**: MS SQL via EF Core Runtime Access.
- **Business settings/tariffs/limits**: inline help catalog is business-managed UI content and must be stored in the shared MS SQL database, not YAML/JSON/static configuration files.
- **File configuration**: No new environment variables, secrets or `.env.example` entries are required.

### Database and Database Project

- **Affected Database Project Objects**: add an inline help catalog, working name `dbo.InlineHelpItems`, with columns for`Id`, stable `HelpKey`, `PageKey`, nullable `SectionKey`, `ElementKey`, `ElementLabel`, plain-text `HelpText`, `Placement`, ZZXPH9Z,`DisplayOrder`, `CreatedUtc`, `UpdatedUtc`, optional `DeletedUtc` and `RowVersion`; add required value constraints and indexes foractive page/element lookup.
- **SQL security bindings**: SQL users/logins/server principals/role memberships are environment-specific and are not included in `Database.sqlproj`, DACPAC or schema compare/sync.
- **Expected schema diff**: additive table/index/constraint changes for inline help catalog plus post-deploy or seed script entry for first `ChatTemplate.Title` help item; existing `ChatTemplates`, `SystemPromptTemplates` and `UserPromptTemplates` schema do not change.
- **Transfer/backfill/cleanup of data**: Backfill existing chat templates are not required. Initial seed inserts or merges only the requested `ChatTemplate.Title` help item.
- **Risks of deleting/changing existing data**: The feature adds new catalog data and read-only UI behavior without rewriting existing chat templates or sessions.
- **Remote target database for sync**: development/test MS SQL target the current Portal/compose environment; for release, the agreed remote target database of the project.
- Checking plan after schema sync: check presence of new table, constraints and indexes; verify seed row for`ChatTemplate.Title`; verify inactive/missing item does not render a button; confirm environment-specific SQL users/logins/role memberships areabsent from Database sync.

## Observations and errors

- **Logated events**: inline help catalog load success/failure with page key and item count, missing/duplicate help key diagnostics, popover initialization errors, safe client-side initialization failure where diagnosable; no full help text or secrets in logs.
- **Runtime service debug panel**: not used.
- **User errors**: help catalog errors should not interrupt the user; if a popover cannot open, the form remains editable and no blocking modal/banner is shown.
- **Developer/operational errors**: DB lookup failures, invalid inactive/blank content and duplicate active element keys are logged through Serilog with safe identifiers and correlation context.

## Criteria for success

### Measurable results

- **SC-001**: In 100% of checked create/edit `Chat Templates -> Template settings` scenarios, `Title` displays a small primary circle question button when its active DB help item exists.
- **SC-002**: User can open and read the `Title` help text in under 2 seconds after clicking the button.
- **SC-003**: In 100% of checked Cancel/close/reopen scenarios, opening or closing inline help leaves all form field values unchanged.
- **SC-004**: In 100% of checked DB catalog scenarios, active help item renders the button/text and inactive or missing help item does not render the button.
- **SC-005**: Desktop and mobile UI checks pass without overlapping controls, horizontal overflow or clipped popover text.
- **SC-006**: Existing chat template create/edit/save flow remains usable when inline help data is unavailable.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`; if a full solution or `Database.sqlproj` is tested, use Visual Studio MSBuild with an SSDT, such as `MSBuild.exe Portal.sln /restore:false`, because `dotnet build Portal.sln` is not a valid full-solution `.sqlproj`.
- **Backend checks**: add `Portal.Tests` with filter `FB061` for inline help catalog lookup by page/element, active/inactive filtering,required text validation, duplicate active key handling, plain-text rendering contract and logging redaction.
- **UI checks**: add feature-specific Playwright tests to `Portal.UiTests/FB-061-inline-help.cs`: `Title` help button exists on create/edit, buttonis primary/circle/smaller than `.btn-circle` reference contract where testable, click/keyboard opens top info popover, exact text is shownclose leaves form values unchanged, inactive/missing help hides button, desktop/mobile no overlap. Tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
- **Pre-fix UI Verification for Bugfix**: It doesn't apply.
- **Post-fix UI Verification for Bugfix**: It doesn't apply.
- **Git branch/commit for bugfix**: It doesn't apply.
- **Run UI tests**: check `GET http://localhost:64921/Chats`; if Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, run the dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettingsZ --filter "FullyQualifiedName~FB061"|Feature=FB061′′, then stop the compose stack if it was raised just for the test.
- **Testing `.env.example`**: No new connections/integrations/secrets are added.
- **Database checks**: Visual Studio MSBuild/SSDT build for `Database.sqlproj` or full solution, schema compare/sync plan for additive inline help table and seed data, post-sync SELECT for `ChatTemplate.Title`, confirmation that environment-specific SQL users/logins/role memberships are not included.
- **Feature Backlog closeout**: After successful checks, update only item `FB-061` to `docs/Feature-Backlog.md` on `[x]` and enablethis change to the final commit; if the item remains `[ ]`, specify the blocker and do not call the feature completed.

## Assumptions

- Inline help button for a field is placed next to the field label/control, because owner requested inline help tied to a UI element and the first target is `Chat Template -> Title`.
- Help content is global/business-managed Portal UI content in this feature; user-specific or role-specific help text is outside FB-061.
- The first help text is English exactly as requested because it explains an English UI field label in the current Portal screen.
- Help text is plain text only; any HTML or Markdown-like characters stored in DB must be displayed literally.
- Initial help content can be delivered through a Database seed/post-deploy script or equivalent DB-backed catalog initialization during implementation; runtime source of truth remains MS SQL.
- Future help items can reuse the same DB-backed catalog and UI pattern, but FB-061 implementation is accepted with only `ChatTemplate.Title` as the first enabled item.
