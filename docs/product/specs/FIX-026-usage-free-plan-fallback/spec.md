# FIX-026 Usage Free Plan Fallback

**Feature Branch**: `FIX-026-usage-free-plan-fallback`  
**Created.**: 2026-05-27  
**Status**: Draft  
**Input description**: "the logic of not showing limits in the absence of a plan is wrong, we have limits on the Free plan, do the analysis."

## Purpose and boundaries

- **Purpose of the user script**: an authorized user without an explicit active `UserPlanAssignment` must see the `/Usage` tariff, its limits and current consumed quota, and not the empty/error state.
- **Outside the region**: Change of tariff grid, Stripe checkout, billing subscription lifecycle, transfer of historical usage counters, new UI-section or new database scheme.
- **User roles affected**: Authorized owner of the Portal account.
- **BRD compliance**: `docs/Product.Name-BRD.md`, sections on tariff restrictions, usage visibility and self-service account transparency.
- **backlog correspondence**: `docs/Feature-Backlog.md`: 'ZFB-032: Usage visibility and limit notifications'; additionally based on 'ZFB-004: Tariffs and quotas'.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-026`, status open, source of report - project owner; related `FB-032`.
- **Git workflow**: dedicated branch `FIX-026-usage-free-plan-fallback` created prior to the change of Bug Backlog/spec/tests/production- code; final commit mandatory, expected message `fix(FIX-026): usage free plan fallback`.
- **MVP/US market/out-of-scope check**: It is included in the MVP as a patch for the transparency of usage limits for Free/default users.

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: `/Usage` in the absence of active `UserPlanAssignment` shows empty/error state with text about the absence of an active plan and does not output Free limits/consumed quota.
- **Expected behavior**: `/Usage` must use an effective fallback plan: active assignment at the current date, otherwiseactive visible `Free`; this plan displays the limits, capabilities, counters of the current month, and availablethreshold notification options.
- **Reproducibility**: Always for a user who has an account but does not have an effective active assignment at the time of viewing the usage page.
- **Influence on the user/business**: Free/default users do not see available limits and consumed quota, which breaks the meaning of `FB-032` and creates a false message about a subscription problem.
- **Probable area of failure**: `Portal/Services/Usage/UsageLimitOverviewService.cs` and `Portal/Services/Usage/UsageLimitEligibilityService.cs` require explicit assignment, whereas `Portal/Services/Billing/BillingPlanCatalogService.cs` already uses fallback on `Free`.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-026-usage-free-plan-fallback.cs`; script seed/login user without active assignment, open `/Usage`, expect `Free` and strings ZZXPH3ZZ/ZZXPH4ZZ; pre-fix assertion should fix empty/error state.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: `/Usage`.
- **Shapes affected**: Subscribe to threshold notifications on `/Usage`.
- **Affected tables/lists**: Use limit table.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the current Usage & Limits screen is saved.
- **Selected and agreed decision**: fix data/effective-plan logic without new UI pattern
- **UILib reference examples**: `UILib/metrics.html` for current summary cards and `UILib/table_basic.html` for existing table pattern; no new components are introduced.
- **Component style**: Existing Razor view, `ibox`, Bootstrap table/progress, Font Awesome labels are preserved.
- **Portal UI Conventions: existing notifications/form behavior is retained; no new confirmation dialogs/tabs is added.

## User scripts and check *(required)*

### User History 1 - Free usage is displayed without assignment (Priority: P1)

An authorized user without an explicit tariff designation opens Usage & Limits and sees Free Plan as the current effective plan.

**Why is this a priority?**: This is a major defect: the usage page should not look broken for Free/default accounts.

**Independent verification**: Create a user without active `UserPlanAssignment`, open `/Usage`, check for `PlanCode=Free`, Free limits and consumed quota.

**Acceptance scenarios**:

1. **Dano.** an authorized user without active assignment and active visible `Free`, ** when** he opens `/Usage`, **then** the page shows `Free`, Free limits/capabilities and current counters.
2. **Dano.** such user has a current-period `QuotaUsageCounter` on `MonthlyMessages`, ** when** he opens `/Usage`, **then** consumed/remaining/percent is considered to be relatively free limit.

---

### User History 2 - Notifications use the same effective plan (Priority: P2)

A user without explicit assignment can configure threshold notifications for positive visible free limits.

**Why is this a priority?**: The notification form must be consistent with the limits displayed and not return empty eligibility.

**Independent verification**: call eligibility/subscription service to the user without assignment and check that positive visible Free limits are available and zero/capability rows remain ineligible.

**Acceptance scenarios**:

1. **Dano.** User without active assignment and Free `MonthlyMessages > 0`, ** when * requested eligible limits, ** then * `MonthlyMessages` is available for threshold notification.

### Border cases

- There is no active visible `Free`: the page must return the safe configuration/error state, not choose an arbitrary tariff.
- The user has an active assignment on Basic/Gold: existing explicit assignment takes precedence over Free fallback.
- Free plan is available, but a separate limit hidden through `UsageLimitDisplaySettings`: hidden row is not displayed or available for notification.
- Zero Free limit, such as `MonthlySmsMessages = 0`, is displayed as unavailable and does not become threshold-eligible.

## Requirements * (required)*

### Functional requirements

- **FR-001: The system MUST calculate the effective use plan as an active assignment at the current date, otherwise the active visible plan with `Code = Free`.
- **FR-002**: `/Usage` MUST display Free limits/capabilities and current-period counters for the user without active assignment.
- **FR-003**: Eligibility/subscription logic for use limit notifications MUST use the same effective use plan resolver.
- **FR-004**: Explicit active assignment MUST take precedence over Free fallback.
- **FR-005**: In the absence of an active visible Free plan, the system MUST return the safe diagnostic/error state and record the PII-safe log.

### Authorization and security

- **AUTH-001**: `/Usage` remains available only to an authorized user.
- **AUTH-002**: Existing POST action forms keep antiforgery/server-side validation.
- **AUTH-003: Operations with users do not change; new Identity operations are not added.

### Data and models

- **Substances**: existing `Plan`, `PlanLimit`, `PlanCapability`, `UserPlanAssignment`, `QuotaUsageCounter`, `UsageLimitDisplaySetting`, `UsageLimitNotificationSubscription`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via EF Core.
- **Business settings/tariffs/limits**: Free limits are already DB-backed in `Database/dbo/PostDeployment/SeedSettings.sql`.
- **File configuration**: No new env/config variables.

### Database and Database Project

- **Affected Database Project Objects**: There are no expected schema changes; only validation of existing free seed rows.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It is not required to fix if the schema does not change.
- **Checking plan after schema sync**: Data check: active visible `Free` and Free `PlanLimits` are present in the target environment.

## Observations and errors

- **Logated events**: save existing `UsageLimitOverviewLoaded`; add/refine PII-safe diagnostics for fallback/no-free-plan if necessary.
- **Runtime service debug panel**: not required.
- **User errors**: In this configuration error, show safe message; do not show "active plan is assigned" for normal Free fallback.
- **Developer/operational errors**: The log must distinguish no assignment with successful free fallback from missing free configuration.

## Success criteria * (required)*

### Measurable results

- **SC-001**: A user without active assignment sees `/Usage` with `PlanCode = Free` and at least Free `MonthlyMessages`.
- **SC-002: Backend tests cover overview and eligibility fallback for the user without assignment.
- **SC-003**: Pre-fix UI test fixes the defect, post-fix the same script runs through `Portal.UiTests`.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter' UsageLimit|FIX026"`.
- **UI checks**: `Portal.UiTests/FIX-026-usage-free-plan-fallback.cs`, desktop use page scenario; check no overlap in existing cards/table.
- **Pre-fix UI Verification for Bugfix**: before production-code changes add test and run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_026_usage_free_plan_fallback"`; expected fail/diagnostic trace.
- **Post-fix UI Verification for Bugfix**: The same filter must pass after correction, evidence write to `quickstart.md`.
- **Git branch/commit for bugfix**: The work is performed in `FIX-026-usage-free-plan-fallback`; the final commit is `fix(FIX-026): usage free plan fallback`.
- **Launching UI tests**: standard order from `AGENTS.md`: check `http://localhost:64921/Chats`, pick up `docker compose -f Util/docker-compose.yml up --build -d` if necessary, then run the UI filter through shared `UiBrowserLauncher`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: schema diff is not expected; check Free seed/current DB rows for `MonthlyMessages`, `MonthlyChatLinkSends`, `MonthlySmsMessages`, `Attachments`, `SmsSending`.
- **Feature Backlog Closeout: Not applicable to bugfix.

## Assumptions

- `Free` remains the canonical default/effective plan code for users without explicit assignment.
- Only active visible `Free` can be used as a fallback for user UI.
- Existing quota counters remain scoped by user/quota/month and do not require transfer when changing an effective plan.
