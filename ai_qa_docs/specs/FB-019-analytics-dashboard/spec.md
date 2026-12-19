# Fetch specification: Analytical dashboard

**Feature Branch**: `FB-019-analytics-dashboard`  
**Created.**: 2026-05-18  
**Status**: Draft  
**Input description**: “ZFB-019: Analytical dashboard. The Dashboard page already exists as the main page after logging in.KPIs: completion rate, drop-off by question, average/median completion time, activechats, top active chats/users.

## Purpose and boundaries

- **Purpose of the user script**: an authorized Portal user logs in to an existing masterpage `Dashboard` (`Home/Main`) and immediately sees the key indicators of the quality and activity of your chat sessions without going to the site.separate analytics section.
- **Outside the region**: Create a new dashboard page or menu item; replace an existing post-loginroute; dialog export (`FB-036`); session list/details (`FB-010`); real-time operator controls (Z`FB-011`); ELK/eventpipeline (`FB-018`); billing/usage dashboards; cross-tenant admin analytics; ML scoring, forecasting and cohort analysis.
- **User roles affected**: an authorized Portal user as the owner of chat templates/sessions; the administrator does not receive a new cross-tenant dashboard under FB-019.
- **BRD compliance**: `docs/Product.Name-BRD.md`, section 5.9.2 "Metrics of chats and sessions", section 6.5 "Analytics and dashboard", US-017 "Metrics"“exhaustibility”; partially supports the monitoring context of section 6.4 without adding operator controls.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-019: Analytical Dashboard' from Observability and Analytics: completion rate, drop-off by question, average/median completion time, active chats, top active chats/users.
- **Bug Backlog Compliance**: This is a backlog feature, not a bugfix.
- **Git workflow**: The current branch `FB-019-analytics-dashboard` created a pre-specify hook prior to changing the spec/checklist artifacts.
- **ZMVP/US market/out-of-scope check**: the feature is included in the MVP for the US market because the business owner needs to understand whether they are completing the product.Customers talk about where they fall off and which chat rooms are most active. Ficha does not add out-of-scope elements of BRD: teamaccounts, native mobile app, HIPAA-ready workflow, formal SLA dashboard or direct billing.

## Clarifications

### Session 2026-05-18

- Q: Where should the analytical dashboard be located? -> A: Use an existing `Dashboard` page (`Home/Main`) as the main page after the client logs in; do not create a new page or a new menu item.
- Q: What is the default analytics period to use and what are the quick periods to show the user? -> A: Last 30 days; quick 7/30/90 days and custom range options.
- Q: How to count `drop-off by question` in MVP? -> A: Use an existing transcript question order: The position of the last assistant question before the stop/hang session is considered a drop-off point.
- Q: What does `top active users` mean in FB-019? -> A: Interpret as anonymous client/session activity, without Portal account/team analytics and without PII disclosure.
- Q: What does KPI `active chats` mean? `Active chats` means active client sessions/conversations in the selected period.
- Q: What is the denominator for `completion rate`? A: Denominator = sessions started in selected period; numerator = those sessions completed.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: the existing authorized `Portal/Views/Home/Main.cshtml` homepage and the `HomeController.Main` action.
- **Shapes affected**: compact GET/filter control for the analytics period on `Dashboard`: default `Last 30 days`, quick filters `7 days`, `30 days`, `90 days` and `Custom range`.
- **Affected tables/lists**: KPI cards for completion rate, active chats as active client sessions/conversations, average/median completion time; drop-off by question block; compact lists of top active chat templates and top active users.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: sidebar already contains a `Dashboard` item that leads to `Home/Main`; no new menu item is added. Topbar/profile/global search does not change. Breadcrumbs are not required for the home page.
- **UI alternatives that require harmonization**: No, the current refinement session recorded placement on the existing `Dashboard`, period controls, MVP drop-off calculation and meaning for top active users.
- **Selected and agreed decision**: Analytics is placed on the existing `Dashboard` page as the first screen after login.Use INSPINIA-style metrics layout: top row of KPI cards, then two columns with drop-off summary and top activitylists. KPI `active chats` means active client sessions/conversations. Period control uses default `Last 30 days` and quick filters`7/30/90/custom`.
- **UILib reference examples**: `UILib/metrics.html` for KPI/metrics blocks; `UILib/dashboard_2.html` and `UILib/widgets.html` as reference for compactdashboard layouts. These examples are used only as UX/layout reference and are adapted to Portal Razor/Bootstrap/INSPINIA..
- **Component style**: use existing `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap grid,`table`, ZZXPH6ZZ/badge styles and Font Awesome icons. Do not add a new UI framework, chart package or frontend buildpipeline without separate approval.
- **Portal UI Conventions: tabs do not apply; confirmation dialog is not required because dashboard read-onlyUse standard notification stack only for recoverable load errors, not page-width banners.

## User scripts and check *(required)*

### User Story 1 - See key KPIs after logging in (Priority: P1)

The authorized user enters Portal, enters `Dashboard` and sees a brief summary of their dialogues: completionRate, active chats as active client sessions/conversations, average completion time and median completion time.

**Why is this a priority?**: This is the main value of the main screen; the user must understand the state of the chat funnels without opening `Sessions`.

**Independent verification**: prepare sessions of the current user with different statuses and timestamps, open `Dashboard`, check the values of KPI and owner isolation.

**Acceptance scenarios**:

1. **Dano.** The user has completed and unfinished sessions started in the selected period ** when** he opens`Dashboard`, then sees completion rate as a fraction of completed sessions from this start-in-period cohort.
2. **Dano.** The user has sessions with `StartedUtc` and `CompletedUtc`, ** when** he opens `Dashboard`, ** then** he sees average and median completion time for completed sessions.
3. **Dano.** The other user has sessions, ** when** the current user opens `Dashboard`, ** then** the other user's sessions are not participating in KPI.

---

### User History 2 - Find Failure Points for Questions (Priority: P1)

The user sees which questions or steps customers most often stop the dialogue to improve prompts and chat structure.

**Why is this a priority?**: The backlog clearly requires `drop-off by question`, and without this metric, the completion rate does not explain the cause of the problem.

**Independent verification**: Prepare several sessions that stop at different steps, open `Dashboard` and check that drop-off summary groups the failures according to the agreed question/step definition.

**Acceptance scenarios**:

1. **Dano.** Several abandoned sessions have the last reached question/step, ** when** the user opens `Dashboard`, ** then** the drop-off block shows the top drop-off points with the number and share.
2. **Dano.** There is not enough data to accurately determine the issue, ** when** dashboard displays drop-off, ** then** the user sees the understandable empty/unknown state without technical error.

---

### User Story 3 - Understand the most active chat rooms and users (Priority: P2)

The user sees which chat templates and which anonymous client/session entries give the most activity to prioritize improvement.

**Why is this a priority?**: Top active lists help to act on analytics, but depend on available data about users / customers.

**Independent verification**: Prepare sessions on several chat templates and anonymous client/session activity entries, open `Dashboard`, check the sorting of top lists and the absence of other people's data.

**Acceptance scenarios**:

1. **Dano.** sessions are distributed over multiple chat templates, ** when** the user opens `Dashboard`, **then** topActive chat templates show the most active templates by number of sessions or activity events per period.
2. **Dano.** The agreed user/client dimension is available, ** when** the user opens `Dashboard`, **then** top active users display top entries without disclosing the excess PII.

---

### User Story 4 - Work with empty and incomplete data (Priority: P2)

The user opens `Dashboard` even in the absence of sessions, incomplete analytics or partially filled data and receives calm empty states.

**Why is this a priority?**: dashboard is the first page after login and should not look broken from new users.

**Independent verification**: Enter the user without sessions and the user with partial session data, check empty/unknown states and no layout overlap.

**Acceptance scenarios**:

1. **Dano.** The user has no sessions, ** when** he opens `Dashboard`, ** then** KPI cards show zero/empty values and a short hint without error.
2. **Dano.** Some sessions do not have `CompletedUtc` or drop-off data, ** when ** dashboard calculates metrics, ** then ** such sessions do not break the page and are counted according to agreed rules.

### Border cases

- The new user has no sessions and top lists are empty.
- There are no completed sessions in the selected period, so average/median completion time is not available.
- There are no sessions with `StartedUtc` in the selected period, so the completion rate is displayed as empty/unknown state, not as 0%.
- There are only active sessions without completed/abandoned state.
- Sessions have `CompletedUtc` before `StartedUtc` due to incorrect data; such records are excluded from duration metrics and logged as data quality issue.
- Chat template is removed/archived, but historical sessions remain in analytics with a secure fallback label.
- The current user should not see aggregates calculated from other people's sessions.
- Drop-off data can be unknown if the current scheme does not store the question/step explicitly.

## Requirements * (required)*

### Functional requirements

- **FR-001: The system MUST display an analytical dashboard on an existing authorized `Dashboard` page (`Home/Main`) without creating a new dashboard route or a new sidebar item.
- **FR-002**: The system MUST calculate dashboard metrics only from sessions owned by the current authorized user.
- **FR-003**: Dashboard MUST show completion rate for a selected period as the ratio of completed sessions toSessions started in the selected period; sessions started outside the selected period are not included in the denominator of this metric.
- **FR-004**: Dashboard MUST show the number of active chats for the selected period, where `active chats` stands for active client sessions/conversations.
- **FR-005**: Dashboard MUST show average completion time and median completion time for sessions that have valid `StartedUtc` and `CompletedUtc`.
- **FR-006**: Dashboard MUST show drop-off by question/step based on existing transcript question order:Drop-off point is defined as the position of the last assistant question before termination.activity.
- **FR-007**: Dashboard MUST show the top active chat templates for the selected period.
- **FR-008**: Dashboard MUST show top active users as anonymous client/session activity entries without Portal account/team analytics and without PII disclosure.
- **FR-009**: Dashboard MUST have comprehensible empty/unknown states for each KPI/list if no data or metric cannot be computed.
- **FR-010**: Dashboard MUST be readable on desktop and mobile without horizontal overflow, overlay, and layout jumps at empty values.
- **FR-011**: Dashboard MUST NOT show transcript body, raw collected JSON, attachment content, client identifiers or other PII in KPI/list widgets.
- **FR-012**: Dashboard MUST show secure fallback labels for remote/archived chat templates.
- **FR-013**: Dashboard MUST log load success/failure and data quality exclusions without transcript body, raw collected field values and secrets.
- **FR-014**: Dashboard MUST use `UILib/metrics.html` and existing Portal UI conventions as reference for KPI blocks.
- **FR-015**: Dashboard MUST use the period default `Last 30 days` and quick filters `7 days`, `30 days`, `90 days`, `Custom range`; the selected period must be stored in the query string for refresh/back navigation.

### Authorization and security

- **AUTH-001**: Access to `Dashboard` analytics is only available through the existing `[Authorize]` on `HomeController.Main`.
- **AUTH-002**: All analytics queries MUST filter sessions by owner user id of the current user or equivalent ownership relation via chat template/link.
- **AUTH-003**: State-changing POST actions not added; filter controls must be ZZXPH0Z
- **AUTH-004**: User/role operations are not added; Identity APIs are only used to identify the current user.
- **AUTH-005**: Aggregated metrics should not disclose data of other users through totals, top lists or direct identifiers.

### Data and models

- **Substances**: `ChatSession`, `ChatMessage`, `ChatTemplate`, analytics/query DTO for dashboard metrics.
- **Changes to ApplicationDbContext/EF Core models**: Preferably add read-only query service and view models for `Home/Main`;runtime entity/schema changes for `drop-off by question` in the MVP are not planned, as the calculation is performed on the existing transcript.question order.
- **Source of business data**: MS SQL via EF Core; `Portal` reads sessions/messages/templates from the common database used by `ChatWebApp`.
- **Business settings/tariffs/limits**: No new business-managed settings are required; dashboard period options can be UI constants unless they become a tariff/managed business rule.
- **File configuration**: No new connections, secrets or environment variables are required.

### Database and Database Project

- **Affected Database Project Objects**: preferably existing `ChatSessions`, `ChatMessages`, `ChatTemplates`; it is possible to add indexes for analytics query performance if planning shows that current indices are insufficient.
- **Expected schema diff**: If only the existing model is used and the indexes are sufficient, there is no schema diff. If aggregate indices are needed, additive diff is expected without deleting data from owner/template/status/started/completed timestamps.
- **Transfer/backfill/cleanup of data**: Backfill is not required for the first read-only slice; historical sessions without assistant-question transcript data can display an unknown drop-off.
- **Risks of deleting/changing existing data**: Deletion is not planned; risk is expensive aggregate queries without indexes and incorrect owner isolation.
- **Remote target database for sync**: development/test MS SQL target used by the current Portal/compose environment; production sync beyond the current task.
- **Checking plan after schema sync**: If schema diff appears, check the schema compare/sync plan for the absence of destructive operations, the presence of indexes / FK and the correctness of aggregates at test sessions.

## Observations and errors

- **Logated events**: opening dashboard analytics, applied period preset, successful metrics download, errorsdata quality exclusions for incorrect durations/drop-off records; without PII, transcript body, raw collected JSON andattachment content.
- **User errors**: If the data is not available, empty states are shown; if the metrics load error is temporary, the standard Portal notification/inline safe message is shown, the dashboard shell remains available.
- **Developer/operational errors**: Serilog records exception category, current user id, selected period, correlation/request id and technical reason without secrets and redundant personal data.

## Success criteria * (required)*

### Measurable results

- **SC-001**: An authorized user sees analytics KPI on an existing `Dashboard` page immediately after logging in without additional navigation clicks.
- **SC-002**: In owner-isolation tests, 100% of units are calculated only from the sessions of the current user.
- **SC-003**: Completion rate, active chats, average completion time and median completion timeThe completion rate uses the denominator of sessions started in the selected period.
- **SC-004**: Dashboard remains readable without horizontal overflow and text overlay on desktop and mobile viewport.
- **SC-005**: Empty/unknown states are displayed to the user without sessions and for a period without completed sessions without stack trace and without technical raw values.
- **SC-006**: Drop-off and top activity widgets either display agreed values or explicitly show safe unknown/empty state if data is insufficient.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: `Portal.Tests` for analytics query service: owner isolation, completion rate, active count, average/median duration, top active chat templates, empty states, invalid duration exclusions and drop-off calculation.
- **UI checks**: add/update `Portal.UiTests/FB-019-analytics-dashboard.cs`; cover post-login/main dashboard route, KPI happy path, empty state, period filter, desktop/mobile no overlap; browser launch only through `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB019`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: No new connections/integrations are added.
- **Database checks**: if schema changes are required for drop-off/indexes, execute schema compare/sync plan against development/testtarget; if schema changes are not required, confirm no EF migrations and no `Database` changes.

## Assumptions

- `FB-010` already provides the basic session data model and owner isolation for sessions/detail, and `FB-019` builds aggregates on top of this data.
- `Dashboard` (Z`Home/Main`) is already the main page after login, so the navigation scope of FB-019 is limited to filling this page with analytics.
- For the first slice dashboard, read-only remains; drill-down may refer to the existing `ChatSessions` section in the session list, but does not add a new analytics route.
- Completion time is considered only for sessions with valid `StartedUtc` and `CompletedUtc`.
- Drop-off by question in MVP is considered to be transcript question order; accurate event/step tracking can be added to a future feature if transcript-based heuristic is insufficient.
