# Contract: Dashboard Analytics

## Scope

This is an internal MVC/Razor UI contract for FB-019. No public API endpoint is added.

## Route

`GET /Home/Main`

The existing default route may also resolve this page after login. The route remains authenticated through the existing `HomeController.Main` authorization behavior.

## Query Parameters

| Name | Required | Values | Behavior |
|------|----------|--------|----------|
| `Period` | no | `last7`, `last30`, `last90`, `custom` | Defaults to `last30`; unknown values normalize to `last30`. |
| `DateFrom` | only for custom | `yyyy-MM-dd` | Inclusive custom lower bound. |
| `DateTo` | only for custom | `yyyy-MM-dd` | Inclusive custom upper date, converted to exclusive UTC upper bound. |

Examples:

```text
/Home/Main
/Home/Main?Period=last7
/Home/Main?Period=last90
/Home/Main?Period=custom&DateFrom=2026-05-01&DateTo=2026-05-18
```

Invalid custom range returns the dashboard shell with safe validation text and empty/unknown analytics widgets. It must not throw or redirect unexpectedly.

## View Model Semantics

The page model is `DashboardAnalyticsViewModel`.

Required widgets:

- KPI `completion-rate`: completed sessions / sessions started in selected period.
- KPI `active-chats`: active, non-stale client sessions/conversations in selected period.
- KPI `average-completion-time`: average duration for completed sessions with valid timestamps.
- KPI `median-completion-time`: median duration for completed sessions with valid timestamps.
- Drop-off by question: aggregate rows by last assistant question ordinal.
- Top active chat templates: aggregate rows by template.
- Top active users: anonymous session activity rows.

Unknown/empty values must be explicit and non-technical, for example `--`, `No sessions yet`, `Not enough data`.

## Privacy And Security

- Every query must be scoped to `OwnerUserId == current user id`.
- No state-changing POST actions are introduced.
- UI must not display transcript body, raw collected JSON, attachment content, email, user agent hash, IP or other PII.
- Logs may include user id, period and aggregate counts, but not transcript body/raw collected data/secrets.

## UI Contract

Use existing Portal layout and INSPINIA/Bootstrap classes:

- Page wrapper: `wrapper wrapper-content`.
- KPI cards: `ibox` / `ibox-content` pattern inspired by `UILib/metrics.html`.
- Two-column lower layout for drop-off and top lists inspired by `UILib/dashboard_2.html`.
- Compact list/widget styling inspired by `UILib/widgets.html`.
- Font Awesome icons in KPI cards.

Stable selectors for UI tests:

```text
data-fb019-dashboard
data-fb019-period-filter
data-fb019-kpi="completion-rate"
data-fb019-kpi="active-chats"
data-fb019-kpi="average-completion-time"
data-fb019-kpi="median-completion-time"
data-fb019-dropoff-list
data-fb019-top-templates
data-fb019-top-sessions
```

Responsive contract:

- Desktop and mobile must not have horizontal overflow.
- KPI values and list labels must fit without overlap.
- Empty states must preserve stable card/list dimensions.

## Test Contract

Backend tests in `Portal.Tests` should cover:

- owner isolation;
- default period and custom range validation;
- completion rate denominator/numerator;
- active/stale active split with `ChatEvents/AbandonedTimeoutHours`;
- average/median completion time;
- drop-off grouping without message body exposure;
- top template and anonymous session sorting;
- invalid duration exclusions.

UI tests in `Portal.UiTests/FB-019-analytics-dashboard.cs` should:

- use `UiBrowserLauncher`;
- seed owned and foreign sessions;
- open the authenticated dashboard;
- assert KPI/list values and empty states;
- assert query string behavior for period filters;
- check desktop and mobile horizontal overflow.
