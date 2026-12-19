# Feature specification: Subscription settings UI cleanup

**Feature Branch**: `FIX-013-subscription-settings-ui`  
**Created.**: 2026-05-22  
**Status**: Closed  
**Input description**: Move Billing plans to User Settings as Subscription, hide Current billing/Checkout panels, mark Free current for new users, and hide test rates through visible.

## Purpose and boundaries

- **Purpose of the user script**: The user manages the tariff through `User Settings -> Subscription`, sees only the current tariffs `Free`, `Basic`, `Gold`, and the new user without a paid assignment sees `Free` as the current tariff.
- **Outside the region**: Customer portal from `FB-031`, new Stripe checkout UX, reworking the profile to tabs, changing tariff limits / prices and restoring old checkout intentions.
- **User roles affected**: Authorized Portal User.
- **BRD compliance**: `docs/Product.Name-BRD.md`, self-service subscription/billing for MVP.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `FB-030` and navigation adjacency with `FB-035`.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-013`, closed after pre/post UI evidence and backend/build checks.
- **Git workflow**: Dedicated branch `FIX-013-subscription-settings-ui` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory in this branch.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP because the billing/subscription entry point must be understandable to the user and must not offer non-operating rates.

## Current defect

- **Observable behavior**: The `Billing Plans` section is a separate sidebar item, the page shows the service panels.`Current billing` and `Checkout`, the new user can see `No active plan`, and active test rates from the database go to the directory.
- **Expected behavior**: Entry point is located in `User Settings` as `Subscription`; only fare cards are left on the page.top billing/checkout panels; tariff cards aligned in height; `Free` is effective current for the user withoutactive assignment; the UI directory filters plans for `IsVisible`, where `Free`, `Basic`, `Gold` remain visible.
- **Reproducibility**: Always with active test plans and no active assignment.
- **Influence on the user/business**: The user sees extra technical billing information and can choose a non-working test rate; the new user does not realize that he already has Free tier.
- **Probable area of failure**: `Portal/Views/Shared/_Navigation.cshtml`, `Portal/Views/BillingPlans/Index.cshtml`, `BillingPlanCatalogService`, `Plans` schema/seed.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-013-subscription-settings-ui.cs`, filter `FullyQualifiedName~FIX_013_subscription_settings_ui`; expected pre-fix fail - sidebar still has `Billing Plans`, user settings lacks `Subscription`, panels are visible, `Free` is not current without assignment and hidden test plan is rendered.

## UI, navigation and coordination

- **Pages affected**: Existing `/Billing/Plans`.
- **Shapes affected**: Existing plan action POST forms remain unchanged.
- **Affected tables/lists**: Plan card grid filters visible plans only.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Remove `Billing Plans` from sidebar; add `Subscription` link to profile dropdown under `User settings`; page heading and breadcrumb become `Subscription`.
- **UI alternatives that require harmonization**: No, the owner of the project clearly chose `User Settings`.
- **Selected and agreed decision**: Keep the existing `/Billing/Plans` route for compatibility, but present it as `Subscription` in User Settings.
- **UILib reference examples**: `UILib/profile.html` and `UILib/layouts.html` for profile dropdown/navigation placement; `UILib/ecommerce_payments.html` and `UILib/buttons.html` for preserving compact billing cards/actions.
- **Component style**: Existing INSPINIA/Bootstrap `ibox`, `row`, `col-*`, Font Awesome icons and shared layout remain.
- **Portal UI Conventions**: Existing confirmation dialog on plan changes remains; no new notification pattern.

## User scenarios and verification

### User Story 1 - Subscription lives in User Settings (Priority: P1)

The user opens `User Settings` in the sidebar header, selects `Subscription` and goes to the tariff management page without a separate sidebar of `Billing Plans`.

**Why is this a priority?**: This is the primary discoverability fix and a direct requirement of the project owner.

**Independent verification**: UI test logs, opens profile dropdown, checks `Subscription` link, no sidebar `Billing Plans`, heading/breadcrumb `Subscription`.

**Acceptance scenarios**:

1. **Dano.** The authorized user, ** when** he opens `User Settings`, ** then** dropdown contains `Profile`, `Subscription`, `Logout`.
2. **Dano.** Authorized user, ** when any Portal page is opened, ** then ** sidebar does not contain a separate `Billing Plans` item.

### User Story 2 - Catalog shows only useful subscription cards (Priority: P1)

The user sees only `Free`, `Basic`, `Gold` cards; `Current billing` and `Checkout` do not occupy the screen.

**Why is this a priority?**: Non-working tariffs and technical panels create an incorrect billing flow.

**Independent verification**: UI test seeds hidden active test plan, opens `/Billing/Plans`, checks visible cards and absent panels.

**Acceptance scenarios**:

1. **Dano.** active hidden test plan in the database, ** when** the user opens `Subscription`, ** then** in the grid only `Free`, `Basic`, `Gold` are visible.
2. **Dano.** open page `Subscription`, ** when** UI is drawn, **then** texts/panels `Current billing` and `Checkout` are missing.

### User Story 3 - Free is current for users without active assignment (Priority: P1)

A new user without active `UserPlanAssignment` sees `Free` as the current tariff.

**Why is this a priority?**: Free tier is a default access level and should not appear as a `No active plan` error.

**Independent verification**: Backend test and UI test remove active assignments for seeded user and assert Free card has `Current`.

**Acceptance scenarios**:

1. **Dano.** user without active assignment, ** when** is built catalog model, **then** `CurrentPlanName=Free` and Free card `IsCurrent=true`.
2. **Dano.** a user without active assignment, ** when** he opens `Subscription`, ** then** `Free` card contains label `Current`, and Free action disabled as current plan.

### Border cases

- Hidden paid plan with active `PlanBillingPrice` should not be included in catalog or Start checkout by posted plan id.
- Existing paid assignment continues to define the current plan.
- Existing `/Billing/Plans` deep link remains authorized and functional.
- Database sync should backfill `IsVisible=1` only for `Free`, `Basic`, `Gold`, and other plans to make hidden.

## Requirements

### Functional requirements

- **FR-001**: Sidebar MUST stop showing a separate `Billing Plans`.
- **FR-002**: Profile dropdown `User Settings` MUST contain link `Subscription` on existing billing plans route.
- **FR-003**: The `/Billing/Plans` page MUST appear as `Subscription` in title/heading/breadcrumb.
- **FR-004**: The page MUST NOT render panels `Current billing` and `Checkout`.
- **FR-005: Billing catalog MUST filter active and visible state plans.
- **FR-006**: For a user without an active assignment catalog, `Free` is an effective current plan.
- **FR-007: Start checkout must accept only active visible target plans.
- **FR-008**: Visible fare cards must have the same rendered height on the desktop layout.

### Authorization and security

- **AUTH-001**: `/Billing/Plans` remains `[Authorize]`.
- **AUTH-002**: Existing state-changing checkout POST keeps antiforgery validation.
- **AUTH-003**: No new Identity management operations.

### Data and models

- **Substances**: `Plan` gains visibility flag.
- **Changes to ApplicationDbContext/EF Core models**: Add `Plan.IsVisible` with default `true`.
- **Source of business data**: MS SQL through the EF Core/Database project.
- **Business settings/tariffs/limits**: Visibility is DB-backed business data; `Free`, `Basic`, `Gold` visible, other active plans hidden by seed/backfill.
- **File configuration**: There are no new env/config variables.

### Database and Database Project

- **Affected Database Project Objects**: `Database/dbo/Tables/Plans.sql`, `Database/dbo/PostDeployment/SeedSettings.sql`.
- **Expected schema diff**: Add `[IsVisible] BIT NOT NULL CONSTRAINT [DF_Plans_IsVisible] DEFAULT (1)`.
- **Transfer/backfill/cleanup of data**: Post-deploy seed sets `IsVisible=1` for `Free`, `Basic`, `Gold` and `0` for other plans.
- **Risks of deleting/changing existing data**: No deletes; hidden test plans remain in DB but are not offered in UI/checkout.
- **Remote target database for sync**: Target environment DB for Portal deployment; exact remote sync run is outside local fix unless owner requests it.
- **Checking plan after schema sync**: SQL check `SELECT Code, IsVisible FROM dbo.Plans ORDER BY SortOrder` should show only Free/Basic/Gold visible.

## Observations and errors

- **Logated events**: Existing `FB030BillingPlansViewed` includes plan count after visible filter; no secret/PII additions.
- **User errors**: Hidden plan POST should fail through existing safe checkout failure behavior.
- **Developer/operational errors**: Backend tests cover visibility filtering and default Free fallback.

## Criteria for success

- **SC-001**: UI regression passes: Subscription link in User Settings, no sidebar Billing Plans, no Current billing/Checkout panels.
- **SC-002**: UI/backend prove new user without active assignment sees Free as current.
- **SC-003**: Database model/seed prove only Free/Basic/Gold are visible by default.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter' FB030|FIX013|SettingsDbMapping"`.
- **UI checks**: `Portal.UiTests/FIX-013-subscription-settings-ui.cs`; desktop and mobile overflow check on `Subscription`.
- **Pre-fix UI Verification for Bugfix**: Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_013_subscription_settings_ui` before production fix; expected fail.
- **Post-fix UI Verification for Bugfix**: Repeat same filter after fix; expected pass.
- **Git branch/commit for bugfix**: Commit `fix(FIX-013): subscription-settings-ui` from dedicated branch after checks.
- **Launching UI tests**: Standard readiness `GET http://localhost:64921/Chats`, compose up/down as needed; Playwright through `UiBrowserLauncher`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Database project schema change + seed/backfill SQL review; local UI test ensures column if compose DB is behind.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Existing `/Billing/Plans` route should stay stable for old links and form actions.
- User Settings means current profile dropdown inside sidebar header, not a new tabbed settings page.
- Hidden plans may remain active for historical records, but are not visible/selectable in self-service subscription UI.
