# Bugfix specification: FIX-067 Usage summary card heights

**Feature Branch**: `FIX-067-usage-summary-card-heights`  
**Created.**: 2026-07-20  
**Status**: Draft  
**Input description**: On the Usage & Limits page, make the current plan, current period and email notifications the same height.

## Purpose and boundaries

- **Purpose of the user script**: The authorized user opens `/Usage` and sees three top summary plates of the same height, without visual distortion between `Current plan`, `Current period` and `Email notifications`.
- **Outside the region**: usage/quota changes in calculations, tariffs, email notification behavior, POST routes, sidebar/navigation, Database schema, seed data, frontend pipeline.
- **User roles affected**: Authorized owner of the Portal account.
- **BRD compliance**: `docs/Product.Name-BRD.md`, sections on transparency of tariffs, limits and usage visibility.
- **backlog correspondence**: `docs/Feature-Backlog.md`: `ZFB-032: Usage visibility and limit notifications'; bugfix `FIX-067`.
- **Backlog closeout: not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-067`, status open to pre/post UI trace, build/no-schema checks and final commit.
- **Git workflow**: dedicated branch `FIX-067-usage-summary-card-heights` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory, expected `fix(FIX-067): usage summary card heights` message.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP as a polish for the already completed customer-facing usage page.

## Current defect

- **Observable behavior**: On `/Usage`, the top three `ibox` cards have different heights due to different content volumes in `Current plan`, `Current period` and `Email notifications`.
- **Expected behaviour**: On desktop viewport, three summary cards in one line are visually aligned at the same full height.
- **Reproducibility**: Always on desktop-width layout when successfully downloading Usage overview.
- **Influence on the user/business**: The UI looks unpolished and scans worse, although the data is correct.
- **Probable area of failure**: `Portal/Views/Usage/Index.cshtml` and shared CSS around `Portal/wwwroot/css/style.css`; the current Bootstrap row uses conventional floated columns without equal-height card stretch.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-067-usage-summary-card-heights.cs`, filter `FullyQualifiedName~FIX_067_usage_summary_card_heights`, expected fail before production fix on geometry assertion: max/min heights of the three cards differ.

## UI, navigation and coordination

- **Pages affected**: `/Usage` (`Usage & Limits`).
- **Shapes affected**: No behavior change; threshold notification form remains as is.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: owner explicitly requested equal-height cards.
- **Selected and agreed decision**: Save existing `ibox` cards and Bootstrap columns, add local usage-summary classes for equal-height desktop row.
- **UILib reference examples**: `UILib/metrics.html` for compact metrics/widgets; `UILib/widgets.html` for INSPINIA `ibox` cards.
- **Component style**: `_Layout`, sidebar/topbar, `wrapper-content`, `ibox`, Bootstrap grid and existing labels are retained.
- **Portal UI Conventions**: notifications/forms retained; tabs/confirmation dialogs not affected.

## User scenarios and verification

### User History 1 - Summary cards aligned (Priority: P1)

The user opens Usage & Limits and sees three top plates of the same height.

**Why is this a priority?**: This is the entire user-visible defect and the shortest secure fix unit.

**Independent verification**: open `/Usage` on desktop viewport and compare bounding-box heights for `Current plan`, `Current period`, `Email notifications`.

**Acceptance scenarios**:

1. **Dano.** ** When** the user opens `/Usage` at 1440px viewport, **then** the top three cards have the same height with a tolerance of no more than 1px.
2. **Dano.** If the user has a confirmed email, ** when** the `Email notifications` card contains a masked email, ** then** its height remains equal-height with other summary cards.

### Border cases

- Mobile layout remains stacked and must not create horizontal overflow.
- Empty/error state is not changed by this fix.
- Usage table and threshold forms keep existing behavior.

## Requirements

### Functional requirements

- **FR-001**: `/Usage` MUST render three top summary cards as equal-height cards on desktop row.
- Fix MUST preserve the existing text, labels, data values, route `/Usage`, notification form and active subscriptions UI.
- **FR-003**: Fix MUST NOT change usage/quota/billing/email notification backend behavior.

### Authorization and security

- **AUTH-001**: `/Usage` remains authenticated-only.
- **AUTH-002**: Existing POST actions keep antiforgery/server-side validation unchanged.
- **AUTH-003**: Identity/user operations are unchanged.

### Data and models

- **Substances**: existing `UsageOverviewViewModel`, `Plan`, `PlanLimit`, `PlanCapability`, `QuotaUsageCounter`, `UsageLimitNotificationSubscription`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL through existing EF Core services.
- **Business settings/tariffs/limits**: unchanged.
- **File configuration**: No new env/config variables.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: not applicable; SQL users/logins/server principals/role memberships not added.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: No need.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: No new events required; UI-only CSS/Razor polish.
- **Runtime service debug panel**: not used.
- **User errors**: existing safe error state unchanged.
- **Developer/operational errors**: no new runtime diagnostics required.

## Criteria for success

### Measurable results

- **SC-001**: Playwright geometry test shows max/min summary card heights differ by <= 1px on desktop viewport.
- **SC-002**: `dotnet build Portal/Portal.csproj --no-restore` succeeds.
- **SC-003**: No Database or env-template files change.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: focused backend tests are not required because this is Razor/CSS-only; run no-schema/no-env checks.
- **UI checks**: `Portal.UiTests/FIX-067-usage-summary-card-heights.cs`; `UILib/metrics.html`, `UILib/widgets.html`; desktop geometry and mobile overflow check.
- **Pre-fix UI Verification for Bugfix**: before production code change, run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_067_usage_summary_card_heights`; expected fail on unequal card heights.
- **Post-fix UI Verification for Bugfix**: same filter must pass after CSS/Razor change; result recorded in `quickstart.md`.
- **Git branch/commit for bugfix**: final commit on `FIX-067-usage-summary-card-heights`, message `fix(FIX-067): usage summary card heights`.
- **Launching UI tests**: standard order from `AGENTS.md`: check `http://localhost:64921/Chats`, compose fallback if needed, run through shared `UiBrowserLauncher`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema changes; confirm no `Database/` diffs.
- **Feature Backlog Closeout: Not applicable to bugfix.

## Assumptions

- Existing Usage overview data is correct; only visual card height differs.
- Equal-height requirement applies to the desktop row where all three cards sit side by side.
- Existing INSPINIA/Bootstrap `ibox` pattern should remain the visual base.
