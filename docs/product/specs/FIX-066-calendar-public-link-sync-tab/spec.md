# Bugfix specification: FIX-066 Calendar Public Link Sync tab

**Feature Branch**: `FIX-066-calendar-public-link-sync-tab`  
**Created.**: 2026-07-15  
**Status**: Implemented  
**Input description**: In Calendars -> Calendar, you need to move the Public link to a separate Sync tab with a design similar to the current tabs.

## Purpose and boundaries

- **Purpose of the user script**: The calendar owner manages the public ICS link in a separate tab, `Sync`, rather than within shared calendar settings.
- **Outside the region**: New sync integrations, Google Calendar API, two-way synchronization, changing public ICS token/feed behavior, Database schema, new frontend pipeline.
- **User roles affected**: Authorized calendar owner.
- **BRD compliance**: Supports owner calendar management and external read-only calendar subscription UX from `docs/Product.Name-BRD.md`.
- **backlog correspondence**: Related to `docs/Feature-Backlog.md` item `FB-058: Public ICS link for Calendars`; bugfix `FIX-066`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-066`, status open to pre/post UI trace, build/no-schema checks and final commit.
- **Git workflow**: Dedicated branch `FIX-066-calendar-public-link-sync-tab` created before changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: It is included in MVP polish for calendar publishing UX; does not extend the product scope beyond existing FB-058.

## Current defect

- **Observable behavior**: On the `Calendars -> Calendar` page, the `Public Link` block is located inside the tab `Settings` next to the general calendar settings and excluded dates.
- **Expected behaviour**: Calendar detail page shows a separate tab `Sync`; the `Public Link` block is only in`Sync` is designed as the current tab panes/ibox blocks, and `Settings` contains only calendar settings and excluded dates.
- **Reproducibility**: Always when opening `/Calendars/{id}?tab=settings`.
- **Influence on the user/business**: Sync/public publishing script mixed with the basic settings of the calendar, which makes it worse for the owner to find and separate external subscription controls.
- **Probable area of failure**: `Portal/Views/Calendars/Details.cshtml`, `Portal/Views/Calendars/_CalendarSettingsTab.cshtml`, Calendar tab normalization/redirect targets.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-066-calendar-public-link-sync-tab.cs`, filter `FullyQualifiedName~FIX_066_calendar_public_link_sync_tab`, expected fail to production fix: tab `Sync` is missing and `[data-testid='fb058-public-link-block']` remains inside `#calendar-settings-tab`.

## UI, navigation and coordination

- **Pages affected**: `Calendars -> Calendar` detail page.
- **Shapes affected**: Existing `Public Link` form moves from Settings tab to Sync tab without field/action changes.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; owner explicitly requested separate `Sync` tab and existing tab styling.
- **Selected and agreed decision**: Add `Sync` header/pane to the existing `#calendar-detail-tabs`; move the existing Public Link block into a local `_CalendarSyncTab.cshtml` partial; keep `Settings` for calendar settings, excluded dates and archive action.
- **UILib reference examples**: `UILib/tabs.html`, `UILib/tabs_panels.html`; existing `Portal/Views/Calendars/Details.cshtml` after `FIX-065`.
- **Component style**: Existing `_Layout`, Bootstrap/INSPINIA `nav nav-tabs`, `tab-content`, `ibox`, Font Awesome remain.
- **Portal UI Conventions**: Tabs keep stable href/pane ids, synchronized active state and query-string `tab` update via `history.replaceState`; confirmation and notifications remain shared Portal patterns.

## User scenarios and verification

### User Story 1 - Sync tab for public link (Priority: P1)

The calendar owner opens the calendar detail page and sees `Sync` next to existing Calendar/Events/Settings/Add event tabs. Public Link controls are located in Sync and are no longer mixed into Settings.

**Why is this a priority?**: It is the only owner-reported defect and it affects the discoverability of public ICS publishing.

**Independent verification**: Playwright opens a seeded calendar, verifies `Sync` tab visibility/style/URL state, asserts Public Link block exists in `#calendar-sync-tab` and not in `#calendar-settings-tab`.

**Acceptance scenarios**:

1. **Dano.** When * * he opens `/Calendars/{id}?tab=sync`, * then * `Sync` tab is active and Public Link block is visible in the Sync pane.
2. **Dano.** The public link block is absent from Settings, while settings and excluded dates remain visible.
3. **Dano.** The owner clicks `Sync`, ** when** tab activates, **then** URL changes to `tab=sync` without a full page navigation and tab visual styling matches current calendar tabs.

### Border cases

- Existing `tab=calendar`, `tab=events`, `tab=settings`, `tab=add` continue working.
- Existing legacy redirects from Public Link POST actions should land on `tab=sync`.
- `tab=view` continues mapping to Events for backward compatibility.
- Public Link validation errors render in Sync, not Settings.

## Requirements

### Functional requirements

- **FR-001**: `Calendars -> Calendar` MUST include a `Sync` tab in the same `#calendar-detail-tabs` list.
- **FR-002: The existing Public Link block MUST render inside `#calendar-sync-tab`.
- FR-003: The Settings tab MUST NOT contain the Public Link block after this fix.
- **FR-004**: `tab=sync` query string MUST activate Sync on initial page load and when redirects return from Public Link POST actions.
- **FR-005**: Existing Public Link form fields, validation messages, confirmation dialogs, copy notification, generate/regenerate/disable POST routes and data-test ids MUST remain compatible with FB-058 UI tests.
- **FR-006**: Existing Calendar, Events, Settings and Add event tab routes/panes MUST remain unchanged except for the additional `Sync` tab option.

### Authorization and security

- **AUTH-001**: No authorization changes; existing owner-scoped calendar access remains.
- **AUTH-002**: Existing Public Link POST actions remain antiforgery-protected.
- **AUTH-003**: No token/logging behavior changes; full public token/URL handling remains as in FB-058.

### Data and models

- **Substances**: Existing `Calendar`, `CalendarPublicLink`; no model changes.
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
- **User errors**: Existing Public Link validation/errors remain visible in Sync.
- **Developer/operational errors**: Playwright diagnostics capture missing Sync tab, wrong Public Link placement and broken URL tab sync.

## Criteria for success

### Measurable results

- **SC-001**: `FIX_066_calendar_public_link_sync_tab` UI test fails before fix and passes after fix.
- **SC-002**: Adjacent FB-058 UI regression still passes or any blocker is documented.
- **SC-003**: `dotnet build Portal/Portal.csproj --no-restore` passes or any blocker is documented.
- **SC-004**: No changes under `Database/`, no `.env.example` changes and no direct Playwright browser launch outside `UiBrowserLauncher`.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: Not applicable for Razor/tab-routing-only behavior; no backend business logic changes expected beyond redirect tab target/normalization.
- **UI checks**: `UILib/tabs.html`, `UILib/tabs_panels.html`, `Portal.UiTests/FIX-066-calendar-public-link-sync-tab.cs`, adjacent `Portal.UiTests/FB-058-calendar-public-ics.cs`.
- **Pre-fix UI Verification for Bugfix**: Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_066_calendar_public_link_sync_tab`; expected fail on missing `Sync` tab/Public Link placement.
- **Post-fix UI Verification for Bugfix**: Same filter must pass after Razor/controller/service change; record result in `quickstart.md`.
- **Git branch/commit for bugfix**: final commit on `FIX-066-calendar-public-link-sync-tab`, message `fix(FIX-066): calendar-public-link-sync-tab`.
- **Launching UI tests**: If not running, use `docker compose -f Util/docker-compose.yml up --build -d`; stop compose if started only for this run.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Confirm no Database changes; SSDT/MSBuild not required.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- `Sync` tab should contain only the existing Public Link controls for now.
- The user-visible block title remains `Public Link`; only top-level placement changes to `Sync`.
