# FB-055 Automatic Abandoned Status for Inactive Chat Sessions

## Decision 1: Abandoned transition owner

**Decision**: extend existing `Portal.Services.EventNotifications.AbandonedSessionEventScanner` so it performs the persisted `Active -> AbandonedPlaceholder` transition before dispatching `ChatAbandoned`.

**Rationale**: the scanner already owns the abandoned candidate query and existing `ChatAbandoned / Inactivity Timeout` dispatch. Reusing it keeps behavior in one operational loop and avoids adding a second background service that could race with the current scanner.

**Alternatives considered**:

- New background service: rejected because it would duplicate candidate scanning and create unclear ownership between "status transition" and "event dispatch".
- ChatWebApp request-time transition only: rejected because Portal owner UI, dashboard and notifications must update even if the client never returns.

## Decision 2: Timeout setting and cadence

**Decision**: use `ChatEvents/AbandonedTimeout` as the only runtime setting, measured in minutes, with default `5`. The scanner cadence must be short enough to meet the SLA that eligible sessions become abandoned within 1 minute after timeout expiry; a 30-second scan interval or equivalent bounded loop satisfies this. Runtime code must not read `ChatEvents/AbandonedTimeoutHours`.

**Rationale**: the owner selected minutes and the MVP value 5. The current 5-minute scanner interval cannot satisfy the 1-minute transition SLA, so cadence must be changed alongside the setting rename.

**Alternatives considered**:

- Keep old `AbandonedTimeoutHours`: rejected by clarification "hard replace".
- Store timeout in appsettings or environment: rejected because this is a business/runtime setting and must stay in MS SQL.

## Decision 3: Eligibility and atomic transition

**Decision**: eligible sessions are rows with:

- `Status = ChatSessionStatus.Active`
- `CompletedUtc IS NULL`
- `AiState != ChatSessionAiState.FailedRecoverable`
- `LastActivityUtc <= UtcNow - AbandonedTimeout`

For each candidate, re-check conditions immediately before saving and update only still-active rows. Set `Status = AbandonedPlaceholder` and `UpdatedUtc = now`; do not change `LastActivityUtc`, transcript, attachments, collected data, appointment draft or debug logs.

**Rationale**: this matches clarification that timeout is counted from any `LastActivityUtc`, while final statuses and `Needs attention` remain authoritative.

**Alternatives considered**:

- Convert any stale session regardless of status: rejected because final statuses must not be rewritten.
- Convert `Needs attention`: rejected because Portal uses `AiState = FailedRecoverable` as an operator-action state.
- Add `AbandonedUtc`: rejected by owner; source of truth remains status plus original last activity.

## Decision 4: Event dispatch and idempotency

**Decision**: dispatch existing `ChatAbandoned` only after a successful first `Active -> AbandonedPlaceholder` transition, using occurrence key `session:{sessionId}:abandoned`. Reuse existing `EventNotificationDeliveryAttempts` unique indexes as the DB-backed duplicate guard for channel targets. If dispatch throws before any attempt is recorded, a retry sweep may redispatch abandoned sessions that have the stable occurrence key but no matching delivery attempt. Failed email and webhook delivery attempts for this occurrence remain retryable until accepted delivery or terminal retry exhaustion. Existing webhook retry service continues to own retryable webhook attempts; if the email path lacks equivalent retry support, implementation must add the minimum retry handling needed for `ChatAbandoned` without changing the event contract.

**Rationale**: status must remain authoritative even if event delivery fails. Existing delivery attempts already persist occurrence key, event type and channel target; using that avoids new schema while preserving duplicate suppression.

**Alternatives considered**:

- Roll back status when dispatch fails: rejected because the session lifecycle would become dependent on notification availability.
- Add a new occurrence table immediately: rejected for MVP because current delivery attempt indexes already provide durable duplicate protection for configured recipients/endpoints. Revisit only if implementation proves a true occurrence-level record is required for email/webhook retry.
- Dispatch on every scan for abandoned rows: rejected because it would create noisy repeated work and rely entirely on downstream duplicate suppression.

## Decision 5: ChatWebApp abandoned UX

**Decision**: introduce a dedicated ChatWebApp entry result/view state `abandoned`. The link page renders it as anunavailable state titled 'Unable to log in', with safe explanatory text and without transcript, composer, uploadControls or stream start.

**Rationale**: the owner selected a separate page/state. It should be visually consistent with existing ChatWebApp unavailable states, while making clear that the previous session cannot continue.

**Alternatives considered**:

- Reuse `completed`: rejected because completion and abandonment are different lifecycle outcomes.
- Reuse `blocked`: rejected because the owner asked for a distinct failed-entry page/state.
- Auto-create a new session: rejected by clarification.

## Decision 6: Dashboard/export/metrics treatment

**Decision**: persisted `AbandonedPlaceholder` is the primary abandoned source for Portal Sessions, Dashboard drop-off, Dialog Export filters and status metrics. Existing stale-active analytics fallback may remain only as defensive legacy behavior and must use `ChatEvents/AbandonedTimeout` minutes, not hours; it must not classify `AiState = FailedRecoverable` as abandoned.

**Rationale**: FB-055 changes abandoned from inferred timeout state into persisted session status. Existing owner-facing status mapper already maps `AbandonedPlaceholder` to `Abandoned`.

**Alternatives considered**:

- Leave dashboard based only on stale active inference: rejected because it would keep UI/data inconsistency after persisted transitions are introduced.
- Remove all stale fallback immediately: deferred to implementation judgment because legacy data may include active stale sessions created before the scanner runs.

## Decision 7: Testing approach

**Decision**: add focused backend tests under `Portal.Tests` and feature-specific Playwright tests under `Portal.UiTests/FB-055-abandoned-session-timeout.cs`.

Backend checks:

- setting parser reads `ChatEvents/AbandonedTimeout`, default 5, rejects missing/invalid/zero/negative values
- scanner transitions only eligible active sessions
- final statuses and `FailedRecoverable` are skipped
- repeated scans do not duplicate status writes or accepted abandoned deliveries
- dispatch failure after transition leaves status abandoned and email/webhook failures can be retried idempotently
- ChatWebApp entry/message/attachment/stream attempts reject abandoned sessions
- dashboard/export/status mapping uses persisted abandoned status and new minute setting

UI checks:

- Portal Sessions list/detail shows `Abandoned` label for persisted abandoned session
- ChatWebApp old link for abandoned session shows Unable to log in
- abandoned page contains no transcript, composer or upload controls
- direct post/stream path remains safely rejected
- desktop/mobile layout has no incoherent overlap

**Rationale**: the feature has lifecycle persistence, event idempotency and user-visible UI behavior, so it needs both backend and browser-level coverage.
