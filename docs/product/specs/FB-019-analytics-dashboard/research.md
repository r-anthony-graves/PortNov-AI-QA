# Research: Analytical dashboard

## Decision: source of metrics and owner isolation

Use existing `ChatSessions`, `ChatMessages` and `ChatTemplates` through EF Core, be sure to filter `ChatSession.OwnerUserId == currentUserId`.

**Rationale**: These tables already contain session ownership, timestamps, status, template relation and transcript order. This approach does not introduce a new event pipeline or duplicate business data.

**Alternatives considered**:

- Separate analytics table/materialized snapshot: Rejected for MVP because it requires schema, backfill and sync process without current need.
- Cross-tenant admin aggregate: Rejected as out-of-scope and owner leakage risk.

## Decision: Period and query string

Support `last7`, `last30`, `last90`, `custom`; default `last30`. For custom use `DateFrom` and `DateTo`; the range is normalized in UTC day boundaries: `from.Date <= timestamp < to.Date.AddDays(1)`.

**Rationale**: session timestamps are already stored in UTC, and spec requires refresh/back navigation via query string. Case-insensitive ASP.NET model binding allows you to save simple GET controls.

**Alternatives considered**:

- Store period in session/local storage: Rejected because refresh/back navigation must be playable from the URL.
- Calendar/timezone picker in MVP: rejected as an unnecessary complication for the agreed `7/30/90/custom`.

## Decision: completion rate

Denominator = owned sessions with `StartedUtc` inside selected period. Numerator = sessions from the same cohort with `CompletedUtc != null`, `CompletedUtc >= StartedUtc`, and completed status/AI completion where applicable.

**Rationale**: This corresponds exactly to the clarification of the owner decision: the completion rate is considered for sessions started in the selected period. Invalid durations excluded and logged as data quality issues.

**Alternatives considered**:

- Denominator by last activity period: Rejected because it mixes old sessions active in the period.
- `CompletedUtc` period: Rejected because completion rate ceases to be a start-in-period cohort metric.

## Decision: active chats

`Active chats` is considered to be owned client sessions/conversations with `Status == Active`, `CompletedUtc == null`, `LastActivityUtc` inside selected period and not stale by existing runtime setting `ChatEvents/AbandonedTimeoutHours` (fallback 1 hour, same as `AbandonedSessionEventScanner`).

**Rationale**: spec spec spec spec spec spec spec spec specifies that active chats are active client sessions/conversations. Existing code already has a business settingfor abandoned timeout, so dashboard should not count stale active sessions as active if the event subsystem would treatThey're abandoned.

**Alternatives considered**:

- Count all `Status == Active` sessions regardless of staleness: rejected because stale conversations distort "active".
- Add a new dashboard-specific timeout setting: rejected because it would duplicate existing business configuration.

## Decision: drop-off by question

Drop-off rows include sessions that are `AbandonedPlaceholder` or stale active by `ChatEvents/AbandonedTimeoutHours`. The drop-off point is the last assistant `ChatMessage.SequenceNumber` before the session stopped. The UI displays an ordinal label such as `Question 3`, count and share; it never displays message body.

**Rationale**: spec selected existing transcript question order. `SequenceNumber` is available and does not require storageQuestion text or PII in analytics. Stale active inclusion aligns "hung session" with existing abandoned timeoutlogic.

**Alternatives considered**:

- Parse assistant message body or prompt fields: rejected for privacy and fragility.
- Add explicit question-step tracking schema now: rejected for MVP; future feature can add structured step events if transcript order is insufficient.

## Decision: average/median completion time

Calculate durations only for completed owned sessions in the started-in-period cohort where `CompletedUtc >= StartedUtc`. Average and median are computed over seconds/minutes and formatted as compact human-readable values.

**Rationale**: avoids invalid records breaking the dashboard and matches the completion-rate cohort.

**Alternatives considered**:

- Include blocked/abandoned durations to last activity: rejected because the requested metric is completion time, not handling time.

## Decision: top active chat templates

Group owned sessions with `LastActivityUtc` inside selected period by `ChatTemplateId`, join `ChatTemplates` for title when available, fallback to `Archived or deleted template`. Sort by session count desc, then message count desc, then latest activity desc. Limit to 5-10 rows.

**Rationale**: the metric answers which templates produce activity without requiring a new analytics event stream. Fallback label preserves historical sessions.

**Alternatives considered**:

- Sort by completion rate: rejected because spec asks for active chats/users, not best-performing templates.

## Decision: top active users

Represent `top active users` as anonymous client/session activity entries: each row is a session label from `ChatSessionDashboardLabelFormatter`-style short id, sorted by message count and last activity. Do not show Portal account, email, client user agent hash, IP or collected fields.

**Rationale**: owner clarification chose anonymous client/session activity without PII. Existing session id label is stable enough for user-facing debugging while preserving privacy.

**Alternatives considered**:

- Use `ClientUserAgentHash`: rejected because it is not meaningful to owners and could invite fingerprinting.
- Add client identity fields: rejected as out-of-scope and PII-sensitive.

## Decision: UI/layout references

Use `UILib/metrics.html` for top KPI cards, `UILib/dashboard_2.html` for dashboard/stat-list composition and `UILib/widgets.html` for compact list widgets. Adapt to existing Portal `_Layout`, `wrapper wrapper-content`, `ibox`, Bootstrap grid, Font Awesome and Portal notification conventions.

**Rationale**: spec and constitution require UILib review for UI/navigation. These examples cover exactly KPI cards, stat percentages and compact list blocks without requiring new dependencies.

**Alternatives considered**:

- Add chart library/sparklines from demo pages: rejected because spec did not require charts and constitution forbids new frontend pipeline/dependencies without explicit approval.

## Decision: Database/schema

No schema changes are planned for the initial FB-019 slice. Existing indexes include `(OwnerUserId, LastActivityUtc)`, `(ChatTemplateId, LastActivityUtc)` and message indexes by session. Started-period metrics can still use the owner prefix and remain acceptable for MVP. If implementation profiling shows unacceptable query plans, add only additive indexes through `Database` and update plan/tasks before changing production schema.

**Rationale**: avoids unnecessary schema churn and remote sync work while keeping the Database-project rule intact.

**Alternatives considered**:

- Add `(OwnerUserId, StartedUtc)` and `(OwnerUserId, CompletedUtc)` indexes immediately: deferred until profiling because the initial dashboard scope is per owner and top lists are limited.
