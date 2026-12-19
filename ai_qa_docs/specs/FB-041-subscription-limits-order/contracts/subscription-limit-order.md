# Contract: Order of Subscription Limits

## The Domain

This contract describes the behavior of an existing `/Billing/Plans` (`Subscription`) after FB-041. No new public endpoint APIs are added.

## Contract route/UI

### GET `/Billing/Plans`

**Actor.**: authenticated user of Portal.

**Preconditions**:

- User authenticated.
- `Plans` contains active visible rows for Free/Basic/Gold.
- Each visible plan can have an active `PlanLimits`.

**Conduct of response**:

- The page title remains `Subscription`.
- Plan cards remain sorted by `Plan.SortOrder`, then `Plan.Id`.
- Each plan card shows an existing `Limits` block if it has active limits.
- Limit rows are sorted by:
  1. `PlanLimit.ListOrder` ascending
  2. `PlanLimit.LimitKey` ascending
  3. `PlanLimit.Id` ascending
- The user formatting of label/value does not change.
- Existing action plans (`Subscribe`, `Cancel Subscription`), active/scheduled labels, confirmation dialog and disabled states are unchanged.
- The existing order and filtering of the `Capabilities` block does not change.

## Mandatory procedure of MVP-limits

| Position | LimitKey | Expected label |
|----------|----------|----------------|
| 1 | `MonthlyMessages` | `Monthly Messages` |
| 2 | `ActiveChats` | `Active Chats` |
| 3 | `MonthlyChatLinkSends` | `Monthly Chat Link Sends` |
| 4 | `MonthlySmsMessages` | `Monthly Sms Messages` |
| 5 | `CampaignContacts` | `Campaign Contacts` |
| 6 | `CampaignParallelThreads` | `Campaign Parallel Threads` |

## Fallback behavior

- If the expected `LimitKey` is missing: the line is not shown, the placeholder text is not rendered.
- Unknown/legacy active limit with default `ListOrder = 1000`: shown after ordered MVP rows.
- With duplicate/tied `ListOrder`, deterministic sorting by `LimitKey` is applied, then `Id`.
- The Hidden/non-active plan remains missing from the `Subscription`.
- Inactive limit row is not available in `Limits`.

## Contract Database/seed

### `dbo.PlanLimits`

New column:

```sql
[ListOrder] INT NOT NULL CONSTRAINT [DF_PlanLimits_ListOrder] DEFAULT (1000)
```

Mandatory seed values for Free/Basic/Gold:

```text
MonthlyMessages = 1
ActiveChats = 2
MonthlyChatLinkSends = 3
MonthlySmsMessages = 4
CampaignContacts = 5
CampaignParallelThreads = 6
```

Post-deploy seed should update existing active rows and insert missing rows with the same values without creating duplicate active `(PlanId, LimitKey)` rows.

## Contract of service

### `BillingPlanCatalogService.GetPlansPageAsync(userId)`

Expected behavior of the model:

- `model.Plans.Select(plan => plan.Code)` remains `Free`, `Basic`, `Gold` for seeded MVP data.
- The `model.Plans[*].Limits.Select(limit => limit.Label)` follows a mandatory MVP order when all six rows exist.
- `ListOrder` does not change `CurrentPlanId`, `CurrentPlanName`, `CanStartCheckout`, `ActionLabel`, `StatusLabel`, `PriceLabel`, `Capabilities` or checkout target plan calculation.

## Expectations of regression

- Backend test with intentionally non-alphabetic `ListOrder` proves that the catalog uses `ListOrder`, not `LimitKey`.
- Backend/schema tests prove that the EF model and Database SQL contain `PlanLimit.ListOrder`.
- The UI test proves that visible cards render ordered limit labels on desktop and mobile without horizontal overflow.
- Database seed test proves six expected keys have order 1..6 for Free/Basic/Gold.
