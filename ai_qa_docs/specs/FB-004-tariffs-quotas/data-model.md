# Data Model: Tariffs and quotas

## Existing Entities From FB-002

### Plan

**Appointment**: tariff plan.

**Use in FB-004**: Source for effective plan assignment and quota/capability lookup.

**Rules**:

- `Code` remains a stable identifier, but runtime enforcement is not limited to `Free`, `Basic`, `Gold`.
- `IsActive = false` prohibits new assignments, but does not invalidate existing `UserPlanAssignment`.

### PlanLimit

**Appointment**: numerical limits of the plan.

**Keys to FB-004**:

- `MonthlyMessages`
- `ActiveChats`
- `CampaignContacts`
- `CampaignParallelThreads`

**Rules**:

- The active plan limit must be non-negative.
- The missing quota key limit is configuration error.

### PlanCapability

**Appointment**: availability of functions.

**Keys to FB-004**:

- `Attachments`
- `SmsSending`
- `WebhookExport`
- `CustomLink`
- `ChatHistory`

**Rules**:

- The missing mandatory capability for the testable action is configuration error.

## New Entities

### UserPlanAssignment

**Appointment**: history and current tariff assignment to the user of the platform.

**Field**:

- `Id`: surrogate key.
- `UserId`: FK on `dbo.AspNetUsers(Id)`, mandatory.
- `PlanId`: FK on `dbo.Plans(Id)`, mandatory.
- `AssignedAtUtc`: Time of appointment.
- `EffectiveFromUtc`: Start of action.
- `EffectiveToUtc`: End of action, nullable.
- `IsActive`: Does the entry participate in an effective assignment lookup?
- `AssignedByUserId`: FK on `dbo.AspNetUsers(Id)`, nullable for system/default assignment.
- `AssignmentReason`: nullable short text.
- `CreatedAtUtc`, `UpdatedAtUtc`: audit timestamps.

**Rules**:

- At one point in time, a user should have exactly one effective assignment.
- New appointments can only be created on an active plan.
- If the plan is later deactivated, the assignment remains valid until explicit reassignment.
- Backfill existing users on a default active plan is mandatory until enforcement.

### QuotaUsageCounter

**Appointment**: Quick aggregate usage for quota check/consume.

**Field**:

- `Id`
- `UserId`: FK on `dbo.AspNetUsers(Id)`.
- `QuotaKey`: stable key, such as `MonthlyMessages`.
- `PeriodStartUtc`: The beginning of the period.
- `PeriodEndUtc`: End of the exclusive period.
- `UsedQuantity`: Estimated use with reset usage.
- `RowVersion`: SQL Server rowversion or equivalent concurrency marker.
- `CreatedAtUtc`, `UpdatedAtUtc`

**Rules**:

- Unique key: `(UserId, QuotaKey, PeriodStartUtc, PeriodEndUtc)`.
- `UsedQuantity >= 0`.
- Monthly quota period: calendar month UTC `[first day 00:00, next month first day 00:00)`.
- Consume must be transactional and concurrency-safe.

### QuotaUsageEvent

**Appointment**: Append-only audit ledger consumption quotas.

**Field**:

- `Id`
- `UserId`: FK on `dbo.AspNetUsers(Id)`.
- `QuotaKey`
- `Quantity`
- `PeriodStartUtc`
- `PeriodEndUtc`
- `SourceType`: e.g. `ChatMessage`, `Attachment`, `Campaign`, `Manual`.
- `SourceId`: nullable external/internal reference.
- `OccurredAtUtc`
- `CreatedAtUtc`

**Rules**:

- `Quantity > 0`.
- Events are not deleted when reset usage.
- Unsuccessful or blocked actions do not create a consume event.

### QuotaAdjustment

**Appointment**: Audit and effect for reset usage and temporary override.

**Field**:

- `Id`
- `UserId`: FK on `dbo.AspNetUsers(Id)`.
- `QuotaKey`
- `AdjustmentType`: `ResetUsage` or `TemporaryOverride`.
- `PeriodStartUtc`
- `PeriodEndUtc`
- `OverrideLimit`: nullable, used for `TemporaryOverride`.
- `Reason`: mandatory short text.
- `CreatedByUserId`: FK on `dbo.AspNetUsers(Id)` for operator.
- `IsActive`
- `ExpiresAtUtc`: nullable, mandatory for temporal override.
- `CreatedAtUtc`
- `DeactivatedAtUtc`: nullable.
- `DeactivatedByUserId`: nullable FK.

**Rules**:

- `ResetUsage` resets `QuotaUsageCounter.UsedQuantity` for the selected period, but does not remove `QuotaUsageEvent`.
- `TemporaryOverride` changes the effective limit to `ExpiresAtUtc` or manual deactivation.
- `Reason` and `CreatedByUserId` are mandatory.
- You cannot create an adjustment with an unknown `QuotaKey`, negative override or empty period.

## Value Objects / DTOs

### QuotaPeriod

- `StartUtc`
- `EndUtc`
- `PeriodType`: `CalendarMonthUtc` or `NonPeriodic`

### QuotaDecision

- `IsAllowed`
- `UserId`
- `QuotaKey`
- `EffectiveLimit`
- `UsedQuantity`
- `RequestedQuantity`
- `RemainingQuantity`
- `BlockReason`
- `PlanCode`
- `PeriodStartUtc`
- `PeriodEndUtc`

### QuotaConsumeResult

- `Decision`
- `ConsumedQuantity`
- `UsageEventId`
- `CounterId`

## Relationships

- `AspNetUsers` 1:N `UserPlanAssignment`
- `Plans` 1:N `UserPlanAssignment`
- `AspNetUsers` 1:N `QuotaUsageCounter`
- `AspNetUsers` 1:N `QuotaUsageEvent`
- `AspNetUsers` 1:N `QuotaAdjustment`
- `QuotaAdjustment.CreatedByUserId` references operator identity user

## State Transitions

### Plan assignment

1. `Created/Active`
2. `Superseded` when explicit reassignment sets `EffectiveToUtc` or `IsActive = false`
3. `Historical` for audit

### Quota adjustment

1. `Active`
2. `Expired` when `ExpiresAtUtc <= now`
3. `Deactivated` when operator manually deactivates

## Indexes and Constraints

- `UserPlanAssignments`: filtered unique index to prevent multiple active assignments per user.
- `QuotaUsageCounters`: unique index `(UserId, QuotaKey, PeriodStartUtc, PeriodEndUtc)`.
- `QuotaUsageEvents`: index `(UserId, QuotaKey, OccurredAtUtc)`.
- `QuotaAdjustments`: index `(UserId, QuotaKey, PeriodStartUtc, PeriodEndUtc, IsActive)`.
- Check constraints for non-negative counters, positive event quantities, valid adjustment type and valid periods.
