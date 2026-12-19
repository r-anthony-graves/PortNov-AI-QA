# Contract: FB-022 Active Chat Quotas

## Scope

This contract describes observable MVC/UI behavior and internal service expectations for `ActiveChats` quota enforcement.Also fixes the owner-approved in-scope acceptance contract for the new user: runtime `MonthlyMessages` quota mustUse the same free fallback so that the first chat flow is not blocked because explicit `UserPlanAssignment` is missing. It'sNot a public API contract.

## Canonical Terms

- `ActiveChats`: tariff limit for active chat templates.
- `Active chat template`: `ChatTemplate` owned by current Identity user where `IsArchived = false`.
- `UsedQuantity`: live count of active chat templates.
- `RemainingQuantity`: `max(0, ActiveChats limit - UsedQuantity)`.
- `Runtime Free fallback`: Active assignment at the current date has priority; if the assignment is not available, runtime `MonthlyMessages` quota uses the active visible `Free` plan and its DB-backed limit.

## Service Contract

### Active Chat Quota Snapshot

Entrance:
- `ownerUserId`
- `requestedQuantity` default `1`
- `nowUtc`

Exit:
- `planCode`, `planName`, `isFallbackToFree`
- `limitValue`
- `usedQuantity`
- `remainingQuantity`
- `isAllowed`
- `blockReason`
- `safeUserMessage`

Rules:
- Resolve effective plan from active assignment; fallback to active visible Free plan when assignment is missing.
- Read `PlanLimits.ActiveChats` for the effective plan.
- Count active templates with `OwnerUserId == ownerUserId && !IsArchived`.
- Do not read or write `QuotaUsageCounters`/`QuotaUsageEvents` for `ActiveChats`.
- Log allowed/blocked/configuration/concurrency outcomes without prompt text, transcripts, link identifiers, or client PII.

### Create Guard

Entrance:
- current user id
- requested create quantity `1`
- optional candidate template id for logging after it exists

Behavior:
- If `used + 1 <= limit`, allow create.
- If `used + 1 > limit`, block create before insert.
- If effective plan or limit configuration is missing/invalid, block create as configuration error.
- `ChatsController` must not add the `ChatTemplate` before the final guard; after valid `ModelState` it passes a draft/create command to the quota service boundary.
- The final enforcement boundary owns both the re-check and insert: inside one transaction/critical section, re-read active count and effective limit, insert `ChatTemplate(IsArchived=false)` only when allowed, and return the created template id/result.
- Default link message templates are created only after the atomic create guard returns a successful created template result.

### Runtime Chat Message Quota Fallback

Entrance:
- current owner user id
- `QuotaKeys.MonthlyMessages`
- requested quantity `1`
- source types for client, assistant, mandatory assistant reply or system completion messages
- `nowUtc`

Behavior:
- If the owner has an active effective plan assignment, use that assignment as today.
- If the owner has no active effective assignment, use the active visible `Free` plan and its `MonthlyMessages` limit.
- If active visible `Free` or the requested Free limit is missing/invalid, return configuration error with a safe diagnostic log.
- Do not create a `UserPlanAssignment` as part of fallback.
- Do not hardcode Free limits outside seed/test data.
- Continue to use monthly `QuotaUsageCounters`/`QuotaUsageEvents` for `MonthlyMessages`.
- Do not reuse monthly counters/events for `ActiveChats`.

Observable acceptance:
- A new/seeded user without active assignment can create the first template, enter the chat, send the first message and receive the first assistant/initial question while Free `MonthlyMessages` remains available.
- `The service usage limit has been exhausted. New messages are unavailable for this chat.` is shown only when the effective monthly message limit is actually exhausted, not when the assignment is missing but Free fallback is configured.

## MVC/UI Contract

### GET `/Chats`

When quota snapshot is available:
- Show current active count, limit and remaining in a compact quota summary/alert.
- If `used >= limit`, show warning/error state and disable the `New template` button.
- Existing active templates remain listed and editable.

When configuration error occurs:
- Show safe error notification/state.
- Disable `New template`.
- Do not expose internal table names, stack traces or raw exception messages.

### GET `/Chats/Create`

When creation is authorized:
- Show existing create form behavior.

When creation is blocked:
- Show blocked state with current count/limit and suggested action to archive a template or change plan.
- Do not show editable create form as the primary state.
- Keep navigation/breadcrumbs consistent with existing `Create chat template` page.

### POST `/Chats/Create`

When model validation fails:
- Preserve existing validation behavior and no quota insert side effects.

When the model validation passes and the quota allows:
- Create `ChatTemplate(IsArchived=false)`.
- Ensure default link message templates as today.
- Redirect to `/Chats/Edit/{id}` with success notification.

When the quota blocks:
- Do not create `ChatTemplate`.
- Do not create default link message templates.
- Return safe blocked state or create view with model-level error according to final implementation pattern.
- Log quota block with owner id, quota key, used, limit, requested and plan code.

### POST `/Chats/Delete/{id}`

When the owner archives template:
- Set `IsArchived = true` as today.
- After redirect to `/Chats`, quota summary reflects one fewer active template.
- No `ActiveChats` usage counter/event is written.

### GET `/Usage`

When `ActiveChats` is visible:
- Display limit row with live `ConsumedQuantity = active template count`.
- Display `RemainingQuantity` and percent based on live count.
- Do not reset with monthly period changes.
- Do not show `ActiveChats` in threshold subscription options.

When `ActiveChats` is hidden:
- Do not display the row.
- Enforcement remains unchanged.

### Usage Threshold Subscription POST

If the crafted request contains `ActiveChats`:
- Reject server-side as ineligible.
- Do not create or update subscription for `ActiveChats`.

## UI References

- `UILib/metrics.html`: quota summary/remaining widget style.
- `UILib/table_basic.html`: existing chat template list/table style.
- `UILib/form_basic.html`: create form/validation style.
- `UILib/notifications.html` and `UILib/toast_notifications.html`: blocked/success/error feedback style.
- `UILib/tabs_panels.html` and `docs/Portal-UI-Conventions.md`: existing chat template editor tabs remain stable.
