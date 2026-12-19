# Feature Specification: Dashboard Abandoned Sessions KPI

**Feature Branch**: `FB-056-dashboard-abandoned-sessions`  
**Created.**: 2026-06-25  
**Status**: Draft  
**Input description**: On the Dashboard page, instead of the Median time plaque, you need to show Abandoned sessions as a percentageas the main indicator and in terms of quantity as an additional (the same display as for the Completion rate). Plaque.You need to place 2 in turn after the Completion rate (Completion rate, Abandoned sessions, Active chats, Average).time).

## Purpose and boundaries

- **Purpose of the user script**: The owner of Portal sees abandoned sessions as a key Dashboard KPI next to the completion rate to quickly evaluate the drop-off without going into detail.
- **Outside the region**: changing lifecycle abandoned sessions, timeout/scan logic, ChatWebApp unavailable state, eventnotifications, Dialog export, Sessions list/detail, new Dashboard filters, new Portal page, new navigation, new navigationfrontend framework/build pipeline.
- **User roles affected**: Authorized user of Portal as owner of chat template/session.
- **BRD compliance**: supports `docs/Product.Name-BRD.md` section 5.9.2 "Metrics of chats and sessions" for open / completed / abandoned sessions, `Completion rate` and drop-off reporting, and `US-017` "Completion Metrics".
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `FB-056: Dashboard Abandoned sessions KPI`.
- **Backlog closeout**: After successful implementation of item `FB-056` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: The current feature branch of `FB-056-dashboard-abandoned-sessions`, created via Spec Kit git extension to spec/code changes.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP because it improves owner analytics for US SMB owners in the existing Dashboard and does not add post-MVP campaign, billing, compliance or external integration scope.

## Clarifications

### Session 2026-06-25

- Q: Should I change the FB-055? A: No. FB-055 is considered implemented correctly; the new requirement is issued by a separate FB-056 and applies only to Dashboard.
- Q: Which KPI to replace? A: Replace the top plate of `Median time` with `Abandoned sessions`.
- Q: How to display `Abandoned sessions`? A: Main value - percentage of abandoned sessions; additional text - numberabandoned sessions from the total number of started sessions, in the same visual and textual style as `Completion rate`.
- Q: What is the order of the top KPI plates? A: `Completion rate`, `Abandoned sessions`, `Active chats`, `Average time`.

## UI, navigation and coordination

- **Pages affected**: The existing `Portal -> Dashboard` page.
- **Shapes affected**: Nope.
- **Affected tables/lists**: No; only the top row of Dashboard KPI cards changes.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: resolved. The owner chose to replace the existing `Median time` card rather than adding a fifth plaque or a new section.
- **Selected and agreed decision**: Dashboard shows four KPI cards in order: `Completion rate`, `Abandoned sessions`, `Active chats`, `Average time`. `Abandoned sessions` uses the same card layout and percent-plus-count pattern as `Completion rate`.
- **UILib reference examples**: `UILib/metrics.html` verified for compact dashboard metrics/KPI blocks; existing Portal Dashboard card pattern remains authoritative. No new dependency/framework/pipeline is added.
- **Component style**: Use the existing Dashboard `ibox`, Bootstrap grid, Font Awesome icon convention and current metric card layout; do not add attached cards or a new visual framework.
- **Portal UI Conventions**: No new tabs/modal/confirmation dialog/notifications is required. The change should retain existing `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox` and Bootstrap layout conventions.

## User scenarios and verification

### User Story 1 - See abandoned rate on Dashboard (Priority: P1)

As the owner of Portal, I want to see the percentage of abandoned sessions in the top row of Dashboard KPI to quickly understand the share of abandoned dialogues in a selected period.

**Why is this a priority?**: The abandoned sessions are a direct drop-off signal; the owner should see them next to `Completion rate`, rather than looking only in drop-off detail.

**Independent verification**: Open Dashboard for a period where there are started sessions and abandoned sessions, and check that the second KPI plate shows `Abandoned sessions` with percent as main value and count as secondary text.

**Acceptance scenarios**:

1. **Dano.** The selected Dashboard period contains started sessions, some of which are abandoned, ** when** owneropens Dashboard, **then** the second KPI after `Completion rate` is called `Abandoned sessions`, shows the percentage abandonedsessions as primary meaning and count/total as secondary text.
2. **Dano.** The selected Dashboard period contains started sessions without abandoned sessions, ** when** the owner opens Dashboard, ** then** `Abandoned sessions` shows `0%` and secondary count `0 of N sessions abandoned`.
3. **Dano.** The selected Dashboard period does not contain started sessions, ** when** the owner opens Dashboard, **then** `Abandoned sessions` uses the same empty/unknown state convention as `Completion rate`.

---

### User History 2 - Save the compact order of KPI (Priority: P2)

As a Portal owner, I want to see the most important Dashboard KPIs in a consistent order to quickly compare completion, abandonment, current activity and average completion time.

**Why is this a priority?**: Dashboard without increasing visual density or adding a fifth KPI card.

**Independent verification**: open Dashboard on desktop/mobile viewport and verify top KPI order and absence of `Median time`.

**Acceptance scenarios**:

1. **Dano.** Dashboard rendered for any valid period, ** when** the owner views the top KPI row, **then** cards appear in order `Completion rate`, `Abandoned sessions`, `Active chats`, `Average time`.
2. **Dano.** Dashboard rendered for any valid period, ** when** the owner is viewing the top KPI row, ** then** card `Median time` is not shown.

### Border cases

- No started sessions in selected period: `Abandoned sessions` must not display misleading `0%` if `Completion rate` would use an unknown/no-data state for the same denominator.
- Started sessions exist but abandoned count is zero: show a real `0%` and count `0 of N sessions abandoned`.
- Sessions outside selected Dashboard period must not affect abandoned percent or count.
- Owner-scoped Dashboard must not include sessions owned by other users.
- Sessions represented as `Needs attention`, `Active`, `Completed` or `Blocked` must not be counted as abandoned unless the Dashboard analytics source maps them to the existing `Abandoned` UI status.
- Long secondary text must remain readable and not overlap neighboring cards on desktop or mobile widths.

## Requirements

### Functional requirements

- **FR-001**: Dashboard MUST show exactly four top KPI cards in this order: `Completion rate`, `Abandoned sessions`, `Active chats`, `Average time`.
- **FR-002**: Dashboard MUST replace the existing `Median time` top KPI card with `Abandoned sessions`; `Median time` MUST NOT appear in the top KPI row after FB-056.
- **FR-003**: `Abandoned sessions` MUST show abandoned percentage as the primary value using the same selected-period denominator and whole-percent display convention as `Completion rate`.
- **FR-004**: `Abandoned sessions` MUST show abandoned count as secondary text in the same count/total style as `Completion rate`, for example `N of M sessions abandoned`.
- **FR-005**: If the selected period has no started sessions, `Abandoned sessions` MUST use the same no-data/unknown state convention as `Completion rate`.
- **FR-006**: If the selected period has started sessions but zero abandoned sessions, `Abandoned sessions` MUST show `0%` and `0 of M sessions abandoned`.
- **FR-007**: `Abandoned sessions` MUST use existing owner-scoped Dashboard analytics data and the existing abandoned UI status/source of truth; it MUST NOT infer or mutate session lifecycle state.
- **FR-008**: `Active chats` and `Average time` values MUST remain behaviorally unchanged except for their positions in the top KPI row.
- **FR-009**: The feature MUST NOT introduce new Dashboard filters, forms, navigation entries, Database schema changes, EF migrations, Code First schema management, new frontend framework or new external dependency.

### Authorization and security

- **AUTH-001**: Dashboard remains available only to authenticated Portal users through existing owner-scoped authorization.
- **AUTH-002**: `Abandoned sessions` calculations must not expose cross-owner session counts or identifiers.
- **AUTH-003**: No POST/state-changing action is added, so no new CSRF flow is required.
- **AUTH-004**: No user/password/role management behavior is changed; Identity APIs remain untouched.

### Data and models

- **Substances**: existing `ChatSession` and existing Dashboard metric view models/query projections.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: shared MS SQL database through existing EF Core Dashboard read path.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: no new `.env.example` variables, external connections or secrets.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: No; feature is read-only for existing session data.
- **Remote target database for sync**: Not required because schema/data seed changes absent.
- **Checking plan after schema sync**: Check for database project changes and EF migrations.

## Observations and errors

- **Logated events**: no new business events required. Existing Dashboard analytics load diagnostics may include safe aggregate counts/periods without session transcripts, secrets or unnecessary PII.
- **Runtime service debug panel**: not used.
- **User errors**: existing Dashboard load/error behavior remains; KPI no-data state follows `Completion rate`.
- **Developer/operational errors**: Dashboard query/render failures remain logged through existing Serilog paths with safe ids/periods and without transcript bodies or secrets.

## Criteria for success

### Measurable results

- **SC-001**: In 100% covered Dashboard scenarios with started sessions and abandoned sessions, the top KPI row displays `Abandoned sessions` immediately after `Completion rate` with a whole-number percentage and secondary count/total text.
- **SC-002**: In 100% covered Dashboard scenarios, the top KPI order is `Completion rate`, `Abandoned sessions`, `Active chats`, `Average time`, and `Median time` is absent from the top KPI row.
- **SC-003**: In covered zero-abandoned and no-started-session scenarios, `Abandoned sessions` uses the expected `0%` or no-data state consistently with `Completion rate`.
- **SC-004**: In covered owner-scoped scenarios, abandoned percentage/count include only sessions visible to the authenticated Dashboard owner.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore`.
- **Backend checks**: add/update `Portal.Tests` Dashboard analytics tests for `Abandoned sessions` percent/count, zero-abandoned, no-started-session, owner scope and `Median time` removal from top KPI model.
- **UI checks**: add/update `Portal.UiTests/FB-056-dashboard-abandoned-sessions.cs`; verify Dashboard KPI order, `Abandoned sessions` primary percentage, secondary count, no `Median time`, desktop/mobile no incoherent overlap. Tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
- **Pre-fix UI Verification for Bugfix**: Not applicable.
- **Post-fix UI Verification for Bugfix**: Not applicable.
- **Git branch/commit for bugfix**: Not applicable.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB056`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: The feature does not add external connections, secrets or environment variables.
- **Database checks**: verify no Database project changes, no EF migrations and no schema/data sync requirement.
- **Feature Backlog closeout**: after successful implementation and verification, update only `docs/Feature-Backlog.md` item `FB-056` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and document blocker/residual risk.

## Assumptions

- FB-055 remains the source for abandoned lifecycle correctness; FB-056 only changes Dashboard KPI presentation and read-side aggregation.
- The selected Dashboard period denominator for `Abandoned sessions` is the same started-session set used by `Completion rate`.
- Existing Dashboard metric card layout can support a percent primary value and count/total secondary text without a new component.
- `Median time` may still exist in backend or lower-level metrics if used elsewhere; FB-056 removes it only from the Dashboard top KPI row.
