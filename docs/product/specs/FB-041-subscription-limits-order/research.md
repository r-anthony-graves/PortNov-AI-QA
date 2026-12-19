# The order of limits in the Subscription card

## Decision: Source of order - ZZXPH0Z

**Decision**: add integer field `ListOrder` to `dbo.PlanLimits` and `Portal.Models.Settings.PlanLimit`. `Subscription` cards sort `plan.Limits` by `ListOrder`, then by stable fallback.

**Justification**: the order refers to the display of tariff limits in the tariff card and must be part of the tariffData stored in the database. This is in accordance with BRD 5.0 and the Constitution: business-configurable parameters, tariffs and limitsIt is stored in MS SQL, not in a dictionary inside the code.

**Alternatives considered**:

- Use `UsageLimitDisplaySettings.SortOrder`: Rejected because this table manages the `Usage & Limits` page, threshold eligibility and customer visibility, not all plan-limit lists.
- Hardcode order dictionary in `BillingPlanCatalogService`: rejected because the order would be business setting in code, not database.
- Create a separate display metadata table for Subscription: Rejected as an unnecessary complication for the current six MVP limit rows.

## Decision: Meanings and fallback

**Decision**: ask `ListOrder`: `MonthlyMessages` = 1, `ActiveChats` = 2, `MonthlyChatLinkSends` = 3, `MonthlySmsMessages` = 4, `CampaignContacts` = 5, `CampaignParallelThreads` = 6. ZLegacy/new rows get default `1000`. Secondary sorting: `LimitKey`, then `Id`.

**Justification: The user has clearly set the order. Default `1000` repeats the local pattern from `UsageLimitDisplaySettings.SortOrder` and safelyIt places unknown limits after MVP rows. Secondary sorting makes deterministic behavior at the same order.

**Alternatives considered**:

- Use 10/20/30 step: Rejected because the user asked for 1..6 order, and gaps are not needed without admin reorder UI.
- Default `0`: Rejected because legacy rows would face agreed MVP limits.
- Only `ListOrder` without fallback: rejected due to indeterminacy in ties.

## Solution: DB scheme and indexation

**Decision**: add `ListOrder INT NOT NULL CONSTRAINT DF_PlanLimits_ListOrder DEFAULT (1000)` to `Database/dbo/Tables/PlanLimits.sql`; update `SeedSettings.sql` to table variable, `MERGE UPDATE` and `MERGE INSERT` include `ListOrder`. Do not add a separate nonclustered index for ordering to the MVP.

**Justification: `PlanLimits` already has an active unique index for `(PlanId, LimitKey)`, and the number of limit rows on the visible plan is small.`BillingPlanCatalogService` already downloads visible plans with active limits; sorting a small set does not require a new index. Later.Admin table with large-scale limit management will appear, the index can be added with a separate feature.

**Alternatives considered**:

- Add `(PlanId, IsActive, ListOrder)`: Rejected as a premature complication for current volume.
- Backfill separate migration script: rejected because the project uses Database project/post-deploy workflow, EF migrations are prohibited.
- Nullable `ListOrder`: Rejected because it complicates sorting and validation; secure default is easier.

## Solution: Subscription UI remains existing

**Decision**: save `/Billing/Plans` grid/card UI, headings, actions, confirmation dialog, notifications and plan status labels. Only the order of items within the existing `Limits` list changes.

**Justification**: spec captures the absence of UI/navigation alternatives; the owner specifies a specific order rather than a new layout. The existing style already uses `ibox`, Bootstrap, Font Awesome and equal-height cards.

**Alternatives considered**:

- Transfer limits to table inside card: Rejected because it is a new UI choice without need.
- Add admin reorder UI: Rejected as extending beyond the FB-041 region.
- Modify labels/copy: Rejected because FB-041 changes order, not naming.

## Decision: Observation and error handling

**Decision: Do not add new mandatory Serilog events or runtime debug panel messages. Existing ZZXPH0ZZ/billingThe diagnostics remain. Schema/model/seed drift is covered by tests and Database checks; page rendering should work with ease.default `ListOrder`.

**Justification: ordering feature does not create a user action or runtime side effect that requires a separate business.event. The Debug panel is designed for extended runtime diagnostics; tests and existing logs are sufficient.

**Alternatives considered**:

- Log each default order row: rejected as noise in production logs.
- Add debug panel message for seed drift: rejected because drift is better to catch schema/seed tests before release.
