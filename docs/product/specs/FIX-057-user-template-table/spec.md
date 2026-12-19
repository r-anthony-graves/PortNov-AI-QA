# FIX-057: User Templates list as row-delete table

**Feature Branch**: `FIX-057-user-template-table`  
**Created**: 2026-07-06  
**Status**: Draft  
**Input**: Owner request: replace the `User Templates` select in Edit Chat with a 350px scrollable table, show template name plus a small row delete button, remove the standalone delete button, and keep the existing delete confirmation behavior.

## Goal and Scope

- **User goal**: In `Chat Templates -> Edit -> Template`, user templates should read as a compact list/table of saved prompt names, with deletion available directly on the row being removed.
- **Out of scope**: backend data model changes, new user template management page, changes to save/load prompt semantics, runtime AI prompt behavior, new frontend framework or dependencies.
- **Affected users**: authenticated Portal users editing Chat Templates.
- **Backlog alignment**: related to `docs/Feature-Backlog.md` item `FB-060`.
- **Bug Backlog alignment**: `docs/Bug-Backlog.md`, item `FIX-057`.
- **Git workflow**: dedicated branch `FIX-057-user-template-table`; final commit is required on this branch.

## Current Defect

- **Observed behavior**: `User Templates` uses a `select size=6` listbox. Delete is a standalone `Delete User Template` button below the list.
- **Expected behavior**: `User Templates` uses a 350px high table-like list without column headers. If rows overflow, the list scrolls. Each row shows the template name and a compact delete button at the end of that row. The standalone delete button is removed.
- **Reproducibility**: always on saved Chat Template edit pages with user prompt templates.
- **Impact**: the current delete button is detached from the row being deleted, making the compact template list harder to scan and less direct to operate.
- **Likely failure area**: `Portal/Views/Chats/_Editor.cshtml`, `Portal/wwwroot/js/chat-template-editor.js`, `Portal/wwwroot/css/style.css`, and FB-060/FIX-057 UI coverage.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-057-user-template-table.cs`, filter `FullyQualifiedName~FIX_057_user_template_table`; expected failure before production fix because a `select[data-user-prompt-template-list]` exists and the table markup does not.

## UI and Navigation

- **Affected pages**: `/Chats/Edit/{id}` Template tab; same partial is used by create/edit, but the reported flow is Edit Chat.
- **Affected forms**: existing Chat Template editor form and existing User Templates client-side actions.
- **Affected tables/lists**: `User Templates` list changes from `select` to a compact table/list with no headers.
- **Navigation changes**: none.
- **Chosen solution**: Use existing Bootstrap/INSPINIA table classes adapted from `UILib/table_basic.html`, inside a fixed-height 350px scroll container. Keep row selection for `Load`; row delete buttons use Font Awesome trash icon and the same shared Portal confirmation dialog.
- **UILib reference examples**: `UILib/table_basic.html` for compact `table table-striped` density, `UILib/modal_window.html` and `docs/Portal-UI-Conventions.md` for confirmation behavior.
- **Portal UI Conventions**: destructive row delete uses `window.Portal.confirm`; state-changing delete remains AJAX POST with antiforgery token; success/error uses notification stack.

## User Stories

### User Story 1 - Scan user templates in a fixed table (Priority: P1)

As a Portal user, I can scan my user prompt templates in a 350px list/table without a native select control.

**Acceptance Scenarios**:

1. Given user templates exist, when the Chat Template editor loads, then `User Templates` is rendered as a table/list with no header row.
2. Given more templates than fit, when the editor loads, then the list area remains 350px high and scrolls vertically.
3. Given a template row is clicked, when the row becomes selected, then `Load` uses that selected template as before.

### User Story 2 - Delete directly from the row (Priority: P1)

As a Portal user, I can delete a user template by clicking the small delete button in that template row.

**Acceptance Scenarios**:

1. Given a template row exists, when I click its row delete button, then the shared confirmation dialog appears with the template name.
2. Given confirmation is canceled, then the template remains visible.
3. Given confirmation is accepted, then the template is soft-deleted, disappears from the table, and the current `System Prompt` is unchanged.
4. Given the table exists, then there is no standalone `Delete User Template` button below the list.

## Requirements

- **FR-001**: The `User Templates` UI MUST NOT render a native `select` element for template selection.
- **FR-002**: The `User Templates` UI MUST render a table/list with no column headers.
- **FR-003**: The table scroll region MUST be 350px high and vertically scroll when rows exceed available height.
- **FR-004**: Each row MUST show the user template name and a compact delete button at the row end.
- **FR-005**: The standalone `Delete User Template` button MUST be removed.
- **FR-006**: Clicking a row MUST select exactly one user template for the existing `Load` behavior.
- **FR-007**: Clicking a row delete button MUST use the existing shared confirmation dialog and existing soft-delete endpoint.
- **FR-008**: Save current prompt, load selected template, update loaded template, empty/unavailable states, authorization, antiforgery, and owner scoping MUST remain unchanged.

## Security and Data

- No Database, EF model, schema, or `.env.example` changes.
- Existing owner-scoped user template backend is reused.
- Logs, notifications, and confirmation text must not include template body content.

## Verification Plan

- **Pre-fix UI**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_057_user_template_table"` and record the expected failure.
- **Post-fix UI**: rerun the same filter and the adjacent FB-060 UI flow.
- **Backend tests**: no backend behavior change; run relevant FB-060/ChatTemplate tests if available.
- **Build**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Database checks**: not applicable; no schema changes.
- **Commit**: stage only FIX-057 files and commit `fix(FIX-057): user-template-table`.
