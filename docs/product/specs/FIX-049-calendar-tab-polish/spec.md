# Bugfix specification: FIX-049 Calendar tab polish after FB-054

**Feature Branch**: `FIX-049-calendar-tab-polish`  
**Created.**: 2026-06-24  
**Status**: Draft  
**Input description**: "The Month tab should be renamed Calendar, be the first and open by default; correct toolbar, animation, time format and appointment modal; View renamed Events."

## Purpose and boundaries

- **Purpose of the user script**: bring Calendars details UI after FB-054 to the expected main calendar-first presentation.
- **Outside the region**: Change appointment booking runtime, schema/Database, external calendars, Google Calendar, reminders, frontend pipeline.
- **User roles affected**: Authorized calendar owner.
- **BRD compliance**: Portal calendar management for US-market appointment scheduling.
- **backlog correspondence**: `docs/Feature-Backlog.md` item `FB-054`.
- **Backlog closeout: not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-049`, source: owner review after FB-054.
- **Git workflow**: Dedicated branch `FIX-049-calendar-tab-polish` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: The fix improves US appointment UI: default Calendar view and US time labels.

## Current defect

- **Observable behavior**: calendar view called `Month`, located after `View`, is not default view; toolbar/time labels/modal copy does not correspond to owner-approved UX.
- **Expected behaviour**: `Calendar` tab first and default, former `View` called `Events`; month/day switcher on the right,calendar/modal without unnecessary animation; appointment labels use US time (`1pm`, `2:30pm`); modal withouttop-right close, no read-only subtitle, no source, footer close centered.
- **Reproducibility**: always on `Calendars -> Details` after FB-054.
- **Influence on the user/business**: UX polish/regression after feature delivery; the main calendar view must be the first partition signal of Calendars.
- **Probable area of failure**: Razor tab order/default active state, FullCalendar event title formatting, `calendar-month.js`, calendar partial/modal markup and CSS.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-049-calendar-tab-polish.cs`, filter `FullyQualifiedName~FIX_049_calendar_tab_polish`, expected fail before production code changes.

## UI, navigation and coordination

- **Pages affected**: `Portal/Views/Calendars/Details.cshtml`.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Events tab only label rename; appointment list behavior unchanged.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Owner provided exact expected behavior.
- **Selected and agreed decision**: `Calendar`, `Events`, Calendar-first default, modal cleanup and US time formatting.
- **UILib reference examples**: `UILib/calendar.html`, `UILib/tabs.html`, `UILib/modal_window.html`; `docs/Portal-UI-Conventions.md`.
- **Component style**: existing `_Layout`, Bootstrap nav tabs, INSPINIA ibox/modal, Font Awesome calendar icon.
- **Portal UI Conventions**: tabs remain one `ul.nav.nav-tabs`; active pane synchronized by URL/history; no new UI framework.

## User scenarios and verification

### User history 1 - Calendar-first details view (Priority: P1)

The calendar owner opens the calendar details and immediately sees the calendar grid as the main view.

**Independent verification**: open `Calendars/{id}` without `tab` query; first active tab is `Calendar`, former event list tab is `Events`.

**Acceptance scenarios**:

1. **Dano.** calendar with appointment, ** when** the owner opens details without `tab`, ** then** the first tab `Calendar` is active.
2. **Dano.** the same screen, ** when ** the owner is watching tabs, ** then ** `Events` is instead of `View`, and `Month` is not displayed.

### User Story 2 - Calendar presentation polish (Priority: P1)

The owner sees a neat calendar toolbar and readable US appointment times.

**Independent verification**: appointment at 13:00 is displayed as `1pm`, toolbar title centered, view switcher on the right.

**Acceptance scenarios**:

1. **Dano.** appointment at 13:00, ** when ** open Calendar tab, ** then ** event label contains `1pm` and does not contain `13:00` or duplicate compact time.
2. **Dano.** Calendar tab, ** when** calendar is visible, ** then** month/day switcher located on the right, title centered, fade animation class not applied.

### User Story 3 - Appointment modal cleanup (Priority: P2)

Owner clicks appointment and sees concise read-only details without redundant ZZXPH0Z

**Independent verification**: modal has no top-right X, no read-only subtitle, no Source row, and centered Close button.

### Border cases

- Existing `?tab=view` links should normalize to Events tab.
- Existing `?tab=month` links should still open Calendar tab for backwards compatibility.
- Day view and `+N more` behavior from FB-054 must remain unchanged.

## Requirements

### Functional requirements

- **FR-001**: System MUST make Calendar tab the first and default calendar details tab.
- **FR-002**: System MUST rename old `View` tab to `Events` without changing the event list content.
- **FR-003**: System MUST keep backward-compatible query handling for `tab=month` and `tab=view`.
- **FR-004**: System MUST format appointment labels in the calendar as US time only (`h:mmtt` without minutes when zero, lower-case am/pm).
- **FR-005**: System MUST remove modal top-right close button, read-only subtitle and Source field, and center the footer Close button.

### Authorization and security

- **AUTH-001**: Existing calendar owner authorization remains unchanged.
- **AUTH-002**: No new POST/state-changing action.
- **AUTH-003**: Identity APIs unchanged.

### Data and models

- **Substances**: existing `Calendar`, `CalendarEvent`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL through EF Core.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It doesn't apply.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: No new developments are required.
- **Runtime service debug panel**: not used.
- **User errors**: Existing calendar load notifications are changed.
- **Developer/operational errors**: existing safe parse logging unchanged.

## Criteria for success

### Measurable results

- **SC-001**: `FIX_049_calendar_tab_polish` UI test fails before fix and passes after fix.
- **SC-002**: `FB054` UI regression still passes after changes.
- **SC-003**: Relevant Portal project build/tests pass; no Database/env changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: targeted `Portal.Tests` only if service/view model logic changes require it; otherwise not required.
- **UI checks**: `Portal.UiTests/FIX-049-calendar-tab-polish.cs`, plus `Portal.UiTests/FB-054-calendar-month-view.cs`.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_049_calendar_tab_polish` before production code changes.
- **Post-fix UI Verification for Bugfix**: same filter must pass; rerun FB054 regression.
- **Git branch/commit for bugfix**: branch `FIX-049-calendar-tab-polish`; commit message `fix(FIX-049): calendar tab polish`.
- **Launching UI tests**: follow Portal standard readiness flow for `http://localhost:64921/Chats`; use `UiBrowserLauncher`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema changes.
- **Feature Backlog Closeout: Not applicable.

## Assumptions

- Owner intentionally wants `Calendar` as the default tab for all calendar details pages.
- Existing `View` tab content remains useful and should only be renamed to `Events`.
- Appointment source remains available in data but no longer appears in modal UI.
