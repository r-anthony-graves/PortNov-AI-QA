# Data Model: Application of quotas to chat templates

## Persisted Entities

### ChatTemplate

Existing table/model: `dbo.ChatTemplates` / `Portal.Models.Chats.ChatTemplate`.

Fields used by FB-022:
- `Id` (`Guid`): template identifier.
- `OwnerUserId` (`string`): Identity owner; all counts are owner-scoped.
- `Title` (`string`): display only; must not be logged in quota block details unless already safe in UI context.
- `IsArchived` (`bool`): canonical active boundary. `false` means active for `ActiveChats`; `true` means not counted.
- `CreatedUtc`, `UpdatedUtc`: audit/display timestamps.

Validation and rules:
- Active count query: `COUNT(ChatTemplates WHERE OwnerUserId = current user AND IsArchived = false)`.
- Archived templates never count toward `ActiveChats`.
- Chat links do not affect active count.
- No new `Active/Inactive/Blocked` template state is added.

### Plan

Existing table/model: `dbo.Plans` / `Portal.Models.Settings.Plan`.

Fields used by FB-022:
- `Id`, `Code`, `Name`.
- `IsActive`, `IsVisible`, `SortOrder` for default Free fallback compatibility.

Validation and rules:
- Effective plan comes from current active `UserPlanAssignment`.
- If missing, fallback to active visible `Plan.Code = "Free"`.
- Missing fallback plan is configuration error and blocks create.

### PlanLimit

Existing table/model: `dbo.PlanLimits` / `Portal.Models.Settings.PlanLimit`.

Fields used by FB-022:
- `PlanId`.
- `LimitKey = "ActiveChats"`.
- `NumericValue`: effective active template limit.
- `Unit = "count"`.
- `IsActive`.

Validation and rules:
- Missing `ActiveChats` limit blocks create as configuration error.
- Negative value blocks create as configuration error.
- Zero value blocks creation of new active templates but does not auto-archive existing non-archived templates.
- Free/Basic/Gold seed values remain 3/10/50.

### UserPlanAssignment

Existing table/model: `dbo.UserPlanAssignments`

Fields used by FB-022:
- `UserId`, `PlanId`, `IsActive`, `EffectiveFromUtc`, `EffectiveToUtc`.

Validation and rules:
- Most recent active assignment effective at `nowUtc` wins.
- Deactivated plan assignments may still be honored if the shared effective-plan behavior already allows them; plan code and fallback usage must be logged consistently.

### UsageLimitDisplaySetting

Existing table/model: `dbo.UsageLimitDisplaySettings`

Fields used by FB-022:
- `ItemType = "Limit"`.
- `ItemKey = "ActiveChats"`.
- `DisplayName`, `Description`.
- `IsCustomerVisible`.
- `SupportsThresholdNotifications = false`.
- `SortOrder`.

Validation and rules:
- If no display row exists, `/Usage` may use existing default visible metadata behavior, but post-deploy seed should add an explicit `ActiveChats` row for stable label/order.
- Hidden setting removes `ActiveChats` from `/Usage` but does not disable enforcement.
- `ActiveChats` is never eligible for threshold subscriptions.

## Non-Persisted Read Models

### ActiveChatQuotaSnapshot

The service/read model is not a database table.

Fields:
- `OwnerUserId`.
- `PlanId`, `PlanCode`, `PlanName`.
- `IsFallbackToFree`.
- `LimitValue`.
- `UsedQuantity`: live count of non-archived templates.
- `RemainingQuantity`: `max(0, LimitValue - UsedQuantity)`.
- `RequestedQuantity`: normally `1` for create checks.
- `IsAllowed`.
- `BlockReason`: `None`, `LimitReached`, `ConfigurationError`, `ConcurrencyConflict`.
- `SafeUserMessage`: user-facing message for `/Chats` and `/Chats/Create`.

Rules:
- Computed from current database state each time; no persisted counter.
- Does not include prompt text, transcripts, link identifiers, or client PII.

### ActiveChatCreateGuardResult

The proposed service result for POST creates; is not a database table.

Fields:
- `IsAllowed`.
- `Snapshot`.
- `BlockReason`.
- `SafeUserMessage`.
- `CreatedTemplateId` when the atomic create path succeeds.

Rules:
- Create POST must call the atomic create guard after model validation; controller must not call `_context.ChatTemplates.Add` before that guard.
- The guard owns final enforcement: repeat active count + limit lookup inside the same transaction/critical section that inserts `ChatTemplate(IsArchived=false)`.
- Default link message templates are created only after the guard returns a successful created template result.

## State Transitions

```text
No template
  -> Create allowed within ActiveChats limit
  -> ChatTemplate(IsArchived=false)

ChatTemplate(IsArchived=false)
  -> Archive/Delete action
  -> ChatTemplate(IsArchived=true)

Over-limit legacy/downgrade state
  -> Existing ChatTemplate(IsArchived=false) remains active
  -> New create is blocked until active count drops below limit
```

## Data Integrity

- No schema migration is required.
- No backfill is required.
- No `QuotaUsageCounters` or `QuotaUsageEvents` rows should be created for `QuotaKeys.ActiveChats`.
- Existing `ChatLinks`, event settings, recipients, webhook endpoints and usage counters remain unchanged.
