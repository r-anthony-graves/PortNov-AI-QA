# Data model: FB-030 Fee selection and self-service checkout

## Existing canonical entities

### `Plans`

Source of truth for available Free/Basic/Gold plans. FB-030 reads active plans, display names, sort order, limits and capabilities. Plan codes are business data; UI must not hardcode Stripe price ids.

Plan-change rank is determined by `Plans.SortOrder` for active Free/Basic/Gold plans. The expected business order is Free < Basic < Gold. If active plans have missing/duplicate order data that makes classification ambiguous, FB-030 must block the state-changing action with a safe configuration error.

### `PlanBillingPrices`

Source of truth for mapping a Portal plan to provider price data:
- `PlanId`
- `ProviderKey` = `StripeBilling`
- `ProviderMode` = `Test` or `Live`
- `PriceLookupKey` = `PrimarySubscription`
- `ProviderPriceId`
- `IsActive`

FB-030 requires one active `PrimarySubscription` price for each paid target plan in the active provider mode.

### `BillingCustomers`

Normalized provider customer record from FB-029. Checkout may reuse an existing customer for the user. Customer identity remains provider-specific and is not shown in the UI.

### `BillingSubscriptions`

Normalized provider subscription record from FB-029. FB-030 reads subscription status/current period and uses trusted updates to decide when plan assignment may change.

Important fields for FB-030:
- `UserId`
- `PlanId`
- `ProviderKey`
- `ProviderMode`
- `ProviderSubscriptionId`
- `ProviderPriceId`
- `Status`
- `CurrentPeriodStartUtc`
- `CurrentPeriodEndUtc`
- `CancelAtPeriodEnd`

### `BillingProviderEvents`

Idempotent provider event audit from FB-029. FB-030 uses provider event processing as the trusted source for checkout/change confirmation and stores the last correlated event id on checkout intents where available.

### `UserPlanAssignments`

Entitlement source of truth for current Portal plan. FB-030 changes this table only from normalized billing state: trusted paid confirmation for upgrades, scheduled/period-end confirmation for voluntary downgrades, or internal non-payment/no-paid-entitlement evaluation for immediate downgrade.

Rules:
- only one active assignment per user because of `UX_UserPlanAssignments_OneActivePerUser`
- upgrade requires deactivating the current active assignment and creating one new active target assignment in one transaction
- downgrade keeps current assignment active until `CurrentPeriodEndUtc`; the target assignment must become active only at the scheduled time/provider-effective confirmation
- non-payment downgrade applies immediately when internal normalized billing state shows the paid period has ended and no sufficient active/paid entitlement remains

## New entity: `BillingCheckoutIntent`

### Purpose

`BillingCheckoutIntent` records a user's requested plan change before redirecting to Stripe or submitting a provider-side subscription change. It provides correlation, audit, idempotency and support diagnostics without trusting the browser return URL.

### Table

`dbo.BillingCheckoutIntents`

### Fields

| Field | Type | Required | Notes |
|---|---|---:|---|
| `Id` | `int identity` | yes | Primary key |
| `UserId` | `nvarchar(450)` | yes | FK to `AspNetUsers` |
| `CurrentPlanId` | `int null` | no | FK to `Plans`; nullable for incomplete state |
| `TargetPlanId` | `int` | yes | FK to `Plans` |
| `CurrentUserPlanAssignmentId` | `int null` | no | FK to `UserPlanAssignments` |
| `AppliedUserPlanAssignmentId` | `int null` | no | FK to new/effective assignment after application |
| `BillingCustomerId` | `int null` | no | FK to `BillingCustomers` |
| `BillingSubscriptionId` | `int null` | no | FK to `BillingSubscriptions` |
| `ProviderKey` | `nvarchar(100)` | yes | `StripeBilling` for MVP |
| `ProviderMode` | `nvarchar(20)` | yes | `Test` or `Live` |
| `ProviderCheckoutSessionId` | `nvarchar(200) null` | no | Stripe Checkout Session id |
| `ProviderSubscriptionId` | `nvarchar(200) null` | no | Stripe subscription id when known |
| `ProviderPriceId` | `nvarchar(200) null` | no | Provider price id selected for target plan |
| `ChangeKind` | `nvarchar(40)` | yes | See enum below |
| `ApplyTiming` | `nvarchar(40)` | yes | See enum below |
| `Status` | `nvarchar(40)` | yes | See enum below |
| `RequestedAtUtc` | `datetime2(7)` | yes | User action time |
| `RedirectedAtUtc` | `datetime2(7) null` | no | Set after successful provider session creation/redirect |
| `ReturnedAtUtc` | `datetime2(7) null` | no | Optional browser return trace; never authoritative |
| `ConfirmedAtUtc` | `datetime2(7) null` | no | Trusted provider confirmation time |
| `ScheduledForUtc` | `datetime2(7) null` | no | Period-end effective time for downgrade |
| `AppliedAtUtc` | `datetime2(7) null` | no | Time `UserPlanAssignments` changed |
| `ExpiresAtUtc` | `datetime2(7) null` | no | Checkout session expiry/support cleanup |
| `CanceledAtUtc` | `datetime2(7) null` | no | User/provider cancellation time |
| `LastProviderEventId` | `nvarchar(200) null` | no | Stripe event id or related provider id |
| `FailureCategory` | `nvarchar(80) null` | no | Safe category only |
| `FailureMessageSafe` | `nvarchar(512) null` | no | Safe support/user diagnostic |
| `CreatedAtUtc` | `datetime2(7)` | yes | Default `SYSUTCDATETIME()` |
| `UpdatedAtUtc` | `datetime2(7)` | yes | Updated by application |
| `RowVersion` | `rowversion` | yes | Optimistic concurrency |

### Enums

`BillingCheckoutChangeKind`:
- `FreeToPaidCheckout`
- `PaidUpgrade`
- `PaidDowngrade`
- `PaidToFreeDowngrade`
- `NonPaymentDowngrade`
- `NoOp`

`BillingCheckoutApplyTiming`:
- `AfterProviderConfirmation`
- `PeriodEnd`

`BillingCheckoutIntentStatus`:
- `Created`
- `Redirected`
- `PendingConfirmation`
- `Confirmed`
- `Applied`
- `ScheduledDowngrade`
- `Canceled`
- `Failed`
- `Expired`
- `Superseded`

### Indexes

- `IX_BillingCheckoutIntents_UserStatus` on `(UserId, Status)`
- `IX_BillingCheckoutIntents_TargetPlan` on `(TargetPlanId)`
- `IX_BillingCheckoutIntents_ProviderSession` on `(ProviderKey, ProviderMode, ProviderCheckoutSessionId)` filtered where `ProviderCheckoutSessionId IS NOT NULL`
- `IX_BillingCheckoutIntents_ProviderSubscription` on `(ProviderKey, ProviderMode, ProviderSubscriptionId)` filtered where `ProviderSubscriptionId IS NOT NULL`
- `IX_BillingCheckoutIntents_ScheduledForStatus` on `(ScheduledForUtc, Status)` for period-end downgrade processing/manual support checks

### Relationships

- `BillingCheckoutIntent.UserId` -> `AspNetUsers.Id`
- `BillingCheckoutIntent.CurrentPlanId` -> `Plans.Id`
- `BillingCheckoutIntent.TargetPlanId` -> `Plans.Id`
- `BillingCheckoutIntent.CurrentUserPlanAssignmentId` -> `UserPlanAssignments.Id`
- `BillingCheckoutIntent.AppliedUserPlanAssignmentId` -> `UserPlanAssignments.Id`
- `BillingCheckoutIntent.BillingCustomerId` -> `BillingCustomers.Id`
- `BillingCheckoutIntent.BillingSubscriptionId` -> `BillingSubscriptions.Id`

All deletes should be restricted. Billing audit records must not cascade-delete with plans, assignments or billing records.

## State transitions

### Free to paid

1. `Created`: user posts target paid plan.
2. `Redirected`: Stripe Checkout Session created and browser is redirected.
3. `PendingConfirmation`: optional state after browser return or session completion when subscription/payment is not active yet.
4. `Confirmed`: trusted provider state confirms active paid subscription.
5. `Applied`: current assignment is deactivated and target paid assignment is active.

### Paid upgrade

1. `Created`: user posts higher paid target plan.
2. `PendingConfirmation`: Stripe subscription update/change request accepted by provider module.
3. `Confirmed`: provider confirms subscription price/plan change.
4. `Applied`: target assignment active immediately.

### Paid downgrade

1. `Created`: user posts lower paid target plan or Free.
2. `PendingConfirmation`: provider change request accepted.
3. `Confirmed`: provider confirms scheduled downgrade/cancel-at-period-end.
4. `ScheduledDowngrade`: `ScheduledForUtc` set to current paid period end; current paid assignment remains active.
5. `Applied`: at provider-effective period end, current assignment is deactivated and target assignment becomes active.

### Non-payment downgrade

1. Internal normalized billing state records failed/unpaid/canceled provider state or missing paid entitlement after `CurrentPeriodEndUtc`.
2. Entitlement evaluator identifies the target downgrade plan:
   - pending confirmed downgrade target if one exists for the user/subscription
   - otherwise Free plan
3. `NonPaymentDowngrade` audit intent is created or an existing related intent is updated.
4. Current paid assignment is deactivated and target assignment is created immediately in the same transaction.
5. Result is logged as safe business event and surfaced as a friendly user message on `Billing/Plans`.

### Cancel/expire/failure

- `Canceled`: user cancels checkout or provider reports cancellation before confirmation.
- `Expired`: checkout session expired before trusted confirmation.
- `Failed`: safe data/config/provider error; no assignment mutation.
- `Superseded`: a newer confirmed intent replaces an older pending intent.

## Validation rules

- `TargetPlanId` must reference an active plan.
- Plan rank classification must use `Plans.SortOrder`; do not classify upgrade/downgrade by price amount, Stripe price id, or hardcoded string comparisons.
- Selecting the current effective plan is `NoOp` and must not call Stripe.
- Paid target plan requires an active `PlanBillingPrices` record for current provider mode.
- Stripe checkout/change requires `StripeBilling` settings enabled and checkout enabled.
- Return URL cannot set `Confirmed`, `Applied` or `ScheduledDowngrade`.
- Provider confirmation must be idempotent by `ProviderCheckoutSessionId`, `ProviderSubscriptionId`, `LastProviderEventId` and/or intent id metadata.
- Assignment application must be transactional with the checkout intent status update.
- Non-payment downgrade must be based on normalized billing records (`BillingSubscriptions`, `BillingPayments`, `BillingCheckoutIntents`) and must not read raw webhook payload as the business rule.
- `FailureMessageSafe` must not contain raw provider payload, card data or secret values.

## View models

### `BillingPlansPageViewModel`

- `CurrentPlan`
- `CurrentBillingStatus`
- `CurrentPeriodEndUtc`
- `Plans`
- `PendingIntent`
- `Notifications`

### `BillingPlanOptionViewModel`

- `PlanId`
- `Code`
- `Name`
- `IsCurrent`
- `IsPaid`
- `IsAvailable`
- `DisplayPrice`
- `Limits`
- `Capabilities`
- `ActionLabel`
- `ActionKind`
- `RequiresConfirmation`
- `DisabledReason`

### `StartBillingPlanChangeRequest`

- `TargetPlanId`
- `ReturnUrl`
- antiforgery token from MVC form

The request must not accept provider price id, provider mode, user id or assignment ids from the browser.
