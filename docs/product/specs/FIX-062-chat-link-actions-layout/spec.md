# FIX-062 Chat link actions layout

**Feature Branch**: `FIX-062-chat-link-actions-layout`  
**Created.**: 2026-07-08  
**Status**: Complete  
**Input description**: "On the Chat Templates page -> Edit chat -> Links in the Actions button link list you need toPlace in 2 columns of 3 buttons in each. Send Link, Create QR, Edit Link, Regenerate, PauseActivity, Delete Link. The width of all buttons should be the same. Leave the icons and button color as is.

## Purpose and boundaries

- **Purpose of the user script**: Make actions for each chat link line scanable and equally readable without changing behavior.
- **Outside the region**: New actions, changing routes, changing send/QR/edit/regenerate/pause/delete behavior, new UI framework, changing the backend/domain model, Database schema, quotas or ChatWebApp runtime.
- **User roles affected**: Authorized owner of chat template.
- **BRD compliance**: `docs/Product.Name-BRD.md`, owner-facing chat link management.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-006: Chat link management; additional link to 'ZFB-062: QR code for chat link'.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-062`, status open to pre/post UI trace, tests, build/no-schema checks and commit.
- **Git workflow**: Dedicated branch `FIX-062-chat-link-actions-layout` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: The patch increases the usability of the existing Links tab MVP and does not extend the product scope.

## Current defect

- **Observable behavior**: In the `Chat Templates -> Edit chat -> Links` table, the `Actions` column shows six compact icon-only buttons in a row.
- **Expected behavior**: actions should be grouped into 2 columns of 3 buttons, each button should have a signature:`Send Link`, `Create QR`, `Edit Link`, `Regenerate`, `Pause Activity`, `Delete Link`; the width of all buttons in the group must be the same.
- **Reproducibility**: Always for a chat template that has at least one link row.
- **Influence on the user/business**: Owner-facing usability defect; actions are harder to distinguish, especially when QR action is added.
- **Probable area of failure**: Razor partial `Portal/Views/Chats/_LinksTab.cshtml` and local CSS styles in `Portal/wwwroot/css/style.css`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-062-chat-link-actions-layout.cs`, filter `FullyQualifiedName~FIX_062_chat_link_actions_layout`, expected fail: actions do not have 6 labeled equal-width buttons arranged as 2 columns x 3 rows.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates -> Edit chat -> Links`.
- **Shapes affected**: existing inline POST forms for regenerate, activate/deactivate and delete remain in place.
- **Affected tables/lists**: chat links table Actions column.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; owner explicitly requested 2 columns x 3 buttons.
- **Selected and agreed decision**: local action grid inside Actions cell with equal-width buttons and existing button colors/icons.
- **UILib reference examples**: `UILib/buttons.html` for icon+text buttons and grouped action button sizing; `UILib/table_basic.html` is covered by existing table pattern and no new table framework is introduced.
- **Component style**: existing `_Layout`, `_EditorTabs`, ibox, Bootstrap table, Font Awesome icons and `btn btn-*-btn-xs` classes remain.
- **Portal UI Conventions**: existing tabs are unchanged; destructive forms continue to use shared `data-confirm-*` confirmation dialog; notifications are unchanged.

## User scenarios and verification

### User Story 1 - Readable Actions (Priority: P1)

As a chat template owner, I can scan and choose link actions by label instead of guessing from icons.

**Why is this a priority?**: the request is specifically about improving the primary action area in the Links list.

**Independent verification**: open `Chat Templates -> Edit chat -> Links` with an active random link and inspect the Actions cell.

**Acceptance scenarios**:

1. **Dano.** chat template with an active random link, ** when** owner opens Links tab, **then** the Actions cell contains six buttons labeled `Send Link`, `Create QR`, `Edit Link`, `Regenerate`, `Pause Activity`, `Delete Link`.
2. **Dano.** The Actions cell is rendered, buttons are arranged as 2 columns x 3 rows and all six visible button boxes have the same width.
3. **Dano.** the action grid, ** when** owner inspects ZZXPH0Z semantics, **then** existing icons and button color classes are preserved for each action.

### Border cases

- Inactive link still shows the same grid; pause slot uses the existing activate/play behavior if the link is inactive, while this fix labels the active-link path required by owner request as `Pause Activity`.
- Disabled QR or regenerate actions keep disabled state and equal width.
- Confirm dialog data attributes for regenerate/pause/delete remain attached to the actionable buttons.

## Requirements

### Functional requirements

- **FR-001: Actions cell for each link MUST render a local 2-column grid containing six action buttons.
- **FR-002**: Buttons MUST display labels `Send Link`, `Create QR`, `Edit Link`, `Regenerate`, `Pause Activity`, `Delete Link`.
- **FR-003**: All six action buttons in one grid MUST have the same rendered width.
- **FR-004**: Existing Font Awesome icons and Bootstrap color classes for each action MUST be preserved.
- **FR-005: Existing modal, collapse, confirmation and form submit behavior MUST remain unchanged.

### Authorization and security

- **AUTH-001**: Existing owner authorization for Links tab and link actions remains unchanged.
- **AUTH-002**: Existing POST actions keep antiforgery tokens and server-side validation.
- **AUTH-003**: No Identity user/role changes.

### Data and models

- **Substances**: existing `ChatTemplate`, `ChatLink`, `LinkSendAttempt`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL data through EF Core.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: Not applicable; users/logins/server principals/role memberships are not added.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: No new developments.
- **Runtime service debug panel**: not used.
- **User errors**: existing validation/notification/confirmation behavior remains.
- **Developer/operational errors**: UI regression failure captures layout diagnostics in Playwright assertion output.

## Criteria for success

### Measurable results

- **SC-001**: `FIX_062_chat_link_actions_layout` UI regression passes after the fix.
- **SC-002**: Playwright layout check confirms 2 columns x 3 rows and equal button widths within tolerance.
- **SC-003**: `dotnet build Portal/Portal.csproj --no-restore` passes; no Database/env/schema changes are introduced.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: focused existing `Portal.Tests` ChatLink tests where available; no backend logic is changed.
- **UI checks**: add `Portal.UiTests/FIX-062-chat-link-actions-layout.cs`; verify `UILib/buttons.html` icon+text button style; desktop layout and mobile no-overlap/no-horizontal-overflow.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_062_chat_link_actions_layout`; expected fail/diagnostic before production change.
- **Post-fix UI Verification for Bugfix**: same filter must pass after Razor/CSS change.
- **Git branch/commit for bugfix**: work is on `FIX-062-chat-link-actions-layout`; final commit message `fix(FIX-062): chat-link-actions-layout`.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; if not running, use `docker compose -f Util/docker-compose.yml up --build -d`, wait for `/Chats`, run UI filter, then stop compose if it was started only for the test.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Not applicable; no Database project changes.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Owner request applies to the active-link Actions layout; inactive activate/play path may keep existing behavior and color but should remain within the equal-width grid.
- Existing tiny button size can be widened locally for label readability while keeping original button color classes.
- This is a view/CSS-only usability fix; no new logging or data contracts are needed.
