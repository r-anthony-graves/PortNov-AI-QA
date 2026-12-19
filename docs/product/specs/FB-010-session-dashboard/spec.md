# Fee specification: Dashboard sessions

**Feature Branch**: `FB-010-session-dashboard`
**Created.**: 2026-05-06  
**Status**: Draft  
**Input description**: "FB-010: Dashboard sessions - list of chats and sessions, statuses, session details, transcript, collected fields, basic filters; special attention to user UI and navigation, ergonomic solutions without overloading pages with controls."

## Purpose and boundaries

- **Purpose of the user script**: An authorized Portal user should quickly find their chat sessions, understand their status and open details with transcript, collected fields and attachments without knowing technical identifiers.
- **Outside the region**: real-time operator mode, pause/resume bot, manual operator messages and session blocking are all `FB-011`; email notifications and webhooks on chat template events are ZZXPH1Z and ZZXPH2Z; dialog exports are `FB-036`; mass campaigns and advanced analytics are `FB-015+`; transcript editing, message deletion and client response modification are not added.
- **User roles affected**: Authorized Portal user as chat owner template/session; administrator only for existing operational diagnostics without a new cross-tenant UI.
- **BRD compliance**: `docs/Product.Name-BRD.md` Sections 5.4 "AI Dialogue Engine", 5.9.2 "Metrics of Chats and Sessions", 6.5 "Analytics and Dashboard", US-017 "Dashboard Sessions", US-018 "Session Details".
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-010: Dashboard sessions'.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP for the US market because the user of the platform must see the results of client dialogues and the data collected. Ficha does not add out-of-scope BRD elements: team accounts, native mobile app, HIPAA-ready workflow, direct billing, SLA dashboard or AI scoring/ranking.

## Clarifications

### Session 2026-05-06

- Q: What status should `Status` filter use in dashboard? → A: Combined UI-status from `ChatSessionStatus` + `AiState`: Active, Completed, Blocked, Abandoned, Needs attention.
- Q: Which client/session label should I show in the session list? A: In MVP, always show the anonymous label `Session #<short-id>` plus template/link and timestamps.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: a new authorized `Sessions` list page; a new authorized session-specific detail page; existing templates/links chat pages are not overloaded by the new dashboard UI.
- **Shapes affected**: State-changing forms are not added; filters are implemented as a GET form, saving the selected parameters in the query string.
- **Affected tables/lists**: main list of sessions with chat/template columns, status, anonymous label `Session #<short-id>`, started/last activity, collected fields progress, messages count, attachments indicator and action "Open"; compact transcript list in the session details; list of collected fields in detail.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: add one sidebar "Sessions" with Font Awesome icon to an existing authorized navigation; topbar/profile/global search does not change; breadcrumbs show `Sessions` -> anonymous session label.
- **UI alternatives that require harmonization**: No, the owner requested a transition to FB-010 planning with an emphasis on ergonomic UI and no overload. Minimum navigation pattern without tabs/drawers/modals.
- **Selected and agreed decision**: Separate sidebar "Sessions" item; session list is the main workpage; details open as a separate page route by button/icon action; filters are limited to combined user status, chat template and activity period; extended filters, mass actions, inline transcript preview and real-time controls are not included in FB-010.
- **Component style**: Pages use `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content animated fadeInRight`, `ibox`, Bootstrap grid/table/form classes and Font Awesome icons. The table should remain scanned: one primary action per line, without a dense set of secondary controls.
- **Portal UI Conventions: tabs do not apply; confirmation dialog is not required because there are no destructive actions; notifications are used through standard notification stack for recoverable download/access errors, not through page-width banners.

## User scripts and check *(required)*

### User Story 1 - Find the right session (Priority: P1)

An authorized user opens `Sessions`, sees a list of their client sessions, and quickly understands which are active, completed, abandoned, or in need of attention.

**Why is this a priority?**: This is the main entry to dashboard and the base for all subsequent operator/export/analytics features.

**Independent verification**: Create multiple sessions for different chat templates and statuses, log in to the owner and make sure the list only shows his sessions, basic statuses and sorting by the latest activity.

**Acceptance scenarios**:

1. **Dano.** The user has sessions in several chats, ** when** he opens `Sessions`, ** then** he sees his sessions, sorted by the latest activity from new to old.
2. **Dano.** The user has no sessions, ** when** he opens `Sessions`, ** then** the page shows a calm empty state without unnecessary actions and without error.
3. **Dano.** The other user has sessions, ** when** the current user opens the list or direct URL of the other person's session, **then** the other person's data is not displayed.

---

### User Story 2 - Filter the list without overload (Priority: P1)

The user applies basic filters by status, chat template and activity period to narrow down the list without the complex query builder and without distraction from the table.

**Why is this a priority?**: Even small sessions quickly become difficult to scan without filtering.

**Independent verification**: Prepare sessions with different UI-status/template/date and check that each combination of basic filters returns the expected set and is stored in the URL.

**Acceptance scenarios**:

1. **Dano.** Sessions have different user statuses, ** when** the user selects the UI-status filter, **then** the list shows only sessions with the selected status and saves the selection after refresh.
2. **Dano.** Sessions belong to different chat templates, ** when** the user selects template filter, **then** the list is limited to sessions of the selected chat.
3. **Dano.** filters do not find data, ** when** the list is updated, ** then** the user sees the empty state for the filter result and the action of cleaning the filters.

---

### User Story 3 - Open details with transcript and collected fields (Priority: P1)

The user opens a specific session and sees transcript in chronological order, collected fields and basic metadata session in one calm detail view.

**Why is this a priority?**: It is the session details that give the user business value from the completed client dialogue.

**Independent verification**: Open a session with messages, collected fields and attachments, check chronological order, correct display of empty collected fields and owner-only access.

**Acceptance scenarios**:

1. **Dano.** The session contains transcript, ** when** the owner opens the details, ** then** the messages are displayed in chronological order with the sender role and time without editing/deleting.
2. **Dano.** AI has assembled structured fields, ** when** the owner opens the details, ** then** the fields are displayed in a separate compact block with the field name, value and status of collected/missing..
3. **Dano.** session has attachments from `FB-009`, ** when** the owner opens the details, ** then** he sees attachment indicator/list entry and can move to the existing owner-only open/download behavior without duplication of logic FB-009.

---

### User Story 4 - Understand session status (Priority: P2)

The user sees a clear status and key timestamps session to decide whether to return to the client or wait for the dialogue to end.

**Why is this a priority?**: Status summary reduces the need to open each session in a row.

**Independent verification**: Prepare active/completed/abandoned/error sessions and check for badge text, timestamps and no misleading actions.

**Acceptance scenarios**:

1. **Dano.** session is active, completed or abandoned, ** when** it is shown in the list and details, **then** the status is displayed by the same understandable labels/badges.
2. **Dano.** a session has a processing error, ** when ** the user sees it in the list, ** then ** status does not disclose technical details, and details are available to the developer through logs.

### Border cases

- A user without sessions sees an empty state without buttons that lead to unprepared flows.
- Filters return an empty result and offer only to clean the filters.
- Message-free session is displayed as created/empty with no drop in detail view.
- Long-message sessions do not break layout; transcript transfers text and keeps it readable on mobile.
- Collected fields may be missing, partially filled or contain long values.
- An alien session on a direct URL returns forbidden/not found behavior without disclosing the owner, chat name or transcript.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST provide the authorized user with a `Sessions` page listing only those sessions that belong to his chat templates/links.
- **FR-002**: The list of sessions MUST show a minimum chat/template label, anonymous session label `Session #<short-id>`, status, started time, last activity time, collected fields progress, message count, attachment indicator and opening action.
- **FR-003**: The system MUST sort the list by `last activity` by default.
- **FR-004**: The user MUST be able to filter the list by combined UI-status, chat template and date range of activity through GET filters.
- **FR-005**: The system MUST save selected filters to query string and restore them correctly after refresh/back navigation.
- **FR-006: The system MUST show empty state for no sessions and separate empty state for zero filter result.
- **FR-007**: The user MUST be able to open the detailed view session from the list with one primary action.
- **FR-008**: Detail view MUST show session summary, transcript messages in chronological order, collected fields and attachment references, if any.
- **FR-009**: Transcript MUST be read-only; FB-010 does not add edit/delete/retry/manual message controls.
- **FR-010**: The system MUST display the collected fields as a compact name/value/status list and show an understandable state if the fields are not already collected.
- **FR-011**: The system MUST use a single status labels/badges in the list and detail view; UI-status MUST be calculated from `ChatSessionStatus` + `AiState` and support the values Active, Completed, Blocked, Abandoned, Needs attention.
- **FR-012**: The system MUST prevent the disclosure of transcript, collected fields and attachments to users who do not own the session.
- **FR-013: System MUST avoid UI overload: one primary row action is allowed in the list; advanced filters, bulk actions and real-time controls are not added.
- **FR-014**: The system MUST support pagination or limited page size so that the list does not become heavy as sessions increase.
- **FR-015**: The system MUST leave operator controls, email/webhook event actions, dialog export and campaign analytics outside FB-010.
- **FR-016**: The system MUST use the anonymous session label `Session #<short-id>` in the MVP and not display the client name or other personal identifiers in the session list bar.

### Authorization and security

- **AUTH-001**: Access to `Sessions` and session detail is only available through Identity.
- **AUTH-002**: All queries must filter sessions by owner user id of the current user or equivalent ownership relation via chat template/link.
- **AUTH-003**: State-changing POST actions are not added; if a state-changing action occurs, it requires antiforgery token, server-side validation, and separate approval.
- **AUTH-004**: User/role operations are not added; Identity APIs are only used to identify the current user.

### Data and models

- **Substances**: `ChatSession`, `ChatMessage`, collected field/value representation, `ChatTemplate`, `ChatLink`, `ChatSessionAttachment` metadata from `FB-009` if available.
- **Changes to ApplicationDbContext/EF Core models**: It is possible to add read-optimized view models/query DTOs; changes to runtime entities are allowed only if current session/message models do not store status, last activity or collected fields in verifiable form.
- **Source of business data**: MS SQL via EF Core; `Portal` reads sessions/transcript from the common database used by `ChatWebApp`.
- **Business settings/tariffs/limits**: No new business settings are required; page size can be an application constant for UI unless it is a tariff/managed business limit.
- **File configuration**: No new connections/secrets/environmental variables are required.

### Database and Database Project

- **Affected Database Project Objects**: If existing `ChatSessions`, `ChatMessages` and collected fields already contain the desired fields, no new schema objects are available; if status/last activity/collected field storage is missing, add the corresponding columns/tables/indices via `Database`.
- **Expected schema diff**: preferably no new schema changes for the first slice; allowable diff, if necessary, add indexes for owner/status/last activity and normalized storage for collected fields, without deleting existing data.
- **Transfer/backfill/cleanup of data**: Backfill is not required for read-only dashboard; existing sessions can be displayed with empty/unknown collected fields if data is not already collected.
- **Risks of deleting/changing existing data**: No data deletion is planned; the main risk is incorrect ownership filter or expensive queries without indexes.
- **Remote target database for sync**: development/test MS SQL target used by the current Portal/compose environment; production sync beyond the current task.
- **Checking plan after schema sync**: If schema diff appears, check schema compare plan, no drop/destructive operations, presence of indexes/FK and smoke select sessions by owner/status/last activity.

## Observations and errors

- **Logated events**: opening session list, opening session detail, forbidden/not found access attempt, list download/detail errors, unexpected ownership/status discrepancies; without transcript body, raw collected field values with PII and attachment content.
- **User errors**: The user sees empty states, recoverable notification for temporary download error and secure forbidden/not found behavior without technical details.
- **Developer/operational errors**: Serilog records exception category, current user id, session id/chat id where safe, correlation/request id and technical reason without secrets and redundant personal data.

## Success criteria * (required)*

### Measurable results

- **SC-001**: The user can open the sessions list and go to the detail view of the desired session in 3 clicks or less from the authorized main navigation.
- **SC-002**: 100% of sessions in the list belong to the current user in the owner-isolation tests.
- **SC-003**: 95% of verified session lists up to 100 entries are visually accessible to the user without horizontal overflow on the desktop and without overlaying text on mobile.
- **SC-004**: UI-status/template/date basic filters allow the user to narrow down the list and restore the same result after refresh.
- **SC-005**: Detail view shows transcript, collected fields and status summary for the happy path session without manually searching for a technical identifier.
- **SC-006**: Empty/error/forbidden states do not disclose other people's data or show the user a stack trace or raw exception.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: `Portal.Tests` for session list query ownership, filters, ordering, detail ownership, transcript order and collected fields mapping.
- **UI checks**: add `Portal.UiTests/FB-010-session-dashboard.cs`; cover sidebar navigation, list happy path, empty state, filters, detail view, forbidden direct URL, desktop/mobile no overlap; browser run only through `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB010`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: No new connections/integrations are added.
- **Database checks**: if schema changes are required, perform schema compare/sync plan against development/test target and check read queries/indexes; if schema changes are not required, confirm the absence of EF migrations and no changes to `Database`.

## Assumptions

- `FB-007`, `FB-008` and `FB-009` have already created or plan to create basic session, message, AI collected fields and attachment metadata that FB-010 reads without data transfer.
- The Portal user sees only sessions of his chat templates/links; cross-user admin dashboard is not included in the MVP.
- UI-status, chat template, and date range filters are sufficient for MVP; transcript text, saved views, bulk actions, and advanced analytics are delayed.
- Detail view can show collected fields as a read-only summary even if some fields are not yet available.
- Personalized client labels from client context refer to future `FB-023`; FB-010 does not attempt to extract a client name from transcript or collected fields for the line title.
