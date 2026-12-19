# Feature specification: Safari link highlight in sidebar profile header

**Feature Branch**: `FIX-024-safari-link-highlight`
**Created.**: 2026-05-25  
**Status**: Draft  
**Input description**: “In Safari, when you click on User Settings or logo in this area, both elements are highlighted in blue (as links). We need to remove this effect.

## Purpose and boundaries

- **Purpose of the user script**: Remove Safari link-like blue highlight from brand/logo and `User settings` in profile header sidebar without changing dropdown behavior.
- **Outside the region**: Recycling sidebar layout, branding, menu items, auth/profile/billing routes.
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: Shared Portal Shell for account/profile navigation.
- **backlog correspondence**: Related to 'FB-035: User profile settings; also affects shared navigation shell from `FB-014`.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-024`, the source of the report is the owner of the project associated with `FB-035`.
- **Git workflow**: Dedicated branch `FIX-024-safari-link-highlight` created before changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: The fix polishes authorized Portal UI without scope extension.

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: In Safari, a click on `User settings` or logo/brand area in the sidebar profile header highlights elements in blue as normal links/focus rectangles.
- **Expected behaviour**: Profile header dropdown remains clickable, but brand/logo, username and `User settings` do not receive Safari ZZXPH2Z selection highlight or focus outline rectangles.
- **Reproducibility**: Played in Safari by clicking/tap by profile header dropdown trigger.
- **Influence on the user/business**: Visual defect shared navigation shell; looks like broken/unstyled link state.
- **Probable area of failure**: CSS for `.nav-header .profile-element > .dropdown-toggle` and child elements does not disable WebKit tap highlight/text selection and browser focus outline on inline dropdown anchor.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-024-safari-link-highlight.cs`, filter `FullyQualifiedName~FIX_024_safari_link_highlight`, expected fail on computed style diagnostic.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: Shared authorized layout/sidebar on all Portal pages.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: CSS state only for existing profile dropdown trigger in sidebar header.
- **UI alternatives that require harmonization**: The layout and navigation contract do not change.
- **Selected and agreed decision**: Scoped CSS for WebKit tap highlight, text selection and image drag on profile header trigger/logo elements.
- **UILib reference examples**: `UILib/layouts.html`, `UILib/profile.html`, `UILib/profile_2.html` are verified as reference for the existing INSPINIA ZZXPH3ZZ/ZZXPH4ZZ pattern.
- **Component style**: `_Layout`, `_Navigation`, Bootstrap dropdown, Font Awesome and INSPINIA sidebar are retained.
- **Portal UI Conventions**: The new tabs/confirmation dialog/notifications is not applicable; the shared layout convention is observed.

## User scripts and check *(required)*

### User history 1 - Clean sidebar profile tap state (Priority: P1)

The authorized user clicks/tap on the logo or `User settings` in the sidebar profile header and sees only the dropdown opening without the blue link-like backlight.

**Why is this a priority?**: The defect is visible on the main navigation shell after entering the Portal.

**Independent verification**: The UI test verifies the computed CSS contract for profile header targets and that dropdown continues to open.

**Acceptance scenarios**:

1. **Dano.** an authorized user on the Portal page, ** when** he clicks profile header dropdown trigger, ** then** dropdown menu opens.
2. **Dano.** Safari/WebKit rendering, ** when** the user clicks logo/brand or `User settings`, **then** tap/text highlight remains transparent/disabled.Z

### Border cases

- Dropdown links `Profile`, `Subscription`, `Logout` should remain the usual interactive controls.
- Collapsed sidebar `.logo-element` should not receive blue tap highlight.

## Requirements * (required)*

### Functional requirements

- **FR-001: The system MUST disable WebKit tap highlight for profile header dropdown trigger and compact logo in sidebar.
- **FR-002**: The system MUST disable text selection for logo, brand title, username and `User settings` inside the profile header trigger.
- **FR-003: Dropdown behavior profile header MUST remain operational.

### Authorization and security

- **AUTH-001**: Access is unchanged; shared sidebar is visible to authorized users under existing rules.
- **AUTH-002**: State-changing actions do not change.
- **AUTH-003**: Identity APIs are not affected.

### Data and models

- **Substances**: Nope.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: Not applicable.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: No new events; CSS-only visual fix.
- **Runtime service debug panel**: Not used.
- **User errors**: Not applicable.
- **Developer/operational errors**: UI diagnostic artifact in `Portal.UiTests/TestResults/FIX-024-safari-link-highlight`.

## Success criteria * (required)*

### Measurable results

- **SC-001**: UI diagnostic test `FIX_024_safari_link_highlight` passes after correction.
- **SC-002**: `dotnet build Portal/Portal.csproj --no-restore -v minimal` passes.
- **SC-003**: Safari/WebKit-specific CSS contract is limited to sidebar profile header and does not change dropdown menu links.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- **Backend checks**: Not required; production change CSS-only.
- **UI checks**: `Portal.UiTests/FIX-024-safari-link-highlight.cs`, desktop authorized sidebar; UILib references `layouts.html`, `profile.html`, `profile_2.html`.
- **Pre-fix UI Verification for Bugfix**: Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_024_safari_link_highlight` before CSS fix; expect to fail on CSS diagnostic.
- **Post-fix UI Verification for Bugfix**: The same test must pass after the CSS fix.
- **Git branch/commit for bugfix**: Branch `FIX-024-safari-link-highlight`; commit `fix(FIX-024): safari-link-highlight`.
- **Launching UI tests**: Check `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d`, wait for the `/Chats`, run the UI test, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Not applicable.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- The defect is due to the Safari/WebKit tap/text selection highlight, not the Bootstrap dropdown state change.
- Windows dev environment does not run Safari directly; UI test captures the nearest deterministic CSS contract via Playwright and `UiBrowserLauncher`.
