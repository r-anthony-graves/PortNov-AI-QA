# Feature specification: FIX-080 ActionsMenuButton menu polish

**Feature Branch**: `FIX-080-actions-menu-polish`
**Created.**: 2026-07-24  
**Status**: Draft  
**Input description**: “In Chat Templates Actions, MenuButton uses fadeInRight, which results in scrollbar; Edit and Delete are drawn with different elements and look uneven. Correct by fix process."

## Purpose and boundaries

- **Purpose of the user script**: make dropdown `ActionsMenuButton` in `Chat Templates` visually stable: without a temporary scrollbar when opened and with flat points ZZXPH2ZZ/ZZXPH3ZZ.Z
- **Outside the region**: New menu actions, new routes, delete confirmation semantics, new UI framework or frontend pipeline.
- **User roles affected**: Authorized user Portal, managing Chat Templates.
- **BRD compliance**: Supports MVP script management chat templates.
- **backlog correspondence**: associated with `ZFB-005: Configure chat template; follow-up to `FIX-079`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-080`, source owner screenshot/request 2026-07-24.
- **Git workflow**: Dedicated branch `FIX-080-actions-menu-polish` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: The fix removes the UI regression in the MVP core flow without the scope extension.

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: dropdown contains animation class `fadeInRight`, when opened can create transient scrollbar.`Edit` and `Delete` use different elements (Z`a` and `button` inside form), and CSS covers them.It is not the same, because of which the icons and the text are visually shifted.
- **Expected behaviour**: dropdown uses `fadeIn`; visible action rows use a single `ActionsMenuButton` item contract with the same element, icon slot, spacing, font and alignment.
- **Reproducibility**: always on `/Chats` when opening the menu in the Chat Templates bar, especially noticeable by the screenshot owner.
- **Influence on the user/business**: UI polish defect in a commonly used table; the action looks sloppy and can create an unpleasant scrollbar artifact.
- **Probable area of failure**: `Portal/Views/Shared/_ActionsMenuButton.cshtml` and `Portal/wwwroot/css/style.css`.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-080-actions-menu-polish.cs`, run filter `FullyQualifiedName~FIX_080_actions_menu_polish`; expected fail on `fadeInRight` and/or non-button/misaligned menu items.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: `Chat Templates` list (`/Chats`).
- **Shapes affected**: delete POST form inside shared dropdown; edit navigation will be saved as GET navigation.
- **Affected tables/lists**: `Actions` column in the Chat Templates list.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the owner explicitly indicated to replace `fadeInRight` with `fadeIn` and align ZZXPH2ZZ/ZZXPH3ZZ.
- **Selected and agreed decision**: `ActionsMenuButton` dropdown uses `animated fadeIn`; menu items render the same button controls, saving GET navigation for Edit and POST + confirmation for Delete.
- **UILib reference examples**: `UILib/menu.html` for trigger; existing `User settings` dropdown as Bootstrap reference.
- **Component style**: shared partial, Bootstrap dropdown, Font Awesome icons, common CSS.
- **Portal UI Conventions: `ActionsMenuButton` and shared confirmation dialog pattern are complied with.

## User scripts and check *(required)*

### Stable aligned actions menu (Priority: P1)

An authorized user opens the action menu in the Chat Templates bar and sees a flat menu without a temporary scrollbar.

**Why is this a priority?**: The defect is seen mainly in chat template management scenarios.

**Independent verification**: Playwright test opens `/Chats`, clicks `ActionsMenuButton`, checks animation class, role/tag/action items and alignment.

**Acceptance scenarios**:

1. **Dano.** Chat Templates, ** when** the user opens `ActionsMenuButton`, ** then** dropdown has `fadeIn` and no `fadeInRight`.
2. **Dano.** **When ** `Edit` and `Delete` are displayed, then ***** both visible item controls have the same element contract and aligned icon/text columns.
3. **Dano.** `Delete`, **When * the user clicks it, **then * the shared confirmation dialog opens without native confirm.

### Border cases

- For an item without an icon, text should not break layout.
- POST item without explicit confirmation must remain submit-safe.
- In a table with a narrow column, dropdown should not stretch the row.

## Requirements * (required)*

### Functional requirements

- **FR-001**: `ActionsMenuButton` dropdown MUST use `fadeIn`, not `fadeInRight`.
- **FR-002**: `Edit` and `Delete` visible menu controls MUST use the same item element/layout contract.
- **FR-003**: `Delete` MUST keep POST form, antiforgery token and shared confirmation dialog.
- **FR-004**: Menu items MUST NOT carry `btn-*` color classes.

### Authorization and security

- **AUTH-001**: The existing owner-scoped `Chats` authorization is retained.
- **AUTH-002**: state-changing `Delete` remains POST with antiforgery token.
- **AUTH-003: Identity APIs don't change.

### Data and models

- **Substances**: ChatTemplate only as an existing UI context.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL via EF Core.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings: not applicable; environment-specific SQL users/logins/role memberships not affected.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: No new runtime logs are required.
- **Runtime service debug panel**: Not used.
- **User errors**: Existing notifications/confirmation behavior is maintained.
- **Developer/operational errors**: Playwright screenshot/trace artifacts fix UI contract.

## Success criteria * (required)*

### Measurable results

- **SC-001**: `Portal.UiTests/FIX-080-actions-menu-polish.cs` drops before and after production fix.
- **SC-002**: The open menu does not contain class `fadeInRight` and contains `fadeIn`.
- **SC-003**: `Edit` and `Delete` use the same visible button controls, icons and labels align within 1px tolerance.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~Portal.Tests.Chats.ChatTemplate`.
- **UI checks**: `UILib/menu.html` reference; `Portal.UiTests/FIX-080-actions-menu-polish.cs`; adjacent `FIX-079` UI test.
- **Pre-fix UI Verification for Bugfix**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_080_actions_menu_polish`.
- **Post-fix UI Verification for Bugfix**: The same filter must pass; rerun adjacent `FullyQualifiedName~FIX_079_chat_template_actions_menu`.
- **Git branch/commit for bugfix**: `FIX-080-actions-menu-polish`; expected final commit `fix(FIX-080): actions-menu-polish`.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; if the Portal is not running, lift `docker compose -f Util/docker-compose.yml up --build -d`; stop only if the stack was raised for the test only.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: The Database Project is not affected.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Regression originated in `FIX-079` shared component implementation.
- Existing Bootstrap/INSPINIA dropdown JavaScript remains the source of open/close behavior.
- Owner wants no color changes for `Edit`/`Delete` icons/text.
