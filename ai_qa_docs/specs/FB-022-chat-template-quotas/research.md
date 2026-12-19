# Research: Application of quotas to chat templates

## Solution: `ActiveChats` considers live query by `ChatTemplates`

**Justification**: `ActiveChats` is a current-state limit and not a recurring expense. Live account with `ChatTemplates``OwnerUserId = current user` and `IsArchived = false` accurately reflect the owner’s chosen active chat model and are not reset by calendar month.

**Alternatives considered**:
- `QuotaUsageCounters` for `ActiveChats` – rejected because the counters are monthly and can be desynchronized with template archiving.
- `QuotaUsageEvents` create/archive ledger - rejected because it complicates the recovery of the current state and requires negative/compensating events.
- New persistent template status - rejected owner clarification: active = `!IsArchived`.

## Solution: Enforcement before inserting a new chat template

**Justification**: The user should not receive an active template record even for a short time. Create GET shows a blocked state, and Create POST remains a server-side guard for crafted/stale requests.

**Alternatives considered**:
- Create template and then archive/rollback by quota - rejected due to unnecessary state transitions and the risk of side default template records.
- Block only the UI button - rejected because crafted/stale POST must be secure.

## Decision: Use default active free fallback

**Justification**: `/Usage` already uses default active free fallback via `UsageEffectivePlanResolver`. `/Chats` must apply the same effective plan so that a user without an explicit assignment sees and receives the same limits.

**Alternatives considered**:
- Configuration error for missing assignment - rejected due to discrepancy with `/Usage`.
- Allow creation without quota enforcement – rejected because it violates MVP tariff restrictions.

## Solution: Runtime `MonthlyMessages` uses the same free fallback

**Justification: Project owner confirms this as in-scope acceptance condition FB-022 for end-to-end Freeonboarding. After creating the first template, a new user without explicit `UserPlanAssignment` must have a consistentEffective-plan behavior: Active assignment is prioritized at the current date, and if it is not available, `QuotaService` will use it.Active visible free plan and DB-backed `MonthlyMessages` limit. Fallback does not create `UserPlanAssignment`, does not change the billing lifecycleHardcode and numerical limits.

**Alternatives considered**:
- Leave runtime `MonthlyMessages` configuration/block state with missing assignment - rejected because `/Usage` and FB-022 create path already show Free fallback, and the first chat flow becomes uncoordinated.
- Create a free assignment at registration or first message - rejected as a change to the lifecycle tariff destination outside the scope of FB-022.
- Extend fallback to all expended quotas without explicit requirement - rejected; confirmed scope is limited to `QuotaKeys.MonthlyMessages` for the first chat flow.

## Concurrency guard with transactional count + insert

**Justification: With one remaining slot, parallel POST requests must not create more than one active slot.template. The final enforcement boundary must combine active count, effective limit re-check and insert into one.critical section at the data level. `ChatsController` after valid `ModelState` transmits draft/create command to this atomic path and does notcalls `_context.ChatTemplates.Add` to successful quota guard; default link message templates are created only after successful quota guardquota-allowed insert.

**Alternatives considered**:
- In-memory lock only – rejected as insufficient for multiple process/instances and less reliable for production-like environments.
- Unique filtered indexes per quota slot - rejected because the limit changes at the tariff and is not expressed as a simple static index without schema redesign.
- Post-save cleanup is rejected because it temporarily creates redundant records and complicates side effects.

## `/Usage` row build from live-count, threshold disabled

**Justification**: `/Usage` shall explain the quota block by the same active count as enforcement. But threshold notifications FB-032 are tied to period counters/consume events, and `ActiveChats` does not write usage events.

**Alternatives considered**:
- Threshold when create only - rejected because it is a new notification trigger not from FB-032 counter stream.
- Threshold at create/archive is rejected because state can go down and up, and spec FB-022 does not extend notification lifecycle.
- Hide `ActiveChats` on `/Usage` is rejected because the user must understand the remaining active templates.

## UI blocked state remains in existing `/Chats` flow

**Justification**: `/Chats` quota summary/alert + disabled `New template`; direct `/Chats/Create` shows the blocked state. This does not change sidebar/topbar and corresponds to `UILib/metrics.html`, `UILib/table_basic.html`, `UILib/form_basic.html`, `UILib/notifications.html`, `UILib/toast_notifications.html`.

**Alternatives considered**:
- Block only save - rejected because the user learns about the limit late.
- Add status column/actions and Active/Inactive lifecycle - rejected by owner clarification as extra scope.
- The new usage/quota page for `ActiveChats` is rejected because `/Usage` already exists.

## Solution: Database schema diff is missing

**Justification**: existing schema already contains `ChatTemplates.IsArchived`, `PlanLimits.ActiveChats`, `UsageLimitDisplaySettings` and quota tables. FB-022 requires runtime/query changes and optional post-deploy display seed for `ActiveChats`, not new schema objects.

**Alternatives considered**:
- Add `ChatTemplate.Status` - Owner clarification rejected.
- Add dedicated ActiveChat counter table - rejected because live-count is authoritative.
