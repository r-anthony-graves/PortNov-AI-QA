# Fix specification: FIX-063 Chat link edit modal

**Feature Branch**: `FIX-063-chat-link-edit-modal`
**Created.**: 2026-07-08
**Status**: Complete
**Input description**: "Edit link needs to be remade and instead of the expanded area do it in a separate modal dialog, do it by fix process"

## Purpose and boundaries

- **Purpose of the user script**: The owner of the chat template edits the chat link through a separate modal dialog without revealing an additional row inside the Links table.
- **Outside the region**: Change controller actions, backend validation, routes, Database schema, tariffs/limits, Send Link/QR/regenerate/deactivate/delete flows, new frontend pipeline.
- **User roles affected**: Authorized owner of chat template.
- **BRD compliance**: `docs/Product.Name-BRD.md`, management of public links and chat configuration in Portal.
- **backlog correspondence**: associated with `docs/Feature-Backlog.md`, `ZFB-006: Chat Link Management'; it is a separate bugfix `FIX-063`.
- **Backlog closeout**: not applicable to Feature Backlog; `FB-006` is closed.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-063`, closed after pre/post UI trace, relevant tests, build/no-schema checks and commit.
- **Git workflow**: Dedicated branch `FIX-063-chat-link-edit-modal` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: It is included in the MVP as polish/defect fix the existing Links management flow without market expansion or compliance-scope.

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: The `Edit Link` button in `Chat Templates -> Edit chat -> Links` uses `data-toggle="collapse"` and reveals a separate table row `tr#edit-link-{id}` under the current link.
- **Expected behaviour**: The `Edit Link` button opens a separate Bootstrap/INSPINIA modal dialog `#edit-link-modal-{id}` with the edit form, and the inline expanded/collapse row is missing.
- **Reproducibility**: Always for existing chat links on Links tab.
- **Influence on the user/business**: The UI becomes less predictable, the table changes height, and the edit form is mixed with the rows of the list.
- **Probable area of failure**: Razor partial `Portal/Views/Chats/_LinksTab.cshtml`; JS `Portal/Views/Chats/_EditorScripts.cshtml` already works with the nearest `form` and should remain compatible.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-063-chat-link-edit-modal.cs`, filter `FullyQualifiedName~FIX_063_chat_link_edit_modal`, expected fail: Edit Link still has `data-toggle="collapse"` and target `#edit-link-{id}` instead of modal target; readiness URL `http://localhost:64921/Chats`.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: `Chat Templates -> Edit chat -> Links`.
- **Shapes affected**: existing `UpdateLink` form for each chat link.
- **Affected tables/lists**: chat links table Actions column.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: The owner chose the modal dialog instead of the expanded area.
- **Selected and agreed decision**: Bootstrap modal per link, opened by the existing `Edit Link` action button; preserve button icon/color and POST semantics.
- **UILib reference examples**: `UILib/modal_window.html` for modal structure/footer; `UILib/form_basic.html` for Bootstrap form grouping; `UILib/buttons.html` for existing icon+text buttons.
- **Component style**: existing Razor partial, Bootstrap grid/form-control/btn classes, Font Awesome icons, INSPINIA modal classes.
- **Portal UI Conventions**: follows `docs/Portal-UI-Conventions.md`; no native `alert`/`confirm`, destructive confirmation flows remain unchanged, notifications unchanged, tabs unchanged.

## User scripts and check *(required)*

### User Story 1 - Edit Link in modal dialog (Priority: P1)

As a chat template owner, I want to open link editing in a separate modal dialog so that the link list remains stable and the form is visually separated from the table.

**Why is this a priority?**: This is the owner’s only requirement and the main user defect.

**Independent verification**: Playwright opens the Links tab, presses `Edit Link`, checks the visible modal, saves the form through the existing action contract and no collapse row.

**Acceptance scenarios**:

1. **Dano.** saved chat template with active link, ** when** the user clicks `Edit Link`, **then** the visible modal dialog opens with the edit header of that link.
2. **Dano.** visible edit modal, **When ** the user checks the form, **then ** it has Display name, Mode, Openlimit, Password switch, New password and Save/Cancel actions with existing POST route and antiforgery token.
3. **Dano.** Links table, ** when ** the user presses `Edit Link`, ** then ** table row `tr#edit-link-{id}.collapse` is not used and the table does not reveal the inline edit area.

### Border cases

- Password protected link should show the password field after synchronizing the existing script.
- SingleUse mode must continue disabled behavior for Open limit through existing `syncLinkForm`.
- Inactive/limit reached link remains editable as before fix; Send Link/QR disabled behavior does not change.

## Requirements * (required)*

### Functional requirements

- **FR-001**: `Edit Link` action button MUST open Bootstrap modal via `data-toggle="modal"` and stable `data-target="#edit-link-modal-{linkId}"`.
- **FR-002**: Inline expanded/collapse edit table row `tr#edit-link-{linkId}` MUST be removed from Links table markup.
- **FR-003**: Modal form MUST send existing POST `UpdateLink` route with antiforgery token and the same field names: `ChatLinkServerId`, `DisplayName`, `UsageMode`, `OpenLimit`, Z`PasswordProtected`, Z`Password`.
- **FR-004**: Existing icon/color for `Edit Link` button MUST be retained.
- **FR-005**: Existing password switch UI and dynamic password/open-limit behavior MUST be saved without a new JS framework.

### Authorization and security

- **AUTH-001**: Access remains the current owner-scoped Chat Templates authorization.
- **AUTH-002**: state-changing update remains POST with antiforgery token and existing server-side validation.
- **AUTH-003**: User/role transactions do not change.

### Data and models

- **Substances**: `ChatLink`, `ChatTemplate` only as existing data rendered by view.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL with EF Core Existing Context.
- **Business settings/tariffs/limits**: No change.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: not applicable; SQL users/logins/server principals/role memberships not added.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It doesn't apply.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: No new server/runtime events are added.
- **Runtime service debug panel**: not used.
- **User errors**: existing UpdateLink validation/TempData behavior unchanged.
- **Developer/operational errors**: Playwright failure and existing server logs.

## Success criteria * (required)*

### Measurable results

- **SC-001**: Playwright regression `FIX_063_chat_link_edit_modal` fails before production fix and passes after fix.
- **SC-002**: Clicking `Edit Link` opens visible modal and no longer reveals an inline table row.
- **SC-003**: Relevant backend tests/build pass without Database/env/schema changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --artifacts-path "$env:TEMP\Portal-FIX-063-build-artifacts"` for app-only Razor change.
- **Backend checks**: focused `Portal.Tests` ChatLink/QR tests covering existing link behavior; no new backend branch expected.
- **UI checks**: add `Portal.UiTests/FIX-063-chat-link-edit-modal.cs`; update adjacent UI tests if the selector contract changes from collapse to modal; verify `UILib/modal_window.html`, desktop/modal visible, no inline expanded row.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_063_chat_link_edit_modal`.
- **Post-fix UI Verification for Bugfix**: same test must pass after fix; adjacent Links UI tests run where compatible with current working tree.
- **Git branch/commit for bugfix**: work on `FIX-063-chat-link-edit-modal`; final commit `fix(FIX-063): chat-link-edit-modal`.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; if not running, use `docker compose -f Util/docker-compose.yml up --build -d`; tests must use `UiBrowserLauncher`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no Database changes; verify no Database files in diff.
- **Feature Backlog Closeout: Not applicable.

## Assumptions

- Existing Bootstrap modal plugin is already loaded in Portal layout.
- Existing `syncLinkForm` behavior works for forms inside hidden modals because it scopes to closest `form`.
- Existing dirty local changes in `_LinksTab.cshtml` outside Edit Link color/label scope are preserved and not treated as part of FIX-063 unless owner later requests otherwise.
