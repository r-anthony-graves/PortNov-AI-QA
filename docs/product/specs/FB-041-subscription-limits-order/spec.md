# Feature specification: Order of limits in Subscription card

**Feature Branch**: `FB-041-subscription-limits-order`
**Created.**: 2026-06-02
**Status**: Draft
**Input description**: "It is necessary to implement the possibility of sorting tariff limits in the Subsription card, for this purposeEnter ListOrder and implement the following sorting: 1. Monthly Messages; 2. Active Chats; 3. MonthlyChat Link Sends; 4. Monthly Sms Messages; 5. Campaign Contacts; 6. Campaign Parallel Threads."

## Purpose and boundaries

- **Purpose of the user script**: The authorized Portal user on the `Subscription` page should see the limits of each tariff in the same business order in order to quickly compare Free/Basic/Gold without random alphabetical rearrangement of strings.
- **Outside the region**: changing the numerical limits of Free/Basic/Gold, pricing/checkout lifecycle, Stripe integration,capabilities order, `Usage & Limits` page, threshold notifications, new admin form of tariff management, new UIframework or frontend pipeline.
- **User roles affected**: Authorized Portal user who views `User Settings -> Subscription` fare cards; project owner/operator only through existing Database/schema sync workflow.
- **BRD compliance**: implements [docs/Product.Name-BRD.md](../../docs/Product.Name-BRD.md), section 5.0 General architectural requirements: configuration in the databaseData", Section 8 "Price Plans (MVP)" with customer-visible tariff limits and Section 9 "Configurable Systems"restrictions".
- **backlog correspondence**: implements [FB-041: Order of limits in the Subscription card](Z../../docs/Feature-Backlog.md);foundation `ZFB-002: Settings, tariffs and limits in the database", "ZFB-004: Tariffs and quotas", "ZFB-030: Rate selection andself-service checkout', `ZFB-031: Billing account page and subscription management' and `ZFB-040: Chat message quotas andSMS.
- **Backlog closeout**: After successful implementation of item `FB-041` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current branch `FB-041-subscription-limits-order`.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP for the US market because the comparison of tariff limits is part of the subscription selection/account-management UX; out-of-scope billing items from the BRD section 10 are not affected.

## Current context and baseline

- The `Subscription` page is available on `/Billing/Plans` from dropdown `User settings -> Subscription`.
- The existing fare card shows the `Limits` block as a list within the `ibox`; the UI is already agreed within the ZZXPH2ZZ/ZZXPH3ZZ and does not require new navigation.
- `BillingPlanCatalogService` is now building the `plan.Limits` alphabetically in `LimitKey`, making the `Active Chats` not close to the main customer-visible limits.
- `dbo.PlanLimits` stores tariff limits, but does not have its own display field for the Subscription card.
- `dbo.UsageLimitDisplaySettings.SortOrder` exists for the `Usage & Limits` page, but is not the order of tariff limits in the Subscription card and should not be the sole source for all plan-limit lists.

## UI, navigation and coordination

- **Pages affected**: existing `/Billing/Plans` (`Subscription`).
- **Shapes affected**: The existing POST form of `Billing/Plans/Start` does not change; there are no new forms.
- **Affected tables/lists**: `Limits` list inside each Free/Basic/Gold. tariff card
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: No; reference `User settings -> Subscription`, heading and breadcrumbs are retained.
- **UI alternatives that require harmonization**: No; the owner has explicitly set the order of the rows, and the change remains in the existing `Limits` list.
- **Selected and agreed decision**: in Subscription cards, limits are sorted by `PlanLimit.ListOrder` ascending, then bystable fallback for the same/missing values. Order required: `MonthlyMessages` -> `ActiveChats` -> `MonthlyChatLinkSends` ->`MonthlySmsMessages` -> `CampaignContacts` -> `CampaignParallelThreads`.
- **UILib reference examples**: verified by `UILib/ecommerce_payments.html` for billing/payment page density, `UILib/widgets.html` for compact ibox/list blocks,`UILib/table_basic.html` for scan-friendly ordered rows, `UILib/buttons.html` and `UILib/badges_labels.html` to keep existing action/status states unchanged.
- **Component style**: keep `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap grid/card/list classes, Font Awesome check icons and current responsive plan-card grid.
- **Portal UI Conventions: confirmation dialog for existing subscription POST actions and notification stack remain unchanged; tabs do not apply.

## User scenarios and verification

### User History 1 - Compare tariff limits in understandable order (Priority: P1)

The user opens `Subscription` and sees an equally ordered list of limits on each tariff card so that the comparison of plans does not depend on the alphabet or order of download from the database.

**Why is this a priority?**: This is the direct user effect of the feature; without it, fare cards remain less readable and inconsistent for comparison.

**Independent verification**: open `/Billing/Plans` with visible Free/Basic/Gold and check the order of the labels in the `Limits` block of each card.

**Acceptance scenarios**:

1. **Dano.** The user sees the Free/Basic/Gold cards, ** when** he views the `Limits` block, ** then** the lines go in order `Monthly Messages`, `Active Chats`, `Monthly Chat Link Sends`, `Monthly Sms Messages`, `Campaign Contacts`, ZZXPH6Z.
2. **Dano.** Different rates have different numeric values for the same limit keys, ** when** the cards are displayed side by side, **then** the order of the labels remains the same on all cards.

---

### User history 2 - Manage order through tariff data (Priority: P1)

The project owner/operator can maintain the order of tariff limits through the DB-backed parameter `ListOrder`, so that the order is part of the tariff data and does not require hardcoded vocabulary in the UI.

**Why is this a priority?**: The BRD and the Constitution require that business customizable tariffs and limits be stored in MS SQL, not in file configuration or presentation-only code.

**Independent verification**: Change `ListOrder` to seeded limit row in the test base and make sure the Subscription card follows this order.

**Acceptance scenarios**:

1. **Dano.** `PlanLimits` contains `ListOrder` for active tariff limits, ** when** catalog builds a card, **then** limits are sorted by `ListOrder` ascending.
2. **Dano.** A new or legacy limit has a missing/default `ListOrder`, ** when** catalog builds a card, **then** such limit is displayed after the agreed MVP limits and does not break the card.

### Border cases

- One of the six expected limit keys is missing from a specific tariff: the card shows the existing limits in a given relative order without a blank line.
- Several limit rows have the same `ListOrder`: secondary sorting is stable and deterministic.
- The database has a legacy/non-MVP limit key with default `ListOrder`: it is displayed after six set limits.
- `ListOrder` is updated in seed for Free/Basic/Gold: Repeated post-deploy should not create duplicate active `PlanLimits`.
- The values of `NumericValue` and `Unit` do not change when the order is updated.
- Hidden plans remain hidden; sorting limits does not make invisible rates visible.
- The Capabilities list does not change its order within FB-041.

## Requirements

### Functional requirements

- **FR-001**: The system MUST store the order of displaying the tariff limit in the DB-backed parameter `ListOrder` at the active write level `PlanLimit`.
- **FR-002**: To seeded MVP limit keys, the system MUST specify the following `ListOrder`: `MonthlyMessages` = 1, `ActiveChats` = 2, `MonthlyChatLinkSends` = 3, `MonthlySmsMessages` = 4, `CampaignContacts`Z = 5, `CampaignParallelThreads` = 6.
- **FR-003**: `Subscription` MUST sort `Limits` by `ListOrder` ascending for each visible plan.
- **FR-004**: With the same `ListOrder` or legacy/default values, the system MUST use a stable fallback so that the order does not depend on the physical order of the rows in the database.
- **FR-005**: `ListOrder` MUST NOT change `NumericValue`, `Unit`, active state, plan visibility, billing price, checkout action or entitlement behavior.
- **FR-006**: All Free/Basic/Gold cards must show the overall relative order of the labels, even if the numeric values differ.
- **FR-007**: New/legacy active plan limits with no explicit MVP order must be displayed after six set limits.
- **FR-008**: Limit sorting in `Subscription` MUST NOT change `UsageLimitDisplaySettings.SortOrder` semantics for the `Usage & Limits` page.

### Authorization and security

- **AUTH-001**: `/Billing/Plans` remains available only through the existing Identity Authorization.
- **AUTH-002**: State-changing subscription actions remain POST with antiforgery and server-side target plan validation; FB-041 does not add new user-editable state-changing actions.
- **AUTH-003: A normal user cannot modify `PlanLimits.ListOrder` through the UI; the change is made only through Database/admin workflow.
- **AUTH-004**: UI and logs shall not disclose Stripe secrets, payment identifiers beyond existing sanitized diagnostics, connection strings or PII end clients.

### Data and models

- **Substances**: existing `Plan`, `PlanLimit`, `PlanCapability`, `PlanBillingPrice`, `UserPlanAssignment`, `BillingSubscription`, `BillingCheckoutIntent`; for FB-041 only `PlanLimit`Z changes.
- **Changes to ApplicationDbContext/EF Core models**: `PlanLimit` receives integer property `ListOrder` with default value for legacy rows; model mapping must conform to Database project schema.
- **Source of business data**: MS SQL via EF Core runtime access in `Portal`; `Database` project remains the source of truth.
- **Business settings/tariffs/limits**: order of six visible Subscription limit rows stored in `dbo.PlanLimits.ListOrder` and seeded together with the tariff limits Free/Basic/Gold.
- **File configuration**: No new `.env`, YAML/JSON or static config parameters are added.

### Database and Database Project

- **Affected Database Project Objects**: `Database/dbo/Tables/PlanLimits.sql`, `Database/dbo/PostDeployment/SeedSettings.sql`, `Database/Database.sqlproj` only if a new object/script is required; EF migrations are not used.
- **Expected schema diff**: add `dbo.PlanLimits.ListOrder INT NOT NULL` with a secure default constraint for existing rows; if necessary, add a nonclustered index for active plan-limit ordering if planning proves beneficial.
- **Transfer/backfill/cleanup of data**: Existing rows receive default `ListOrder`, post-deploy seed updates six known MVP limit keys with values of 1..6 for Free/Basic/Gold.
- **Risks of deleting/changing existing data**: Limit values, units, active flags, plan assignments, billing subscriptions and checkout intentions should not be deleted or changed; the risk is limited to an incorrect backfill/order update.
- **Remote target database for sync**: A standard remote target DB of the Portal project for MVP Database schema compare/sync; a specific connection is selected by the owner/operator before sync and is not stored in spec.
- **Checking plan after schema sync**: Check the presence of `PlanLimits.ListOrder`, default constraint, no destructive diff, no EF migrations, no duplicate active plan-limit rows, and `ListOrder` 1..6 for Free/Basic/Gold expected keys.

## Observations and errors

- **Logated events: no new mandatory business events required; existing `BillingPlansViewed` may remain a major eventviewing. If a missing/default order for the visible known limit is detected, allow sanitized warning without user PII.
- **Runtime service debug panel**: no use; existing billing diagnostics remain unchanged.
- **User errors**: No user errors are expected; the page should continue to appear even with legacy/default `ListOrder`.
- **Developer/operational errors**: schema mismatch, missing `ListOrder` mapping or seed drift are diagnosed with backend tests/schema checks and sanitized logs without secrets.

## Criteria for success

### Measurable results

- **SC-001**: In 100% visible Free/Basic/Gold cards on `Subscription`, six MVP limit labels are displayed in a given order.
- **SC-002**: Changing the order in tariff data changes the order of displaying limits on `Subscription` without changing the user scenario of tariff selection.
- **SC-003**: In all three MVP rates, the six expected limit rows have an agreed order of 1..6 after the tariff data is updated.
- **SC-004**: Legacy/default limit rows are displayed after ordered MVP rows and do not prevent the user from viewing the card.
- **SC-005**: The limits, units, capabilities, scheduled order of Free/Basic/Gold cards and subscription action states do not change after the introduction of `ListOrder`.
- **SC-006**: On desktop and mobile, the user does not see horizontal overflow, text overlays or changes to existing action/status controls.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: add/update `Portal.Tests/Billing` tests for `BillingPlanCatalogService` limit ordering, fallback ordering, no change to plan/card ordering and actions; add schema/model tests for `PlanLimit.ListOrder` mapping and Database project SQL.
- **UI checks**: Update or add Playwright test to `Portal.UiTests` for `/Billing/Plans`, which seed-it Free/Basic/Gold limits with`ListOrder`, opens `Subscription` and checks the order of labels in each plan card on desktop/mobile.Only through `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d`, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_041_subscription_limits_order`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: No new connections/integrations/secrets are added.
- **Database checks**: schema compare/sync for `dbo.PlanLimits.ListOrder`, post-deploy seed verification query for six expected keys, check no destructive changes and duplicate active plan-limit rows.
- **Feature Backlog closeout**: After successful checks, update `docs/Feature-Backlog.md` item `FB-041` to `[x]` and enable itchange to final commit; if item remains `[ ]`, specify blocker and do not call feature completed.

## Assumptions

- The user-facing label is formed by the current ZZXPH0ZZ/view model path; FB-041 changes order rather than copy labels.
- `MonthlySmsMessages` remains in the label style `Monthly Sms Messages` if the existing formatter does not change a separate feature.
- `UsageLimitDisplaySettings.SortOrder` continues to be responsible for the `Usage & Limits`, not the Subscription card.
- An existing Subscription card is sufficient for the project owner; a new admin UI for manual editing `ListOrder` is not required in FB-041.
