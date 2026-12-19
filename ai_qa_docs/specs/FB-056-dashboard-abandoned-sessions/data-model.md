# Data Model: FB-056 Dashboard Abandoned sessions KPI

## Overview

FB-056 is a read-side Dashboard change. It does not add Database objects, EF entities, columns, indexes or persisted settings. The data model impact is limited to existing Dashboard view models and service projections.

## DashboardAnalyticsViewModel

Existing owner-facing Dashboard model returned by `DashboardAnalyticsQueryService`.

### Fields

- `Filter`: unchanged `DashboardAnalyticsFilterViewModel`.
- `CompletionRate`: unchanged `DashboardMetricCardViewModel`.
- `AbandonedSessions`: new/read-side `DashboardMetricCardViewModel` replacing `MedianCompletionTime` in the top KPI row.
- `ActiveChats`: unchanged `DashboardMetricCardViewModel`.
- `AverageCompletionTime`: unchanged `DashboardMetricCardViewModel`.
- `DropOffPoints`, `TopTemplates`, `TopClientSessions`, `HasAnySessionData`, `LoadErrorMessage`: unchanged.

### Validation and formatting rules

- `AbandonedSessions.Key` should be `abandoned-sessions`.
- `AbandonedSessions.Title` should be `Abandoned sessions`.
- If selected period has no started sessions:
  - `Value = "--"`.
  - `IsUnknown = true`.
  - `Subtitle = "No sessions started in this period"` or the exact current `Completion rate` no-data equivalent.
- If started sessions exist:
  - `Value = "{percent}%"`, using whole-number percent and the same rounding convention as `Completion rate`.
  - `Subtitle = "{abandonedCount:N0} of {startedCount:N0} sessions abandoned"`.
- `ToneCssClass` should follow an intentional Dashboard metric tone. A neutral/success tone for `0%` and warning tone for non-zero abandonment is acceptable if consistent with existing card tone conventions.

## DashboardMetricCardViewModel

Existing reusable metric-card DTO.

### Fields

- `Key`, `Title`, `Value`, `Subtitle`, `IconCssClass`, `ToneCssClass`, `IsUnknown`: unchanged.

### Changes

- No new fields required.
- Existing `Unknown` factory remains sufficient for no-data state.

## SessionProjection

Existing internal projection in `DashboardAnalyticsQueryService`.

### Fields Used

- `Id`
- `ChatTemplateId`
- `Status`
- `AiState`
- `StartedUtc`
- `LastActivityUtc`
- `CompletedUtc`

### Abandoned Count Rule

For the selected Dashboard period, use the same `startedSessions` projection used by `Completion rate`. A session counts as abandoned for FB-056 when existing Dashboard status mapping resolves it to `ChatSessionDashboardUiStatus.Abandoned`.

The rule must not:

- update `ChatSession.Status`;
- infer stale active sessions as abandoned for this KPI;
- include sessions outside the selected period's started-session cohort;
- include sessions owned by another Portal user.

## State Transitions

None. FB-056 is read-only for session data.

## Database Impact

No schema diff, seed change, migration, backfill or cleanup is required.
