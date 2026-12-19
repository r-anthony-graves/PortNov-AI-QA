# Bugfix specification: FIX-065 Calendar tabs style

**Feature Branch**: `FIX-065-calendar-tabs-style`  
**Created.**: 2026-07-15  
**Status**: Completed  
**Input description**: You need to fix the tabs in the section Calendars -> Calendar and do the same as in Chat Templates -> Edit template. Colors, no ibox-title.

## Purpose and boundaries

- **Purpose of the user script**: The owner of Portal sees `Calendars -> Calendar` tabs in the same visual style as the `Chat Templates -> Edit template`, without the extra `ibox-title` basically Calendar tab.
- **Outside the region**: New calendar functions, event/settings/add-event behavior change, month view data change, Database schema, external calendar sync, new frontend pipeline.
- **User roles affected**: Authorized calendar owner.
- **BRD compliance**: Supports Portal calendar management UX from `docs/Product.Name-BRD.md`.
- **backlog correspondence**: Related to `docs/Feature-Backlog.md` item `FB-054: Month view for appointments in Calendars`; bugfix `FIX-065`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-065`, status open to pre/post UI trace, build/no-schema checks and final commit.
- **Git workflow**: Dedicated branch `FIX-065-calendar-tabs-style` created before changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: Included in MVP polish for calendar UI; local visual bugfix without product scope extension.

## Current defect

- **Observable behavior**: The `Calendars -> Calendar` tab headers use a different color scheme from the `Chat Templates -> Edit template`; an additional `ibox-title` header with a `Calendar` header is displayed inside the main Calendar tab.
- **Expected behaviour**: Calendar detail tabs use the same tab colors, hover/active states and text contrast as `Portal/Views/Chats/_EditorTabs.cshtml`; the main Calendar tab shows month view without `ibox-title`.
- **Reproducibility**: Always when opening `/Calendars/{id}` or `/Calendars/{id}?tab=calendar`.
- **Influence on the user/business**: The UI appears inconsistent between the main Portal edit screens, and the duplicate header consumes vertical space.
- **Probable area of failure**: `Portal/Views/Calendars/Details.cshtml` local tab CSS and `Portal/Views/Calendars/_CalendarMonthTab.cshtml`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-065-calendar-tabs-style.cs`, filter `FullyQualifiedName~FIX_065_calendar_tabs_style`, expected fail to production fix: calendar tab colors differ from Chat Template tab CSS contract and `.calendar-month-surface > .ibox-title` exists.

## UI, navigation and coordination

- **Pages affected**: `Calendars -> Calendar` detail page.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Month view surface only; Events/settings tables unchanged.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; owner explicitly requested matching existing `Chat Templates -> Edit template`.
- **Selected and agreed decision**: Reuse local tab visual contract from `Portal/Views/Chats/_EditorTabs.cshtml`; remove only the redundant `ibox-title` from `_CalendarMonthTab.cshtml`.
- **UILib reference examples**: `UILib/tabs.html`, `UILib/tabs_panels.html`.
- **Component style**: Existing `_Layout`, Bootstrap/INSPINIA `nav nav-tabs`, `tab-content`, `ibox`, Font Awesome remain.
- **Portal UI Conventions**: Tabs keep stable href/pane ids, synchronized active state and query-string `tab` update via `history.replaceState`.

## User scenarios and verification

### User history 1 - Consistent calendar tabs (Priority: P1)

calendar detail page and sees tabs styled like Chat Template edit tabs, with Calendar content starting directly at the month view surface.

**Why is this a priority?**: It affects the first visible surface of the calendar page.

**Independent verification**: Playwright opens a seeded calendar, compares computed calendar tab styles to the expected Chat Template tab contract and asserts there is no direct `ibox-title` inside `.calendar-month-surface`.

**Acceptance scenarios**:

1. **Dano.** Authorized calendar owner, ** when** he opens `/Calendars/{id}`, **then** active/inactive Calendar tabs use the Chat Template tab colors.
2. **Dano.** `Calendar` tab is absent and month control remains visible.

### Border cases

- `tab=events`, `tab=settings`, `tab=add` continue activating their panes and updating the URL.
- Empty month still shows the existing empty message inside `.ibox-content`.
- Mobile viewport must not introduce horizontal overflow from tab styling.

## Requirements

### Functional requirements

- **FR-001**: `#calendar-detail-tabs` MUST use the same local visual colors and text weight as `#chat-template-tabs`.
- **FR-002**: The active calendar tab MUST retain clear contrast and not use the darker legacy calendar active background.
- **FR-003**: The main ZZXPH0Z tab month surface MUST render without direct `.ibox-title`.
- **FR-004**: Existing tab activation, query-string sync and month rendering behavior MUST remain unchanged.

### Authorization and security

- **AUTH-001**: No authorization changes; existing owner-scoped calendar access remains.
- **AUTH-002**: No POST/state-changing action changes.
- **AUTH-003**: Identity APIs not touched.

### Data and models

- **Substances**: Existing `Calendar`, `CalendarEvent`; no model changes.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: Existing MS SQL data only.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: Not applicable; no SQL users/logins/role memberships.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: There are no new runtime events.
- **Runtime service debug panel**: Not used.
- **User errors**: They don't.
- **Developer/operational errors**: Playwright assertion diagnostics capture style mismatch and redundant title presence.

## Criteria for success

### Measurable results

- **SC-001**: `FIX_065_calendar_tabs_style` UI test fails before fix and passes after fix.
- **SC-002**: `dotnet build Portal/Portal.csproj --no-restore` passes or any blocker is documented.
- **SC-003**: No changes under `Database/`, no `.env.example` changes and no direct Playwright browser launch outside `UiBrowserLauncher`.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: Not applicable for Razor/CSS-only behavior; no backend logic changes expected.
- **UI checks**: `UILib/tabs.html`, `UILib/tabs_panels.html`, `Portal.UiTests/FIX-065-calendar-tabs-style.cs`.
- **Pre-fix UI Verification for Bugfix**: Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_065_calendar_tabs_style`; expected fail on style/title assertions.
- **Post-fix UI Verification for Bugfix**: Same filter must pass after Razor change; record result in `quickstart.md`.
- **Git branch/commit for bugfix**: final commit on `FIX-065-calendar-tabs-style`, message `fix(FIX-065): calendar-tabs-style`.
- **Launching UI tests**: If not running, use `docker compose -f Util/docker-compose.yml up --build -d`; stop compose if started only for this run.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Confirm no Database changes; SSDT/MSBuild not required.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Owner request "no ibox-title" applies to the main `Calendars -> Calendar` month tab surface, not to Events/Settings/Add event panels where ibox titles label separate blocks/forms.
- `FIX-064` is occupied by existing local branch history, so this bugfix uses dedicated `FIX-065` to avoid number collision.
