# Contract: Abandoned Session Lifecycle

## Runtime Setting

Name:

```text
ChatEvents/AbandonedTimeout
```

Unit:

```text
minutes
```

Default:

```text
5
```

Contract:

- Runtime code must not read `ChatEvents/AbandonedTimeoutHours`.
- Missing or invalid values fall back to `5`.
- Fallback logs a warning with category/key and no secrets/PII.
- All code paths that need abandoned timeout use the same parsing/default behavior.

## Scanner Cadence

The abandoned scanner must run often enough that eligible sessions transition no later than 1 minute after `LastActivityUtc + AbandonedTimeout` under normal runtime conditions.

Accepted implementation:

- scan interval `<= 30 seconds`; or
- equivalent scheduling where the maximum expected delay is `<= 1 minute`.

Scanner work must remain bounded by batch size and cancellation token.

## Eligibility Query

A session is eligible only when all conditions are true:

```text
Status == Active
CompletedUtc == null
AiState != FailedRecoverable
LastActivityUtc <= UtcNow - AbandonedTimeout
```

The scanner must not transition:

- `CompletedPlaceholder`
- `Blocked`
- `AbandonedPlaceholder`
- any other non-active status
- `Active` sessions with `AiState = FailedRecoverable`

## Transition Contract

For each candidate:

1. Re-check the row before saving.
2. If still eligible, set:

```text
Status = AbandonedPlaceholder
UpdatedUtc = UtcNow
```

3. Do not change:

```text
LastActivityUtc
CompletedUtc
Messages
Attachments
StructuredData
AppointmentDraft
DebugLogs
```

4. Persist the status transition before event dispatch.

Concurrency rules:

- If status changed away from `Active`, skip.
- If `AiState` became `FailedRecoverable`, skip.
- If `LastActivityUtc` moved after cutoff, skip.
- Repeated scans must not create repeated status writes for the same session.

## Event Dispatch Contract

After first successful transition, dispatch:

```text
EventKey:      ChatAbandoned
Display name:  Chat Abandoned / Inactivity Timeout
OccurrenceKey: session:{sessionId}:abandoned
OccurredUtc:   LastActivityUtc + AbandonedTimeout
```

Rules:

- Dispatch happens after persisted status transition.
- Dispatch failure does not roll back `AbandonedPlaceholder`.
- Accepted duplicate deliveries for the same occurrence/channel target are suppressed by existing dispatcher/index behavior.
- If dispatch throws before a delivery attempt is recorded, a later scanner retry may dispatch the same occurrence key again.
- Failed email delivery attempts for this occurrence remain retryable until provider accepted delivery or terminal retry exhaustion.
- Failed webhook delivery attempts for this occurrence remain retryable through `EventWebhookRetryService` until provider accepted delivery or terminal retry exhaustion.

## Portal Projection Contract

Portal Sessions list/detail:

- `Status = AbandonedPlaceholder` maps through `ChatSessionDashboardStatusMapper` to label `Abandoned`.
- `AiState = FailedRecoverable` maps to `Needs attention` and must not be overwritten by timeout.

Dashboard:

- Drop-off and active-chat analytics treat persisted `AbandonedPlaceholder` as abandoned.
- Any defensive stale-active fallback must use `ChatEvents/AbandonedTimeout` in minutes.
- Stale active fallback must not classify `FailedRecoverable` as abandoned.

Dialog Export:

- Status filter `abandoned` matches persisted `AbandonedPlaceholder`.
- Exported session status label is `Abandoned`.

Metrics:

- Existing snapshot metrics that group blocked/abandoned must continue to include persisted `AbandonedPlaceholder`.
- If metric labels are split later, that is outside FB-055 unless required by implementation tests.

## Logging Contract

Log with safe ids/reason codes:

- scan start/end counts and duration
- timeout fallback/invalid setting
- transitioned count
- skipped final-status count
- skipped `Needs attention` count
- dispatch success/failure/retry count
- email/webhook retry scheduled/exhausted count
- concurrency/idempotency skip count

Do not log:

- transcript body
- attachment contents
- password values
- secrets
- unnecessary PII
